#!/usr/bin/env node
// Render a circular SIDWave master score into a per-frame ten-SID register stream (docs/STATE.md, version 1; version 2
// when the score has a `sampler:` block, see below).
//
// The master score is too long to compile as one PRG, so its timeline is cut into windows. Each window is
// compiled by the unmodified SIDWave compiler together with pre-roll entries (taken cyclically, so window 0's
// pre-roll is the end of the cycle) and a short tail, and traced on SIDWave's 6502 emulation of its own player.
// Windows are spliced at a frame where both traces hold the same register state.
//
// Self-verification: after tracing, every window is compared with the independent score oracle
// (tools/render_fidelity.py, which parses the YAML grooves without SIDWave). The SIDWave player plays wrong notes for
// some pre-roll/post-roll combinations, so a window whose note events (gate, pitch, waveform) differ from the score is
// retraced with other context entries until one matches; if none does, the render fails with a report. When the
// stream is complete, the whole-stream comparison runs and its summary is written to the stats JSON.
//
// Usage: node tools/render_stream.mjs <master.yaml> [-o build/music.reu] [--window-bars 48] [--pre-bars 16]
//        [--voice-delay 2:1,14:2,...] (delay all register writes of the given voices by N frames)
//        [--no-verify] (skip the oracle checks)  [--no-sustain-fix] (keep sustain raises under a held gate; the gate then fails)  [--stats build/stream-stats.json] [--from N --to M]   (entry range: excerpt, not circular)

import { readFileSync, writeFileSync, mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, resolve } from "node:path";

const SIDWAVE = resolve(process.env.SIDWAVE_DIR ?? new URL("../../sidwave/sidwave", import.meta.url).pathname);
const { parseSidwave } = await import(`${SIDWAVE}/dist/sidwave.js`);
const { traceDocument } = await import(`${SIDWAVE}/dist/compose/trace.js`);
const { compileSidwaveToPrg, sidwaveSamplerEvents } = await import(`${SIDWAVE}/dist/sidwaveCompiler.js`);
const { Cpu6502 } = await import(`${SIDWAVE}/dist/sidwaveEmulator.js`);
const { parse: yamlParse, stringify: yamlStringify } = await import(`${SIDWAVE}/../node_modules/yaml/dist/index.js`);

// Sampler (Ultimate Audio, SIDWave 1.7). The SID registers are traced from the score without its sampler voices, so
// they are the bytes the SID-only score always gave. The sampler register writes come from sidwaveSamplerEvents for
// the whole document (one allocation; a window would have to be given samplerOriginBeats), and are merged by absolute
// frame, after splicing, as `$FD offset value` records after the SID writes of their frame.
const SAMPLER_RECORD = 0xfd;
const SAMPLER_MAX_OFFSET = 0xdf;   // $DF20 + $DF = $DFFF
const SAMPLER_VOICES = 7;
const isSamplerId = (id) => typeof id === "string" && /^u[1-9][0-9]*$/.test(id);

/** The score as the SID render sees it: no sampler block, no sampler voices, no sampler layers. */
function withoutSampler(master) {
  if (!master.sampler) return master;
  const sid = { ...master, sidwave: 1.6, voices: master.voices.filter((v) => !isSamplerId(v.id)) };
  delete sid.sampler;
  sid.timeline = master.timeline.map((e) => {
    if (typeof e !== "object" || !e.layers) return e;
    return { ...e, layers: Object.fromEntries(Object.entries(e.layers).filter(([k]) => !isSamplerId(k))) };
  });
  return sid;
}

/** The score reduced to its sampler: the SID voices of the whole cycle exceed SIDWave's limit of 255 voice/pattern
 *  combinations, the sampler voices alone are few. Timeline entries keep their length, meter and tempo. */
function samplerOnly(master) {
  const doc = { sidwave: 1.7, title: master.title, tempo: master.tempo, mode: master.mode, meter: master.meter, sampler: master.sampler,
    voices: master.voices.filter((v) => isSamplerId(v.id)) };
  doc.timeline = master.timeline.map((e) => {
    const { section, bars, meter, tempo } = e;
    return { section, bars, ...(meter === undefined ? {} : { meter }), ...(tempo === undefined ? {} : { tempo }),
      layers: Object.fromEntries(Object.entries(e.layers ?? {}).filter(([k]) => isSamplerId(k))) };
  });
  return doc;
}

/** The only encoder of sampler writes into stream records: [offset, value] pairs -> $FD offset value bytes. */
function encodeSamplerWrites(writes, out) {
  for (const [offset, value] of writes) {
    if (!(Number.isInteger(offset) && offset >= 0 && offset <= SAMPLER_MAX_OFFSET && Math.floor(offset / 32) < SAMPLER_VOICES)
        || !(Number.isInteger(value) && value >= 0 && value <= 255)) throw new Error(`bad sampler write offset ${offset} value ${value}`);
    out.push(SAMPLER_RECORD, offset, value);
  }
}

