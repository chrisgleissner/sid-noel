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
- Turbulence. The faster the draught, the more the flame flickers, and the faster: a quick phase (about 1 s in
  still air, faster with a higher fire and much faster with the draught, as vortex shedding scales with the flow
  speed) shakes the height and the lean. Its shift comes from SHTAB by draught: in still air at most one step now
  and then, +-1 at 8 units of draught and +-3 from 16. A candle in calm air hardly flickers; the warm air rising
  from the fireplace holds it upright.
- Sway. Each flame sways slowly on its own (+-3 lean steps, one sway in 5.1 s), a third of a turn apart from its
  neighbours, so the three never sway together.
- Height. The flame keeps its height in still air; it does not follow the fire level (the fire's flaring made it
  twitch on 14 % of frames). The wax and the halo follow the fire through the palette instead.
  (After the user's reviews of the scene-fix videos: first "the candles barely move", then "too hectic": a
  frame-by-frame jitter looked like turbulent air or a badly burning candle.)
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
SHIMMER = (1, 2, 3)                  # quick phase step per frame (1/256 turn), plus level >> 4 and draught >> 3:
                                     # about 1 s in still air, a few Hz in a strong draught
PHASE0 = (0x00, 0x55, 0xAA)
SWAY = (1, 1, 1)                     # slow sway phase step per frame (1/256 turn): 5.1 s
SWAY0 = (0x00, 0x55, 0xAA)                # a third of a turn apart, so no two flames sway together or against each other
SHTAB = (4, 3, 2, 2, 2, 2, 2, 2)     # the flicker's shift by draught >> 5: one step at most in still air, +-3 in a
                                     # strong draught
HEIGHT_BASE = 4                      # the flame height in still air; it no longer follows the fire level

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
            sh = SHTAB[(dr >> 3) >> 2]                    # the flicker's shift, by draught (the 6502's table)
            self.intensity[k] = i
            self.ps[k] = (self.ps[k] + SHIMMER[k] + lv + (dr >> 3)) & 0xFF      # sheds faster in a draught
            flick = SIN[(self.ps[k] + 64) & 0xFF] >> sh                     # = (cos << i) >> 3
            self.ss[k] = (self.ss[k] + SWAY[k]) & 0xFF                            # the slow sway
            target = LEAN_REST + (dr >> 3) + flick + (SIN[self.ss[k]] >> 2)
            assert target >= 0                                                   # 5 - 2 - 3 at the least
            target = min(LEANS - 1, target)
            self.lean[k] += int(target > self.lean[k]) - int(target < self.lean[k])
            target = HEIGHT_BASE + (SIN[self.ps[k]] >> sh) - (dr >> 5)       # a bent flame is shorter
            target = min(HEIGHTS - 1, max(0, target))
            self.height[k] += int(target > self.height[k]) - int(target < self.height[k])
            out[k] = self.height[k] * LEANS + self.lean[k]
        return out


def low_tables():
    """Low-block bytes ($0c00 + offset) with the candle tables and start state (native/upic/effects.s)."""
    c = Candles()
    return {0x287: bytes(c.lean) + bytes(c.height) + bytes([0xFF] * 3),          # cd_lean, cd_h, cand_last
            0x368: bytes(4) + bytes(SHIMMER) + bytes(c.ps) + bytes(c.ss) + bytes(SHTAB) + bytes(SWAY)}
    # $0f68 cd_dr (4), $0f6c cd_srate, $0f6f cd_ps, $0f72 cd_ss, $0f75 cd_shtab (8), $0f7d cd_swtab (3)
