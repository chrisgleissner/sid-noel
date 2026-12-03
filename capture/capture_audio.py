#!/usr/bin/env python3
"""Receive Ultimate stereo audio and write a sequence-checked PCM WAV."""

import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import socket
import time
from urllib.request import Request, urlopen
import wave

RATES = {"pal": 47982.8869047619, "ntsc": 47940.3408482143}
PAYLOAD_BYTES = 192 * 4


def rest(host, path, method="GET", body=None, content_type=None):
    headers = {"Content-Type": content_type} if content_type else {}
    request = Request(f"http://{host}/v1/{path}", data=body, headers=headers, method=method)
    with urlopen(request, timeout=10) as reply:
        data = reply.read()
        if reply.headers.get_content_type() == "application/json":
            errors = json.loads(data).get("errors")
            if errors:
                raise RuntimeError(f"{method} {path}: {errors}")
        return data


@contextmanager
def udp_stream(host, stream, ip, port):
    device_ip = socket.gethostbyname(host)
    if ip is None:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route:
            route.connect((device_ip, 64))
            ip = route.getsockname()[0]
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        # 8 MiB (the usual net.core.rmem_max) holds about 3 s of the 2.7 MB/s video stream.
        receiver.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 2**23)
        receiver.bind((ip, port))
        receiver.settimeout(5)
        target = f"{ip}:{receiver.getsockname()[1]}"
        print(f"PUT /v1/streams/{stream}:start?ip={target}", flush=True)
        rest(host, f"streams/{stream}:start?ip={target}", "PUT")
        try:
            yield receiver, device_ip
        finally:
            rest(host, f"streams/{stream}:stop", "PUT")


class Sequence:
    def __init__(self):
        self.expected = None
        self.first = None
        self.last = None
        self.missing = 0
        self.late = 0
        self.gaps = []

    def accept(self, number):
        if self.expected is None:
            self.first = number
            self.expected = number
        gap = (number - self.expected + 32768) % 65536 - 32768
        if gap < 0:
            self.late += 1
            return gap
        if gap:
            self.missing += gap
            self.gaps.append([self.expected, gap])
        self.last = number
        self.expected = (number + 1) % 65536
        return gap

    def report(self):
        return dict(first_seq=self.first, last_seq=self.last, missing=self.missing,
                    late_or_duplicate=self.late, gaps=self.gaps)


def capture_audio(host, ip, port, output, seconds, mode):
    if seconds <= 0:
        raise ValueError("capture seconds must be positive")
    rate = RATES[mode]
    sequence = Sequence()
    packets = malformed = markers = 0
    first = None
    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as wav, udp_stream(host, "audio", ip, port) as stream:
        wav.setparams((2, 2, round(rate), 0, "NONE", "not compressed"))
        receiver, device_ip = stream
        deadline = time.monotonic() + 5
        while (remaining := deadline - time.monotonic()) > 0:
            receiver.settimeout(min(5, remaining))
            try:
                packet, source = receiver.recvfrom(2048)
            except TimeoutError:
                if first is not None and time.monotonic() >= deadline:
                    break
                raise
            now = time.monotonic()
            if source[0] != device_ip:
                continue
            if len(packet) == 2 and first is None:
                markers += 1
                continue
            if len(packet) != PAYLOAD_BYTES + 2:
                malformed += 1
                continue
            if first is None:
                first = now
                deadline = first + seconds
            gap = sequence.accept(int.from_bytes(packet[:2], "little"))
            if gap < 0:
                continue
            for _ in range(gap):
                wav.writeframesraw(bytes(PAYLOAD_BYTES))
            wav.writeframesraw(packet[2:])
            packets += 1
            last = now
        if not packets:
            raise RuntimeError("no Ultimate audio packets")
        samples = (packets + sequence.missing) * 192
    report = dict(**sequence.report(), packets=packets, malformed=malformed, markers=markers, samples=samples,
                  first_monotonic=first, last_monotonic=last, wall_seconds=last - first,
                  pcm_seconds=samples / rate, sample_rate=rate)
    print(json.dumps(report), flush=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", default="c64u")
    parser.add_argument("--ip")
    parser.add_argument("--port", type=int, default=11001)
    parser.add_argument("--seconds", type=float, default=45)
    parser.add_argument("--mode", choices=RATES, default="pal")
    args = parser.parse_args()
    capture_audio(args.host, args.ip, args.port, args.output, args.seconds, args.mode)