/** Sampler writes of the whole document as Map(frame -> writes) for the stream frames [base, base + totalFrames), plus the bank. */
function samplerEvents(full, base, totalFrames, entryTotal) {
  const doc = parseSidwave(samplerOnly(full), { readFile: (f) => readFileSync(resolve(REPO, "music", f)) });
  const ev = sidwaveSamplerEvents(doc, { loop: false });
  if (ev.totalFrames !== entryTotal) throw new Error(`sampler timeline has ${ev.totalFrames} frames, the stream ${entryTotal}`);
  const frames = new Map();
  let writes = 0;
  for (const [f, w] of ev.frames) {
    if (f < base || f >= base + totalFrames || !w.length) continue;
    frames.set(f - base, w);
    writes += w.length;
  }
  return { frames, writes, bank: ev.bank, spans: ev.spans };
}

/** The bank next to the stream, in the files `sidwave compile` writes for `load: external`. */
function writeBank(out, sampler, config) {
  const stem = out.replace(/\.[^./]+$/, "");
  writeFileSync(`${stem}.ua.bin`, sampler.bank.bytes);
  writeFileSync(`${stem}.ua.json`, `${JSON.stringify({ base: config.base, load: config.load, target: config.target ?? "c64u", size: sampler.bank.bytes.length, entries: sampler.bank.entries }, null, 2)}\n`);
}


const PAL_FPS = 985248 / 19656;
const BASES = [0xd400, 0xd480, 0xd500, 0xd580, 0xd420, 0xd4a0, 0xd520, 0xd5a0, 0xd440, 0xd460];
const NREG = 250;
const MAX_SIDWAVE_TICK_CYCLES = 50_000; // offline trace ceiling from tools/stream_checks.py
// index = sid * 25 + reg, from a write offset relative to $D400
const OFFSET_TO_INDEX = new Int16Array(0x400).fill(-1);
BASES.forEach((base, sid) => { for (let r = 0; r < 25; r++) OFFSET_TO_INDEX[base - 0xd400 + r] = sid * 25 + r; });

function args(argv) {
  const o = { out: "build/music.reu", windowBars: 48, preBars: 16, postBars: 4, stats: null, from: null, to: null, voiceDelay: {}, verify: true, sustainFix: true };
  const rest = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "-o") o.out = argv[++i];
    else if (a === "--window-bars") o.windowBars = +argv[++i];
    else if (a === "--voice-delay") for (const kv of argv[++i].split(",")) { const [v, d] = kv.split(":"); o.voiceDelay[+v] = +d; }
    else if (a === "--pre-bars") o.preBars = +argv[++i];
    else if (a === "--post-bars") o.postBars = +argv[++i];
    else if (a === "--no-verify") o.verify = false;
    else if (a === "--no-sustain-fix") o.sustainFix = false;
    else if (a === "--stats") o.stats = argv[++i];
    else if (a === "--from") o.from = +argv[++i];
    else if (a === "--to") o.to = +argv[++i];
    else rest.push(a);
  }
  o.input = rest[0];
  if (!o.input) throw new Error("usage: render_stream.mjs <master.yaml> [options]");
  return o;
}

function beatsPerBar(meter) {
  if (meter === undefined) return 4;
  const sig = typeof meter === "object" ? meter.sig : meter;
  if (typeof sig === "number") return sig;
  const [n, d] = String(sig).split("/").map(Number);
  return (n * 4) / d;
}

/** Frames of one timeline entry; refuses tempos that do not give a whole number of frames. */
function entryFrames(master, entry) {
  if (typeof entry !== "object" || entry.bars === undefined) throw new Error("timeline entries must be inline objects with bars");
  const tempo = entry.tempo ?? master.tempo;
  if (typeof tempo !== "number") throw new Error("tempo ramps are not supported by the window renderer");
  const beats = entry.bars * beatsPerBar(entry.meter ?? master.meter);
  const frames = (beats * 60 / tempo) * PAL_FPS;
  if (Math.abs(frames - Math.round(frames)) > 0.01) throw new Error(`entry ${entry.section ?? "?"}: ${frames.toFixed(3)} frames is not whole; use a grid tempo`);
  return Math.round(frames);
}

function traceWindowInProcess(master, entries, label) {
  const doc = { ...master, timeline: entries };
  delete doc.loop_to; delete doc.length_bars; delete doc.end;
  let parsed;
  try { parsed = parseSidwave(doc); } catch (e) { throw new Error(`${label}: ${e.message}`); }
  const total = entries.reduce((s, e) => s + entryFrames(master, e), 0);
  const compiled = compileSidwaveToPrg(parsed, { loop: true });
  const t = traceDocument(parsed, { calls: total, loop: true, compiled });
  if (t.callCount < total) throw new Error(`${label}: traced ${t.callCount} of ${total} frames`);
  // traceDocument drops the init writes; replay init alone to get them (routing, filter, volume set once).
  const mem = new Uint8Array(0x10000);
  mem.set(compiled.prg.subarray(2), compiled.loadAddress);
  mem[0xea31] = 0x60; mem[0x02a6] = 1;
  const init = new Uint8Array(NREG);
  new Cpu6502(mem, { write(a, v) { if (a >= 0xd400 && a < 0xd800) { const i = OFFSET_TO_INDEX[a - 0xd400]; if (i >= 0) init[i] = v; } } }).call(compiled.initAddress, {}, 50_000_000);
  t.initState = init;
  return t;
}

