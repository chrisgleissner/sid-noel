"""Candle flame motion after 1.0.2 (fix C): the integer model of native/upic/candles.s and cd_step (effects.s),
frame for frame (tests/test_frame_budget.py runs the 6502 code against it).

Each frame that draws the fire, every candle chooses one image: lean 0-15 (towards the window with a higher
index) and height 0-7, image number height * 16 + lean (art/upic_build.py candle_frames).

The flames answer the weather seen through the window, a moment later:

- Draught. Wind along the facade lowers the pressure outside the window (Bernoulli), so room air leaks out
  through the window frame at a speed that grows with the air speed there, whatever its direction. That air is
  what the flakes show: the snow's mean wind plus its eddy field (taken at half weight, as the frame spans about
  one eddy wavelength and the eddies cancel along it in part). The draught passes the window frame and then the
  candles from the nearest (candle 2, x 254) inwards, through first-order lags of 2^LAG = 8 frames each, seven
  eighths as strong at each step as it spreads into the room. A gust that sweeps the snow sideways bends the
  nearest flame towards the window about 0.3 s later, the middle one about 0.16 s after that, the far one less
  and later again; an eddy passing the frame shows the same way, smaller.
- Turbulence. The faster the draught, the more the flame flickers, and the faster: a quick phase (10-12 Hz in
  still air, a candle's own flicker frequency, faster with a higher fire and with the draught, as vortex
  shedding scales with the flow speed) shakes the height and the lean with an amplitude that doubles at each
  8 units of draught (intensity 0-2). In still air the flicker stays small.
- A bent flame is shorter: the height falls by one step per 8 units of draught.
- Lean and height move at most one step per frame towards their targets, so the flames never jump.
No random numbers and no free-running sway: all motion beyond the small flicker in still air comes from the
air the snow shows.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snow_model  # noqa: E402

LEANS, HEIGHTS = 16, 8
LEAN_REST = 3                        # lean index in still air; the flick moves it round this
LAG = 3                              # draught += (source - draught) >> 3 per stage: 8 frames (0.16 s)
SHIMMER = (53, 58, 51)               # quick phase step per frame (1/256 turn), plus level >> 4
PHASE0 = (0x00, 0x55, 0xAA)
HEIGHT_BASE = 2
FRAME_POINT = 2 + 140 // 2               # window x + y / 2 of the reference point (x 2, y 140)

SIN = [snow_model.signed(v) for v in snow_model.sine_table()]   # the engine's table at $0d00, +-12


class Candles:
    def __init__(self):
        self.dr = [0, 0, 0, 0]       # draught in 1/4 units (0-200): candles 0-2 and the window frame (3)
        self.ps = list(PHASE0)
        self.lean = [LEAN_REST] * 3
        self.height = [3] * 3
        self.intensity = [0] * 3     # for plots and tests only

    def step(self, wind_hi, level, eddy_off=0, eddy_t=0):
        """The snow's state (art/snow_model.py, native/upic/effects.s): wind_hi, signed high byte of the mean
        wind; eddy_off, the near layer's eddy displacement (eddy >> 6, eddy_off+3); eddy_t, the eddy field's
        own phase. level: smoothed fire level 0-63. Returns the three image numbers (candle 0, 1, 2)."""
        lv = level >> 4
        # the air along the window frame: the mean wind plus half the eddy field at FRAME_POINT (a near-layer point
        # by the lower left of the frame; the frame spans about one eddy wavelength, so along it the eddies cancel
        # in part)
        k = (((FRAME_POINT - eddy_off) << snow_model.EDDY_SHIFT[3]) + eddy_t) & 0xFF
        w = (wind_hi + (SIN[k] >> 1)) & 0xFF
        air = w if w < 0x80 else w ^ 0xFF                # |air speed| (one's complement, as EOR #$FF), 0-50
        self.air = air                                   # for plots and tests only
        src = (air << 2) | 3                            # +3 and +4 below: the floor of >> 3 then rounds
        out = [0, 0, 0]
        for k in (3, 2, 1, 0):                           # window frame, then the candles from the window inwards
            self.dr[k] += (src - self.dr[k]) >> LAG      # floor, as the 9-bit difference shifted on the 6502
            dr = self.dr[k]
            src = dr - (dr >> 3) + 4                     # seven eighths reach the next stage
            if k == 3:
                continue
            i = min(2, dr >> 5)                          # stronger draught: more turbulence (8 units: one step)
            self.intensity[k] = i
            self.ps[k] = (self.ps[k] + SHIMMER[k] + lv + (dr >> 3)) & 0xFF      # sheds faster in a draught
            flick = SIN[(self.ps[k] + 64) & 0xFF] >> (4 - i)                     # = (cos << i) >> 4
            target = min(LEANS - 1, LEAN_REST + (dr >> 3) + flick)               # never below 0
            self.lean[k] += int(target > self.lean[k]) - int(target < self.lean[k])
            target = HEIGHT_BASE + lv + (SIN[self.ps[k]] >> (4 - i)) - (dr >> 5)  # a bent flame is shorter
            target = min(HEIGHTS - 1, max(0, target))
            self.height[k] += int(target > self.height[k]) - int(target < self.height[k])
            out[k] = self.height[k] * LEANS + self.lean[k]
        return out


def low_tables():
    """Low-block bytes ($0c00 + offset) with the candle tables and start state (native/upic/effects.s)."""
    c = Candles()
    return {0x287: bytes(c.lean) + bytes(c.height) + bytes([0xFF] * 3),          # cd_lean, cd_h, cand_last
            0x368: bytes(4) + bytes(SHIMMER) + bytes(c.ps)}
    # $0f68 cd_dr (4), $0f6c cd_srate, $0f6f cd_ps
