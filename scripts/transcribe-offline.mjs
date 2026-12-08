#!/usr/bin/env node
// Transcrição Parakeet sem Hugging Face (a nuvem do Claude bloqueia huggingface.co).
// Usa o MESMO worker do HyperFrames (janelas, ganho de áudio baixo, retry de lacunas)
// com o modelo parakeet-tdt-0.6b-v3-int8 baixado do GitHub do sherpa-onnx pelo setup.sh.
// Saída: <dir>/transcript.json no mesmo formato de `npx hyperframes transcribe --engine parakeet --json`.
//
// Uso: node scripts/transcribe-offline.mjs <audio-ou-video> -d <dir>
// Só use quando `npx hyperframes models install parakeet` falhar por rede.
import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, writeFileSync, mkdirSync, mkdtempSync, rmSync, realpathSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { join, resolve, dirname } from "node:path";
import { pathToFileURL } from "node:url";

const args = process.argv.slice(2);
const input = args.find((a, i) => !a.startsWith("-") && args[i - 1] !== "-d");
const dIdx = args.indexOf("-d");
const outDir = resolve(dIdx >= 0 ? args[dIdx + 1] : ".");
if (!input) { console.error("uso: transcribe-offline.mjs <arquivo> -d <dir>"); process.exit(2); }

const cache = process.env.HYPERFRAMES_CACHE_DIR || join(homedir(), ".cache", "hyperframes");
const modelDir = join(cache, "parakeet-gh");
for (const f of ["encoder.int8.onnx", "decoder.int8.onnx", "joiner.int8.onnx", "tokens.txt"])
  if (!existsSync(join(modelDir, f))) { console.error(`modelo ausente: ${join(modelDir, f)} (rode bash scripts/setup.sh)`); process.exit(1); }

// runtime sherpa-onnx-node instalado pelo HyperFrames
const opt = join(cache, "optional");
const rt = existsSync(opt) && readdirSync(opt).find((d) => d.startsWith("sherpa-onnx-node@"));
if (!rt) { console.error("runtime sherpa-onnx ausente (rode bash scripts/setup.sh)"); process.exit(1); }
const runtimePath = join(opt, rt, "node_modules", "sherpa-onnx-node");

// dist do HyperFrames (worker + mergeWindowsToWords)
const hfBin = realpathSync(execFileSync("npx", ["-y", "-p", "hyperframes", "sh", "-c", "command -v hyperframes"],
  { encoding: "utf8" }).trim().split("\n").pop());
const dist = join(dirname(dirname(hfBin)), "dist");
const worker = join(dist, "sherpaWorker.js");
const mergeChunk = readdirSync(dist).filter((f) => f.endsWith(".js"))
  .find((f) => /function mergeWindowsToWords/.test(readFileSync(join(dist, f), "utf8")));
if (!existsSync(worker) || !mergeChunk) { console.error("HyperFrames mudou: worker ou mergeWindowsToWords não encontrado"); process.exit(1); }
const { mergeWindowsToWords } = await import(pathToFileURL(join(dist, mergeChunk)).href);

// 16 kHz mono WAV
const tmp = mkdtempSync(join(tmpdir(), "pk-"));
const wav = join(tmp, "a.wav");
execFileSync("ffmpeg", ["-v", "error", "-y", "-i", resolve(input), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav]);

const config = {
  featConfig: { sampleRate: 16000, featureDim: 80 },
  modelConfig: {
    transducer: { encoder: join(modelDir, "encoder.int8.onnx"), decoder: join(modelDir, "decoder.int8.onnx"), joiner: join(modelDir, "joiner.int8.onnx") },
    tokens: join(modelDir, "tokens.txt"), numThreads: 4, provider: "cpu", debug: 0, modelType: "nemo_transducer",
  },
  decodingMethod: "greedy_search",
};
const r = spawnSync(process.execPath, [worker], {
  env: { ...process.env, HYPERFRAMES_PARAKEET_INPUT: JSON.stringify({ wavPath: wav, runtimePath, config }) },
  encoding: "utf8", maxBuffer: 256 * 1024 * 1024,
});
rmSync(tmp, { recursive: true, force: true });
const PREFIX = "HYPERFRAMES_PARAKEET_RESULT:";
const line = (r.stdout || "").split("\n").find((l) => l.startsWith(PREFIX));
if (r.status !== 0 || !line) { console.error("falha no Parakeet:", (r.stderr || "").trim().split("\n").pop()); process.exit(1); }
const windows = JSON.parse(line.slice(PREFIX.length));
const words = mergeWindowsToWords(windows);
mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, "transcript.json"), JSON.stringify(words, null, 2));
console.log(JSON.stringify({ ok: true, model: "parakeet-tdt-0.6b-v3 (GitHub)", transcriptPath: join(outDir, "transcript.json"), wordCount: words.length, durationSeconds: words.at(-1)?.end ?? 0 }));