// The SIDWave player sometimes runs away (illegal opcode, or a loop that only ends at the emulator's 20M-cycle
// limit per call). Each window is traced in a child process with a time limit so a runaway can be retried.
function traceWindow(master, entries, label) {
  const dir = mkdtempSync(`${tmpdir()}/sidnoel-trace-`);
  try {
    writeFileSync(`${dir}/in.json`, JSON.stringify({ master, entries, label }));
    const r = spawnSync(process.execPath, [new URL(import.meta.url).pathname, "--trace-child", dir],
      { timeout: +(process.env.TRACE_TIMEOUT_MS ?? 60000), stdio: ["ignore", "ignore", "pipe"], env: { ...process.env, SIDWAVE_DIR: SIDWAVE } });
    if (r.error || r.status !== 0) throw new Error(`${label}: trace child ${r.error ? r.error.code : "exit " + r.status} ${String(r.stderr ?? "").split("\n").find((l) => /Error/.test(l)) ?? ""}`);
    const o = JSON.parse(readFileSync(`${dir}/out.json`, "utf8"));
    // Buffer.from may return a view into Node's shared pool: copy exactly its bytes.
    const buf = (k, T) => { const b = Buffer.from(o[k], "base64"); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
    return { callCount: o.callCount, cycles: buf("cycles", Int32Array), starts: buf("starts", Uint32Array), writes: buf("writes", Uint32Array),
      initState: buf("init", Uint8Array), compile: { prg: { length: o.prgLength } } };
  } finally { rmSync(dir, { recursive: true, force: true }); }
}

if (process.argv[2] === "--trace-child") {
  const dir = process.argv[3];
  const { master, entries, label } = JSON.parse(readFileSync(`${dir}/in.json`, "utf8"));
  const t = traceWindowInProcess(master, entries, label);
  const b64 = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString("base64");
  writeFileSync(`${dir}/out.json`, JSON.stringify({ callCount: t.callCount, cycles: b64(Int32Array.from(t.cycles)), starts: b64(Uint32Array.from(t.starts)),
    writes: b64(Uint32Array.from(t.writes)), init: b64(t.initState), prgLength: t.compile.prg.length }));
  process.exit(0);
}

/** Register state before each requested frame of a trace (state includes the init writes). */
function stateAt(trace, frame, initState) {
  const s = Uint8Array.from(initState);
  for (let i = trace.starts[0]; i < trace.starts[frame]; i++) {
    const idx = OFFSET_TO_INDEX[trace.writes[i] >> 8];
    if (idx >= 0) s[idx] = trace.writes[i] & 255;
  }
  return s;
}

function framesWrites(trace, frame) {
  const out = [];
  for (let i = trace.starts[frame]; i < trace.starts[frame + 1]; i++) {
    const idx = OFFSET_TO_INDEX[trace.writes[i] >> 8];
    if (idx >= 0) out.push([idx, trace.writes[i] & 255]);
  }
  return out;
}


// Registers of SIDs without a configured filter owner (sids.overrides.sidN.filter), and whose voices ask for no
// filter in the score (no filtertable, filter_mod or filter_env), are forced to the configured
// values: cutoff 0, no routing or resonance, filter mode off, volume from the override. SIDWave's player writes
// filter and volume registers for the socket SIDs 9 and 10 ($D455-$D458 for SID 9) that the score does not
// configure (routing of gated voices through a filter, high-pass or 3-off bits, volume ramps), which changes the
// sound of the optional sockets. The note data is unaffected, so those writes are removed from every trace and
// the init state is overridden.
/** True when the score can ask for a filter on a SID that has no filter owner (a voice of the SID uses an instrument
 *  with a filtertable, or has filter_mod / filter_env). Such a SID's filter registers are the score's, not forced. */
function sidUsesFilter(master, sid) {
  const names = new Set(Object.entries(master.instruments ?? {}).filter(([, v]) => v?.filtertable).map(([k]) => k));
  for (const v of master.voices ?? []) {
    if (v.id < (sid - 1) * 3 + 1 || v.id > (sid - 1) * 3 + 3) continue;
    const text = JSON.stringify(v);
    if (text.includes("filter_mod") || text.includes("filter_env")) return true;
    if (text.split(/[^A-Za-z0-9_]+/).some((t) => names.has(t))) return true;
  }
  return false;
}

function forcedRegisters(master) {
  const forced = new Int16Array(NREG).fill(-1);
  const ov = master.sids?.overrides;
  if (!ov) return forced;
  for (let i = 1; i <= BASES.length; i++) {
    const o = ov[`sid${i}`];
    if (!o || o.filter || sidUsesFilter(master, i)) continue;
    const b = (i - 1) * 25;
    forced[b + 21] = 0; forced[b + 22] = 0; forced[b + 23] = 0;
    forced[b + 24] = (o.volume ?? 15) & 15;
  }
  return forced;
}

function applyForced(trace, forced) {
  const n = trace.starts.length - 1, w = [], st = new Uint32Array(n + 1);
  for (let f = 0; f < n; f++) {
    st[f] = w.length;
    for (let i = trace.starts[f]; i < trace.starts[f + 1]; i++) if (forced[OFFSET_TO_INDEX[trace.writes[i] >> 8]] < 0) w.push(trace.writes[i]);
  }
  st[n] = w.length;
  trace.writes = Uint32Array.from(w); trace.starts = st;
  trace.initState = Uint8Array.from(trace.initState);
  for (let k = 0; k < NREG; k++) if (forced[k] >= 0) trace.initState[k] = forced[k];
  return trace;
}

const REPO = resolve(dirname(new URL(import.meta.url).pathname), "..");
function pythonBin() {
  if (process.env.PYTHON) return process.env.PYTHON;
  const venv = `${REPO}/.venv/bin/python`;
  return existsSync(venv) ? venv : "python3";
}

/** Number of entries before entry i whose notes are still sounding at its start (from the score oracle). */
function tieNeeds(yamlPath, n) {
  const r = spawnSync(pythonBin(), [`${REPO}/tools/render_fidelity.py`, "--tie-origins", "--yaml", yamlPath], { encoding: "utf8", maxBuffer: 1 << 26 });
  if (r.status !== 0) { process.stderr.write(`warning: tie origins unavailable (${String(r.stderr).split("\n").filter(Boolean).pop()})\n`); return new Array(n).fill(0); }
  return JSON.parse(r.stdout).map((origin, i) => i - origin);
}

/** Register file after each local frame lf0 .. lf1-1 of a trace (undelayed), as one flat array. */
function windowStates(trace, lf0, lf1) {
  const s = stateAt(trace, lf0, trace.initState);
  const out = new Uint8Array((lf1 - lf0) * NREG);
  for (let f = lf0; f < lf1; f++) {
    for (let i = trace.starts[f]; i < trace.starts[f + 1]; i++) {
      const idx = OFFSET_TO_INDEX[trace.writes[i] >> 8];
      if (idx >= 0) s[idx] = trace.writes[i] & 255;
    }
    out.set(s, (f - lf0) * NREG);
  }
  return out;
}

/** Discrepancies (not allowlisted) between a traced window and the score oracle, for the global frames [k0, k1). */
function verifyWindow(yamlPath, trace, startGlobal, k0, k1, totalFrames, margin = 60) {
  const g0 = Math.max(0, k0 - margin), g1 = Math.min(totalFrames, k1 + margin);
  const lf0 = Math.max(0, g0 - startGlobal), lf1 = Math.min(trace.callCount, g1 - startGlobal);
  const dir = mkdtempSync(`${tmpdir()}/sidnoel-verify-`);
  try {
    writeFileSync(`${dir}/state.bin`, windowStates(trace, lf0, lf1));
    const r = spawnSync(pythonBin(), [`${REPO}/tools/render_fidelity.py`, "--window-state", `${dir}/state.bin`, "--yaml", yamlPath,
      "--f0", String(startGlobal + lf0), "--keep", String(k0), String(k1)], { encoding: "utf8", maxBuffer: 1 << 28 });
    if (r.status !== 0) throw new Error(`window verification failed to run: ${r.stderr || r.error}`);
    return JSON.parse(r.stdout).filter((d) => !d.allowed);
  } finally { rmSync(dir, { recursive: true, force: true }); }
}

function summarizeDisc(disc) {
  const byVoice = {};
  for (const d of disc) (byVoice[d.voice] ??= []).push(d.frame);
  return Object.entries(byVoice).map(([v, fr]) => `voice ${v}: ${fr.length} (${[...new Set(disc.filter((d) => d.voice === +v).map((d) => d.kind))].join(",")}) frames ${fr.slice(0, 6).join(",")}${fr.length > 6 ? ",..." : ""} [${disc.find((d) => d.voice === +v).detail}]`).join("; ");
}


/** Rewrites a sustain increase under a held gate into a one-frame gate-off / gate-on retrigger.
 *
 * The SID envelope only decays toward the sustain level: its comparison is "not equal", so when the sustain nibble
 * of a voice rises above the current envelope level while the gate stays on, the counter keeps decaying past the new
 * level down to zero and the voice is silent until the next gate-on. SIDWave writes such a rise whenever the level of
 * a legato voice (whose gate is held across notes) changes between timeline entries (`levels`, `dyn` crescendos).
 * A retrigger resumes the attack from the current level, so the voice swells to the new level instead of dying.
 * The gate-off is written at the end of the frame that raises the sustain and the gate-on at the start of the next
 * frame, using the voice's control value at that time (waveform and other bits preserved).
 * Returns the list of rewritten events {voice, frame, from, to}. */
function retriggerSustainRaises(frameW, noteStarts) {
  const state = new Uint8Array(NREG);
  const fixes = [];
  const total = frameW.length;
  for (let g = 0; g < total; g++) {
    const prevGate = [], prevSus = [];
    const voices = [];
    for (let sid = 0; sid < 10; sid++) for (let ch = 0; ch < 3; ch++) {
      const ctl = sid * 25 + ch * 7 + 4, sr = ctl + 2;
      voices.push([ctl, sr]);
      prevGate.push(state[ctl] & 1); prevSus.push(state[sr] >> 4);
    }
    for (const [idx, v] of frameW[g]) state[idx] = v;
    voices.forEach(([ctl, sr], k) => {
      if (prevGate[k] && (state[ctl] & 1) && (state[sr] >> 4) > prevSus[k] && g + 1 < total) {
        fixes.push({ voice: k + 1, frame: g, from: prevSus[k], to: state[sr] >> 4 });
        const scheduled = noteStarts[k + 1];
        if (scheduled?.has(g)) {
          frameW[g - 1].push([ctl, state[ctl] & ~1]);
          frameW[g].unshift([ctl, state[ctl]]);
          return;
        }
        frameW[g].push([ctl, state[ctl] & ~1]);
        const onset = scheduled?.has(g + 2) ? g + 2 : g + 1;
        for (let f = g + 1; f < onset; f++) {
          frameW[f] = frameW[f].map(([idx, v]) => [idx, idx === ctl ? v & ~1 : v]);
        }
        frameW[onset]?.unshift([ctl, state[ctl]]);
      }
    });
  }
  return fixes;
}

// Safe order for a full write: per SID, filter and volume last; per voice, gate (control) last.
const SAFE_ORDER = [];
for (let sid = 0; sid < 10; sid++) {
  for (let v = 0; v < 3; v++) for (const r of [0, 1, 2, 3, 5, 6, 4]) SAFE_ORDER.push(sid * 25 + v * 7 + r);
  for (const r of [21, 22, 23, 24]) SAFE_ORDER.push(sid * 25 + r);
}

function main() {
  const o = args(process.argv.slice(2));
  const full = yamlParse(readFileSync(o.input, "utf8"));
  const master = withoutSampler(full);
  let sidYaml = o.input;   // the score the Python oracle reads: the same SID-only score
  let sidDir = null;
  if (full.sampler) { sidDir = mkdtempSync(`${tmpdir()}/sidnoel-sid-`); sidYaml = `${sidDir}/sid.yaml`; writeFileSync(sidYaml, yamlStringify(master, { lineWidth: 0 })); }
  process.on("exit", () => { if (sidDir) rmSync(sidDir, { recursive: true, force: true }); });
  const all = master.timeline;
  const circular = o.from === null;
  const lo = o.from ?? 0, hi = o.to ?? all.length;
  const frames = all.map((e) => entryFrames(master, e));
  const bars = all.map((e) => e.bars * beatsPerBar(e.meter ?? master.meter) / 4); // in 4/4 bar units
  const at = (i) => ((i % all.length) + all.length) % all.length;

  // Windows over [lo, hi)
  const windows = [];
  for (let i = lo; i < hi;) {
    let j = i, b = 0;
    while (j < hi && (b < o.windowBars || j === i)) b += bars[j++];
    windows.push([i, j]);
    i = j;
  }
  const globalStart = [];
  let acc = 0;
  for (let i = lo; i <= hi; i++) { globalStart[i] = acc; if (i < hi) acc += frames[i]; }
  const totalFrames = acc;
  let sampler = null;
  if (full.sampler) {
    const base = frames.slice(0, lo).reduce((a, b) => a + b, 0);
    sampler = samplerEvents(full, base, totalFrames, frames.reduce((a, b) => a + b, 0));
  }

  const forced = forcedRegisters(master);
  // Notes tied across section boundaries: the pre-roll must start at or before the entry where a note sounding at the
  // window start began, or the player has nothing to continue and the tie is silent.
  const needLen = tieNeeds(sidYaml, all.length);
  const retryLog = [];
  const traced = [];
  for (let w = 0; w < windows.length; w++) {
    const [a, b] = windows[w];
    const pre = [], post = [];
    let pb = 0;
    for (let i = a - 1; (pb < o.preBars || pre.length < needLen[a]) && (circular || i >= lo) && pre.length < all.length; i--) { pre.unshift(at(i)); pb += bars[at(i)]; }
    let qb = 0;
    for (let i = b; qb < o.postBars && (circular || i < hi) && post.length < all.length; i++) { post.push(at(i)); qb += bars[at(i)]; }
    const t0 = Date.now();
    // The SIDWave player occasionally runs into data (illegal opcode) for some combinations of entries; the
    // failure depends on where the window starts. It also plays wrong notes (chords of a neighbouring section,
    // held gates, missing notes) for some combinations. Every attempt is therefore traced and then verified against
    // the score oracle; the next context is tried when the trace faults or does not match.
    let trace = null, best = null;
    // Attempts: [entries dropped from the pre-roll start, entries dropped from the post-roll end]; negative values
    // add entries (a longer pre-roll or post-roll), which changes the player's data layout as well.
    const attempts = [[0, 0]];
    for (let dp = 1; dp < pre.length - needLen[a] + 1 && pre.length - dp >= needLen[a]; dp++) attempts.push([dp, 0]);
    for (let dq = 1; dq <= post.length; dq++) attempts.push([0, dq]);
    if (circular || a - pre.length > lo) attempts.push([-1, 0], [-2, 0]);
    if (circular || b + post.length < hi) attempts.push([0, -1], [0, -2], [-1, -1]);
    for (let dp = 1; pre.length - dp >= needLen[a] && dp < pre.length; dp++) for (let dq = 1; dq <= post.length; dq++) attempts.push([dp, dq]);
    attempts.push([-2, -1], [-1, -2], [-2, -2], [-3, 0], [0, -3], [-3, -3]);
    // Sparse pre-roll: a longer pre-roll with one entry left out (the third element). The player's data layout and
    // level/ADSR bookkeeping change with the entries it has seen, and some of those layouts play the score exactly.
    for (const dpx of [-1, -2, -3]) for (let sk = 0; sk < pre.length - dpx - 1; sk++) attempts.push([dpx, 0, sk]);
    const tried = [];
    for (const [dp, dq, skip] of attempts) {
      const extraPre = [], extraPost = [];
      for (let k = 1; k <= -dp; k++) extraPre.unshift(at(a - pre.length - k));
      for (let k = 0; k < -dq; k++) extraPost.push(at(b + post.length + k));
      let pr = dp >= 0 ? pre.slice(dp) : [...extraPre, ...pre];
      if (skip !== undefined) pr = pr.filter((_, k) => k !== skip || k >= pr.length - needLen[a]);
      const po = dq >= 0 ? post.slice(0, post.length - dq) : [...post, ...extraPost];
      if (!po.length && b < hi && needLen[b] > 0) continue;
      if (!circular && (a - pr.length < lo || b + po.length > hi)) continue;
      const idx = [...pr, ...Array.from({ length: b - a }, (_, k) => a + k), ...po];
      const label = `pre ${dp >= 0 ? "-" : "+"}${Math.abs(dp)} post ${dq >= 0 ? "-" : "+"}${Math.abs(dq)}${skip !== undefined ? ` skip-pre-${skip}` : ""}`;
      let t;
      try {
        t = applyForced(traceWindow(master, idx.map((i) => all[i]), `window ${w} [${a},${b})`), forced);
      } catch (e) { tried.push(`${label}: player fault (${e.message.split(": ").slice(1).join(": ").trim()})`); continue; }
      const pf = pr.reduce((x, i) => x + frames[i], 0);
      const peak = Math.max(...t.cycles.slice(pf, pf + globalStart[b] - globalStart[a]));
      if (o.verify && peak >= MAX_SIDWAVE_TICK_CYCLES) {
        tried.push(`${label}: player used ${peak} cycles in a retained frame`);
        continue;
      }
      let disc = [];
      if (o.verify && circular) disc = verifyWindow(o.input, t, globalStart[a] - pf, globalStart[a], globalStart[b], totalFrames);
      if (disc.length) {
        if (!best || disc.length < best.disc.length) best = { disc, label };
        tried.push(`${label}: ${disc.length} discrepancies (${summarizeDisc(disc)})`);
        continue;
      }
      trace = t; pre.splice(0, pre.length, ...pr); post.splice(0, post.length, ...po);
      if (tried.length) {
        process.stderr.write(`window ${w}: retry ${tried.length}: ${label} after ${tried.join("; ")}\n`);
        retryLog.push({ window: w, entries: [a, b], failedAttempts: tried.length, final: label, failed: tried });
      }
      break;
    }
    if (!trace) {
      if (b - a > 1) {
        const middle = a + Math.floor((b - a) / 2);
        process.stderr.write(`window ${w}: splitting entries [${a},${b}) at ${middle} after ${tried.length} failed contexts\n`);
        windows.splice(w, 1, [a, middle], [middle, b]);
        w--;
        continue;
      }
      throw new Error(`window ${w} entries [${a},${b}) frames ${globalStart[a]}-${globalStart[b]}: no context traced and matched the score${best ? `; best (${best.label}): ${summarizeDisc(best.disc)}` : ""}\n  tried: ${tried.join("\n         ")}`);
    }
    const preFrames = pre.reduce((s, i) => s + frames[i], 0);
    // init state: writes made by init are not in the trace; the player clears the SIDs at init, so start from 0
    const init = trace.initState;
    process.stderr.write(`window ${w}: entries [${a},${b}) pre ${pre.length} post ${post.length}, ${trace.callCount} frames, ${Date.now() - t0} ms, PRG ${trace.compile.prg.length} B\n`);
    traced.push({ a, b, trace, preFrames, init, startGlobal: globalStart[a] - preFrames });
  }

  const spliceReport = [];
  const splices = new Map(traced.slice(1).map((window, i) => [globalStart[window.a], i + 1]));
  const voiceControl = SAFE_ORDER.reduce((map, idx) => {
    const reg = idx % 25;
    if (reg < 21) map[idx] = idx - reg + Math.floor(reg / 7) * 7 + 4;
    return map;
  }, new Int16Array(NREG).fill(-1));

  // Switch between verified spans at their score boundary. An idle voice's
  // incoming register state is applied at its next gate-on so the outgoing
  // waveform, pitch and envelope can finish releasing across the cut.
  const frameW = new Array(totalFrames);
  let owner = 0;
  const shadow = new Uint8Array(NREG);
  const source = new Uint8Array(NREG);
  const deferred = new Uint8Array(NREG);
  for (let g = 0; g < totalFrames; g++) {
    const cutting = splices.has(g);
    if (cutting) owner = splices.get(g);
    const tw = traced[owner];
    const lf = g - tw.startGlobal;
    const writes = [];
    const write = (idx, value) => {
      writes.push([idx, value]);
      shadow[idx] = value;
    };
    if (g === 0 || cutting) {
      source.set(stateAt(tw.trace, lf, tw.init));
      const differences = [];
      for (const idx of SAFE_ORDER) {
        const control = voiceControl[idx];
        const idle = cutting && control >= 0 && !(source[control] & 1);
        if (control === idx) deferred[control] = +idle;
        if (idle && control !== idx) continue;
        const want = idle ? shadow[idx] & ~1 : source[idx];
        if (cutting && want === shadow[idx]) continue;
        if (cutting) differences.push(`sid${Math.floor(idx / 25) + 1}.r${idx % 25}:${shadow[idx]}->${want}`);
        write(idx, want);
      }
      if (cutting) spliceReport.push({ window: owner, boundary: g, splice: g, stateDiff: differences.length,
        regs: differences.slice(0, 16) });
    }
    for (const [idx, value] of framesWrites(tw.trace, lf)) {
      source[idx] = value;
      const control = voiceControl[idx];
      if (control >= 0 && deferred[control]) {
        if (control !== idx || !(value & 1)) continue;
        for (const reg of [control - 4, control - 3, control - 2, control - 1, control + 1, control + 2]) {
          if (source[reg] !== shadow[reg]) write(reg, source[reg]);
        }
        deferred[control] = 0;
      }
      write(idx, value);
    }
    frameW[g] = writes;
  }
  const delayOf = new Int16Array(NREG);
  for (const [voice, d] of Object.entries(o.voiceDelay)) {
    const sid = Math.floor((+voice - 1) / 3), ch = (+voice - 1) % 3;
    for (let r = 0; r < 7; r++) delayOf[sid * 25 + ch * 7 + r] = d;
  }
  if (Object.keys(o.voiceDelay).length) {
    const shifted = Array.from({ length: totalFrames }, () => []);
    const late = Array.from({ length: totalFrames }, () => []);
    for (let g = 0; g < totalFrames; g++) for (const wr of frameW[g]) {
      const d = delayOf[wr[0]];
      if (!d) shifted[g].push(wr); else late[(g + d) % totalFrames].push(wr);
    }
    for (let g = 0; g < totalFrames; g++) frameW[g] = shifted[g].concat(late[g]);
  }

  let noteStarts = {};
  if (o.sustainFix && circular && o.verify) {
    const result = spawnSync(pythonBin(), [`${REPO}/tools/render_fidelity.py`, "--yaml", sidYaml, "--note-onsets"],
      { encoding: "utf8" });
    if (result.status !== 0) throw new Error(`could not read score onsets: ${result.stderr || result.error}`);
    noteStarts = Object.fromEntries(Object.entries(JSON.parse(result.stdout)).map(([voice, frames]) =>
      [voice, new Set(frames.map((g) => (g + (o.voiceDelay[voice] ?? 0)) % totalFrames))]));
  }
  const sustainFixes = o.sustainFix ? retriggerSustainRaises(frameW, noteStarts) : [];
  if (sustainFixes.length) process.stderr.write(`WARNING: sustain raises under a held gate rewritten as retriggers (the score should not contain any; fix the dynamics in music/expr.py or the region): ${sustainFixes.length}\n`);

  // Emit, skipping writes that repeat the value the SID already holds
  const out = [];
  const emitted = new Uint8Array(NREG);
  const firstFrame = new Uint8Array(NREG);
  const gateReleased = new Map();
  const frameBytes = new Uint32Array(totalFrames);
  // A SIDWave trace starts with a volume ramp. The native player ramps on
  // launch, so keep the score's mixer level when the stream wraps or splices.
  const overrides = BASES.map((_, sid) => master.sids?.overrides?.[`sid${sid + 1}`]);
  const routes = overrides.map((o) => o?.filter?.route?.reduce((mask, voice) => mask | (1 << (voice - 1)), 0));
  const filterRegs = new Uint8Array(NREG);
  for (let g = 0; g < totalFrames; g++) {
    const startLen = out.length;
    let dirtyFilters = 0;
    const emit = (idx, value) => {
      if (g === 0 || emitted[idx] !== value) { out.push(idx, value); emitted[idx] = value; }
    };
    for (const [idx, value] of frameW[g]) {
      const sid = Math.floor(idx / 25);
      const reg = idx % 25;
      if (reg >= 21) {
        filterRegs[idx] = value;
        dirtyFilters |= 1 << sid;
      } else {
        if ([4, 11, 18].includes(reg) && (emitted[idx] & 1) && !(value & 1)) gateReleased.set(idx, g);
        emit(idx, value);
      }
    }
    for (let sid = 0; sid < BASES.length; sid++) {
      if (!(dirtyFilters & (1 << sid))) continue;
      const base = sid * 25 + 21;
      const [lo, hi, res, mix] = filterRegs.subarray(base, base + 4);
      const route = routes[sid];
      // Keep configured routes when a SIDWave filter owner rests. An owner
      // with no active filter table needs an audible, neutral low-pass.
      const fallback = route && !(mix & 0x70);
      emit(base, lo);
      emit(base + 1, fallback && !lo && !hi ? 0x80 : hi);
      emit(base + 2, route === undefined ? res : (res & 0xf8) | route);
      emit(base + 3, (mix & 0xf0) | (fallback ? 0x10 : 0) | (overrides[sid]?.volume ?? (mix & 15)));
    }
    if (g === 0) firstFrame.set(emitted);
    if (sampler?.frames.has(g)) encodeSamplerWrites(sampler.frames.get(g), out);
    out.push(0xff);
    frameBytes[g] = out.length - startLen;
  }
  out.push(0xfe);

  // Compare the emitted states on either side of the wrap.
  let wrapDiff = null;
  if (circular) {
    wrapDiff = [];
    for (let k = 0; k < NREG; k++) {
      if (emitted[k] === firstFrame[k]) continue;
      const reg = k % 25;
      if (reg < 21) {
        const control = k - reg + Math.floor(reg / 7) * 7 + 4;
        if (!((emitted[control] | firstFrame[control]) & 1) &&
            totalFrames - (gateReleased.get(control) ?? -150) >= 150) continue;
      }
      wrapDiff.push(`sid${Math.floor(k / 25) + 1}.r${reg}:${emitted[k]}->${firstFrame[k]}`);
    }
  }

  const stream = Uint8Array.from(out);
  const STREAM_OFFSET = 0x100000;
  const image = new Uint8Array(STREAM_OFFSET + stream.length);
  const header = image.subarray(0, 256);
  header.set([..."SIDNOEL1"].map((c) => c.charCodeAt(0)), 0);
  header[8] = sampler && sampler.writes ? 2 : 1;   // version 2 only when the stream has sampler records
  const put24 = (off, v) => { header[off] = v & 255; header[off + 1] = (v >> 8) & 255; header[off + 2] = (v >> 16) & 255; };
  put24(9, totalFrames); put24(12, STREAM_OFFSET); put24(15, stream.length); put24(18, 0x100); put24(21, 0);
  header[24] = stream.reduce((s, b) => (s + b) & 255, 0);
  // build id: CRC32 of the stream, little endian, at offset 25 (the player reloads the image when it differs)
  let crc = ~0;
  for (const b of stream) { crc ^= b; for (let k = 0; k < 8; k++) crc = (crc >>> 1) ^ (0xedb88320 & -(crc & 1)); }
  crc = ~crc >>> 0;
  header[25] = crc & 255; header[26] = (crc >>> 8) & 255; header[27] = (crc >>> 16) & 255; header[28] = crc >>> 24;
  image.set(stream, STREAM_OFFSET);
  if (stream.length > 0xf00000) throw new Error(`stream ${stream.length} bytes exceeds 15 MB`);
  mkdirSync(dirname(o.out), { recursive: true });
  writeFileSync(o.out, image);
  const stem = o.out.replace(/\.[^./]+$/, "");
  for (const ext of [".ua.bin", ".ua.json"]) rmSync(`${stem}${ext}`, { force: true });   // no stale bank beside a stream
  if (sampler && sampler.writes) writeBank(o.out, sampler, full.sampler.bank);

  const sorted = Array.from(frameBytes).sort((x, y) => x - y);
  const stats = {
    frames: totalFrames, seconds: +(totalFrames / PAL_FPS).toFixed(2), streamBytes: stream.length,
    bytesPerFrame: { mean: +(stream.length / totalFrames).toFixed(1), p99: sorted[Math.floor(sorted.length * 0.99)], max: sorted[sorted.length - 1] },
    windows: traced.map((t) => ({ entries: [t.a, t.b], prgBytes: t.trace.compile.prg.length, worstCycles: Math.max(...t.trace.cycles.slice(t.preFrames, t.preFrames + globalStart[t.b] - globalStart[t.a])) })),
    splices: spliceReport, wrapStateDiff: wrapDiff,
  };
  if (sampler) stats.sampler = { writes: sampler.writes, frames: sampler.frames.size, hits: sampler.spans.length, bankBytes: sampler.bank.bytes.length };
  stats.sustainRetriggers = sustainFixes.length;
  stats.sustainRetriggerEvents = sustainFixes.slice(0, 200);
  stats.windowRetries = retryLog;
  stats.verification = { windowsVerified: o.verify && circular, windowsNeedingRetry: retryLog.length, retries: retryLog.reduce((x, r) => x + r.failedAttempts, 0) };
  const bad = spliceReport.filter((s) => s.stateDiff > 0);
  let gateFailed = false;
  if (o.verify && circular) {
    // Full-stream comparison against the oracle (decodes the finished REU image).
    const dir = mkdtempSync(`${tmpdir()}/sidnoel-gate-`);
    try {
      writeFileSync(`${dir}/stats.json`, JSON.stringify(stats));
      const delaySpec = Object.entries(o.voiceDelay).map(([v, d]) => `${v}:${d}`).join(",");
      const r = spawnSync(pythonBin(), [`${REPO}/tools/render_fidelity.py`, "--reu", o.out, "--yaml", sidYaml, "--stats", `${dir}/stats.json`,
        "--delay-spec", delaySpec, "--summary", `${dir}/summary.json`], { encoding: "utf8", maxBuffer: 1 << 28 });
      if (!existsSync(`${dir}/summary.json`)) throw new Error(`fidelity gate failed to run: ${r.stderr}`);
      stats.fidelity = JSON.parse(readFileSync(`${dir}/summary.json`, "utf8"));
      gateFailed = r.status !== 0;
    } finally { rmSync(dir, { recursive: true, force: true }); }
  }
  if (o.stats) writeFileSync(o.stats, JSON.stringify(stats, null, 1));
  console.log(JSON.stringify({ ...stats, windows: stats.windows.length, windowRetries: retryLog.length, splices: `${spliceReport.length} (${bad.length} with state differences)`, wrapStateDiff: wrapDiff && wrapDiff.slice(0, 12) }, null, 1));
  if (gateFailed) {
    process.stderr.write(`FIDELITY GATE FAILED: ${stats.fidelity.discrepancies} discrepancies, ${stats.fidelity.routing_problems ?? 0} routing problems: ${JSON.stringify(stats.fidelity.by_kind_voice)}\n`);
    process.exit(1);
  }
}

main();
