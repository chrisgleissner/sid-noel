// Reference SID tones through libsidplayfp-wasm (reSIDfp), the engine of SIDWave's `render`.
// Usage: node tools/sid_reference_render.mjs [path to libsidplayfp-wasm/dist/index.js] > reference.json
// One voice on SID 1, $18 = 15, filter off, attack 0, sustain 15, 440 Hz (PAL): triangle, sawtooth, pulse 50 %,
// for the 8580 and the 6581. Prints {model: {wave: {rms, mean, peak}}} in units of 16-bit full scale (1.0 = 32768),
// measured on the left channel after the first quarter of 2.5 s, the mean removed from the rms.
import fs from "node:fs";

const lib = process.argv[2] ?? "/home/chris/dev/c64/libsidplayfp-wasm/dist/index.js";
const { SidAudioEngine } = await import(lib);
const FREQ = Math.round(440 * 2 ** 24 / 985248);
const WAVES = { triangle: 0x11, sawtooth: 0x21, pulse: 0x41 };

function psid(control, model) {
  const code = [0xA9, 0x0F, 0x8D, 0x18, 0xD4, 0xA9, FREQ & 255, 0x8D, 0, 0xD4, 0xA9, FREQ >> 8, 0x8D, 1, 0xD4, 0xA9, 0, 0x8D, 2, 0xD4,
    0xA9, 8, 0x8D, 3, 0xD4, 0xA9, 0, 0x8D, 5, 0xD4, 0xA9, 0xF0, 0x8D, 6, 0xD4, 0xA9, control, 0x8D, 4, 0xD4, 0x60];
  const header = Buffer.alloc(0x7C);
  header.write("PSID", 0);
  [2, 0x7C, 0, 0x1000, 0x1100, 1, 1].forEach((v, i) => header.writeUInt16BE(v, 4 + 2 * i));
  header.writeUInt32BE(0, 18);
  header.writeUInt16BE((model === "8580" ? 0x20 : 0x10) | 0x04, 0x76);   // PAL, SID model
  const data = Buffer.alloc(2 + 0x101);
  data.writeUInt16LE(0x1000, 0);
  Buffer.from(code).copy(data, 2);
  data[2 + 0x100] = 0x60;
  return new Uint8Array(Buffer.concat([header, data]));
}

const out = {};
for (const model of ["8580", "6581"]) {
  out[model] = {};
  for (const [wave, control] of Object.entries(WAVES)) {
    const eng = new SidAudioEngine({ engine: "residfp" });
    await eng.loadSidBuffer(psid(control, model));
    const pcm = await eng.renderSeconds(2.5);
    const x = new Int16Array(pcm.buffer, pcm.byteOffset, pcm.byteLength / 2);
    const n = x.length / 2;
    let s = 0, s2 = 0, c = 0, peak = 0;
    for (let i = Math.floor(n / 4); i < n; i++) { const v = x[2 * i] / 32768; s += v; s2 += v * v; c++; peak = Math.max(peak, Math.abs(v)); }
    const mean = s / c;
    out[model][wave] = { rms: Math.sqrt(s2 / c - mean * mean), mean, peak, sampleRate: eng.sampleRate ?? null };
    eng.dispose();
  }
}
fs.writeSync(1, JSON.stringify(out, null, 1) + "\n");
