import sys, collections, re, numpy as np
sys.path.insert(0, "tools")
from decode_stream import decode, voice_regs, PAL_FPS
s = decode(sys.argv[1]); st = s.state.astype(int)
names = dict(re.findall(r"- id: (\d+)\n  name: (\S+)", open("build/master.yaml").read()))
out = collections.Counter()
for v in range(1, 31):
    r = voice_regs(v); sid = (v - 1) // 3; ch = (v - 1) % 3
    ctl = st[:, r["ctl"]]; ad = st[:, r["ad"]]; sr = st[:, r["sr"]]
    pw = st[:, r["pwlo"]] | (st[:, r["pwhi"]] & 15) << 8
    route = st[:, sid * 25 + 23] & (1 << ch); vol = st[:, sid * 25 + 24] & 15
    gate = ctl & 1
    on = np.nonzero((gate[1:] == 1) & (gate[:-1] == 0))[0] + 1
    for f in on:
        w = ctl[f]
        narrow = (w & 0x40) and min(pw[f], 4096 - pw[f]) < 0x500
        bright = narrow or (w & 0x20) or (w & 0x80)
        if (ad[f] >> 4) == 0 and bright and not route[f] and vol[f] >= 8:
            out[(v, names.get(str(v), "?"), int(f / PAL_FPS // 60))] += 1
agg = collections.Counter()
for (v, n, m), c in out.items(): agg[(v, n)] += c
for (v, n), c in agg.most_common(25):
    mins = sorted({m for (vv, nn, m) in out if vv == v})
    print(f"v{v:2d} {n:10} {c:5d} minutes {mins[0]}-{mins[-1]} {len(mins)} distinct")
