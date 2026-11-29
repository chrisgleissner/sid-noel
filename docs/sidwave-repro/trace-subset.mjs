import { readFileSync } from "node:fs";
const S = "/home/chris/dev/c64/sidwave/sidwave";
const { parseSidwave } = await import(`${S}/dist/sidwave.js`);
const { traceDocument } = await import(`${S}/dist/compose/trace.js`);
const { compileSidwaveToPrg } = await import(`${S}/dist/sidwaveCompiler.js`);
const { parse } = await import(`${S}/../node_modules/yaml/dist/index.js`);
const d = parse(readFileSync("build/master.yaml", "utf8"));
const [a, b, mode, voice] = process.argv.slice(2);
const doc = { ...d, timeline: [] }; for (let k = +a; k <= +b; k++) doc.timeline.push(structuredClone(d.timeline[k]));
if (mode === "nofilter") for (const e of doc.timeline) delete e.filter;
if (mode === "scale") for (const e of doc.timeline) for (const k in (e.filter||{})) { const c = e.filter[k].cutoff; if (typeof c === "object") { c.from = Math.round(c.from * +voice); c.to = Math.round(c.to * +voice); } }
if (mode === "const") for (const e of doc.timeline) for (const k in (e.filter||{})) { const c = e.filter[k].cutoff; if (typeof c === "object") e.filter[k].cutoff = c.from; }
if (mode === "one") for (const e of doc.timeline) for (const k in (e.filter||{})) if (k !== voice) delete e.filter[k];
if (mode === "nolevels") for (const e of doc.timeline) delete e.levels;
for (const e of doc.timeline) for (const v of Object.keys(e.layers)) { if ((mode === "drop" && v === voice) || (mode === "only" && v !== voice) || (mode === "keep" && !voice.split(",").includes(v))) delete e.layers[v]; }
const p = parseSidwave(doc); const c = compileSidwaveToPrg(p, { loop: true });
const calls = doc.timeline.reduce((s, e) => s + e.bars * 4 * 44, 0);
const t = traceDocument(p, { calls, loop: true, compiled: c }); console.log("ok", Math.max(...t.cycles));
