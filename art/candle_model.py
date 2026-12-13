"""Candle flame motion after 1.0.2 (fix C): the integer model of native/upic/candles.s and cd_step (effects.s),
frame for frame (tests/test_frame_budget.py runs the 6502 code against it).

Each frame that draws the fire, every candle chooses one image: lean 0-15 (towards the window with a higher
index) and height 0-7, image number height * 16 + lean (art/upic_build.py candle_frames).

The flames answer the weather seen through the window, a moment later:

- Draught. Wind along the facade lowers the pressure outside the window (Bernoulli), so room air leaks out
  through the window frame at a speed that grows with the wind speed, whatever its direction. Only the snow's
  mean wind drives it: the gusts and eddies the flakes show do not
  reach the candles (the frame and the room smooth them away), so no visible gust is followed by a flame
  movement a fixed moment later. The draught passes the window frame and then the candles from the nearest
  (candle 2, x 254) inwards, through first-order lags of 2^LAG = 8 frames each, seven eighths as strong at each
  step: when the wind rises over several seconds, the flames lean slowly towards the window, the nearest most.
- Turbulence. The faster the draught, the more the flame flickers, and the faster: a quick phase (10-12 Hz in
  still air, a candle's own flicker frequency, faster with a higher fire and with the draught, as vortex
  shedding scales with the flow speed) shakes the height and the lean with an amplitude that doubles at each
  8 units of draught (intensity 0-2). In still air the flicker stays small.
- Sway. Each flame also sways slowly on its own (a convection sway of about 1-1.7 s at a middle fire level, slower
  at a low fire, faster at a high one), with a different rate per candle, so the three never sway in step. In still
  air the quick phase still flickers the lean and the height by about one step (after the user's review of the 1.0.2
  scene fixes: "the candles barely move").
- A bent flame is shorter: the height falls by one step per 8 units of draught.
- Lean and height move at most one step per frame towards their targets, so the flames never jump.
No random numbers: the flicker and the sway are the candles' own; the slow lean comes from the mean wind.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snow_model  # noqa: E402

LEANS, HEIGHTS = 16, 8
LEAN_REST = 5                        # lean index in still air; the sway and the flick move it round this
LAG = 3                              # draught += (source - draught) >> 3 per stage: 8 frames (0.16 s)
SHIMMER = (53, 58, 51)               # quick phase step per frame (1/256 turn), plus level >> 4
PHASE0 = (0x00, 0x55, 0xAA)
SWAY = (1, 2, 3)                     # slow sway phase step per frame (1/256 turn), plus level >> 4: 1.0-1.7 s at a
                                     # middle fire level, slower at a low fire and faster at a high one
SWAY0 = (0x40, 0xD0, 0x10)
SHTAB = (3, 2, 1, 1, 1, 1, 1, 1)     # 3 - min(2, draught >> 5), by draught >> 5
HEIGHT_BASE = 2

SIN = [snow_model.signed(v) for v in snow_model.sine_table()]   # the engine's table at $0d00, +-12


class Candles:
    def __init__(self):
        self.dr = [0, 0, 0, 0]       # draught in 1/4 units (0-200): candles 0-2 and the window frame (3)
        self.ps = list(PHASE0)
        self.ss = list(SWAY0)
        self.lean = [LEAN_REST] * 3
        self.height = [3] * 3
        self.intensity = [0] * 3     # for plots and tests only

    def step(self, wind_hi, level, eddy_off=0, eddy_t=0):
        """The snow's state (art/snow_model.py, native/upic/effects.s): wind_hi, signed high byte of the mean
        wind; eddy_off, the near layer's eddy displacement (eddy >> 6, eddy_off+3); eddy_t, the eddy field's
        own phase. level: smoothed fire level 0-63. Returns the three image numbers (candle 0, 1, 2)."""
        lv = level >> 4
        # the air along the window frame: the snow's mean wind only (after the user's review: the eddies made the
        # candles answer each visible gust about 0.3 s later, a link a viewer learns within minutes)
        w = wind_hi & 0xFF
        air = w if w < 0x80 else w ^ 0xFF               # |wind|, as the 6502's one's complement
        self.air = air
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
            flick = SIN[(self.ps[k] + 64) & 0xFF] >> (3 - i)                     # = (cos << i) >> 3
            self.ss[k] = (self.ss[k] + SWAY[k] + lv) & 0xFF                       # the slow sway
            target = LEAN_REST + (dr >> 3) + flick + (SIN[self.ss[k]] >> 2)
            assert target >= 0                                                   # 5 - 2 - 3 at the least
            target = min(LEANS - 1, target)
            self.lean[k] += int(target > self.lean[k]) - int(target < self.lean[k])
            target = HEIGHT_BASE + lv + (SIN[self.ps[k]] >> (3 - i)) - (dr >> 5)  # a bent flame is shorter
            target = min(HEIGHTS - 1, max(0, target))
            self.height[k] += int(target > self.height[k]) - int(target < self.height[k])
            out[k] = self.height[k] * LEANS + self.lean[k]
        return out


def low_tables():
    """Low-block bytes ($0c00 + offset) with the candle tables and start state (native/upic/effects.s)."""
    c = Candles()
    return {0x287: bytes(c.lean) + bytes(c.height) + bytes([0xFF] * 3),          # cd_lean, cd_h, cand_last
            0x368: bytes(4) + bytes(SHIMMER) + bytes(c.ps) + bytes(c.ss) + bytes(SHTAB)}
    # $0f68 cd_dr (4), $0f6c cd_srate, $0f6f cd_ps, $0f72 cd_ss, $0f75 cd_shtab (8)
