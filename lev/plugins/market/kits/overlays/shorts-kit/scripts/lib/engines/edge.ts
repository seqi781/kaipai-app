import {join} from "node:path";
import type {Engine, Timed} from "./types";

/**
 * Microsoft Edge online voices: free, no key, good English. One request per
 * line, with word boundaries from the service.
 *
 * 开拍: through the Python edge-tts in the plugin's environment ($PYTHON); the
 * JavaScript client (`edge-tts-universal`) hangs on servers where the Python
 * one answers.
 *
 * The service can hang or return no audio; every call has a hard timeout and
 * a short retry with backoff. A transient empty stream is not a script
 * failure: do not rewrite the line that happened to fail (§4).
 */
const TIMEOUT_MS = 60_000;
const RETRIES = 2;

const PY = `
import asyncio, json, sys, edge_tts
text, voice, out = sys.argv[1], sys.argv[2], sys.argv[3]
async def main():
    c = edge_tts.Communicate(text, voice=voice, boundary="WordBoundary")
    words, n = [], 0
    with open(out, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"]); n += len(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"start": ch["offset"] / 1e7, "end": (ch["offset"] + ch["duration"]) / 1e7})
    if not n:
        sys.exit("no audio received")
    print(json.dumps(words))
asyncio.run(main())
`;

const once = async (text: string, voice: string, file: string) => {
  const proc = Bun.spawn([process.env.PYTHON || "python3", "-c", PY, text, voice, file], {stdout: "pipe", stderr: "pipe"});
  const timer = setTimeout(() => proc.kill(), TIMEOUT_MS);
  const [out, err, code] = await Promise.all([new Response(proc.stdout).text(), new Response(proc.stderr).text(), proc.exited]);
  clearTimeout(timer);
  if (code !== 0) throw new Error(err.trim().split("\n").pop() || `edge-tts exited ${code}`);
  return JSON.parse(out) as Timed[];
};

export const edge: Engine = {
  name: "edge",
  defaultVoice: "en-US-AndrewNeural",
  synth: async (lines, voice, work) => {
    const out = [];
    for (const [i, l] of lines.entries()) {
      const file = join(work, `line-${i}.mp3`);
      let last: unknown;
      let words: Timed[] | undefined;
      for (let attempt = 0; attempt <= RETRIES && !words; attempt++) {
        if (attempt) await Bun.sleep(1500 * attempt);
        try {
          words = await once(l.spoken, voice.voice ?? edge.defaultVoice, file);
        } catch (e) {
          last = e;
          console.warn(`  ! edge line ${i + 1} attempt ${attempt + 1}: ${(e as Error).message}`);
        }
      }
      if (!words) throw new Error(`edge failed on line ${i + 1} ("${l.spoken.slice(0, 40)}…"): ${(last as Error)?.message}`);
      out.push({file, lines: [{start: 0, end: Number.POSITIVE_INFINITY, words}]});
      process.stdout.write(".");
    }
    process.stdout.write("\n");
    return out;
  },
};
