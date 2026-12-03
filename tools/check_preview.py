"""Host audio checks of a full-cycle preview: levels, silence, clicks, loudness and the loop seam.

Usage: tools/check_preview.py PREVIEW.wav CYCLE_FRAMES
The preview must start at engine frame 0 and run past the wrap (tools/preview.py --loop --seconds N).
Prints JSON. The click list is for inspection: low pulse notes and scored pulse-to-triangle attacks
exceed the click ratio by design.
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_checks as a  # noqa: E402

FPS = 50.124542
wav = Path(sys.argv[1])
cycle_frames = int(sys.argv[2])
rate, x = a.read_wav(wav)
m = a.mono(x)
wrap = cycle_frames / FPS
out = {"seconds": len(m) / rate, "rate": rate, "wrap_s": wrap}
out["silence"] = a.check_silence(x, rate)
out["levels"] = a.check_levels(x)
out["peak"] = float(np.abs(x).max())
out["clipped_samples"] = int(a.clipped_samples(x))
out["loudness_range"] = a.check_loudness_range(x, rate)
out["loudness_range_db"] = [float(v) for v in a.loudness_range(x, rate)]
clicks = a.find_clicks(x, rate)
out["clicks"] = len(clicks)
out["clicks_first"] = [[round(t, 3), round(r, 1)] for t, r in clicks[:10]]
# Loop seam: largest sample step and the 10 ms RMS around the wrap against the whole run.
i = int(round(wrap * rate))
seam = m[i - rate // 2:i + rate // 2]
steps = np.abs(np.diff(m))
out["seam_max_step"] = float(np.abs(np.diff(seam)).max())
out["run_p999_step"] = float(np.quantile(steps, 0.999))
out["clicks_near_seam"] = [[t, r] for t, r in clicks if abs(t - wrap) < 1.0]
db = a.block_rms_db(m, rate)
k = int(wrap / 0.01)
out["seam_rms_db_before_after"] = [float(db[k - 50:k].mean()), float(db[k:k + 50].mean())]
# After the wrap the stream replays the opening: compare the envelopes of the replay and the opening.
n = len(m) - i
if n > 5 * rate:
    e1 = a.log_envelope(m[:n], rate)
    e2 = a.log_envelope(m[i:i + n], rate)
    L = min(len(e1), len(e2))
    out["replay_vs_opening_envelope_r"] = float(np.corrcoef(e1[:L], e2[:L])[0, 1])
    tail = slice(int(2 * rate), n)
    out["replay_vs_opening_pcm_rms_diff_after_2s"] = float(np.sqrt(np.mean((m[tail] - m[i:][tail]) ** 2)))
    out["opening_pcm_rms_after_2s"] = float(np.sqrt(np.mean(m[tail] ** 2)))
print(json.dumps(out, indent=1))
