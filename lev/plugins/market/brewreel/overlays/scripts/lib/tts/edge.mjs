// ============================================================
// 开拍 overlay: Microsoft Edge's online voices, free and without a key, through the Python edge-tts in the
// plugin's environment ($PYTHON). One request per line; the service's word boundaries become the subtitle
// timings (aligned to the line by wordsFromSubtitle, like the paid providers).
// The service can hang or return no audio: every call has a timeout and two retries.
// ============================================================
import {spawn} from 'node:child_process';
import fs from 'node:fs';
import {toSegments, TtsError} from './http.mjs';
import {wordsFromSubtitle} from './timing.mjs';
import {mp3DurationMs} from './wav.mjs';

export const id = 'edge';
export const DEFAULT_MODEL = 'edge';
export const MODELS = ['edge'];
/** zh: a calm male narrator; en: a warm male narrator. Any Edge voice name ("zh-CN-XiaoxiaoNeural") works. */
export const DEFAULT_VOICE = {zh: 'zh-CN-YunyangNeural', en: 'en-US-AndrewNeural'};
const TIMEOUT_MS = 60_000;
const RETRIES = 2;

const PY = `
import asyncio, json, sys, edge_tts
text, voice, rate, out = sys.argv[1:5]
async def main():
    c = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    words, n = [], 0
    with open(out, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"]); n += len(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"], "b": ch["offset"] / 1e4, "e": (ch["offset"] + ch["duration"]) / 1e4})
    if not n:
        sys.exit("no audio received")
    print(json.dumps(words, ensure_ascii=False))
asyncio.run(main())
`;

const once = (args) =>
  new Promise((resolve, reject) => {
    const p = spawn(process.env.PYTHON || 'python3', ['-c', PY, ...args], {stdio: ['ignore', 'pipe', 'pipe']});
    let out = '';
    let err = '';
    const timer = setTimeout(() => p.kill(), TIMEOUT_MS);
    p.stdout.on('data', (d) => (out += d));
    p.stderr.on('data', (d) => (err += d));
    p.on('error', (e) => (clearTimeout(timer), reject(e)));
    p.on('close', (code) => {
      clearTimeout(timer);
      if (code === 0) resolve(out);
      else reject(new Error(err.trim().split('\n').pop() || `exit ${code}`));
    });
  });

/**
 * @param {string} text the line (without {})
 * @param {{outBase: string, lang?: 'zh'|'en', speed?: number, voiceId?: string, log?: (s: string) => void}} opts
 */
export async function synthesize(text, opts) {
  const lang = opts.lang === 'en' ? 'en' : 'zh';
  // a voice id written for another provider (a MiniMax one, say) means nothing here: use the default
  const voice = /^[a-z]{2,3}-[A-Z]{2,4}(-\w+)?-\w+Neural$/.test(opts.voiceId ?? '') ? opts.voiceId : DEFAULT_VOICE[lang];
  const speed = Number.isFinite(opts.speed) && opts.speed > 0 ? opts.speed : 1;
  const pct = Math.round((speed - 1) * 100);
  const rate = `${pct >= 0 ? '+' : ''}${pct}%`;
  const audioPath = `${opts.outBase}.mp3`;
  let words = null;
  let last;
  for (let n = 0; n <= RETRIES && !words; n++) {
    try {
      words = JSON.parse(await once([text, voice, rate, audioPath]));
    } catch (e) {
      last = e;
      opts.log?.(`edge voice: ${e.message}; retrying`);
      await new Promise((r) => setTimeout(r, 1500 * (n + 1)));
    }
  }
  if (!words)
    throw new TtsError('NETWORK', `Edge 配音失败：${last?.message}`, `Edge voice failed: ${last?.message}`, {retryable: true, hint: '检查网络后重试', hintEn: 'check the network and retry'});
  const audio = fs.readFileSync(audioPath);
  const durMs = mp3DurationMs(audio) ?? 0;
  if (!(durMs > 0)) throw new TtsError('BAD_RESPONSE', '读不出 Edge 音频时长', 'could not read the Edge audio duration');
  const subtitle = toSegments(words);
  if (subtitle) fs.writeFileSync(`${opts.outBase}.subtitle.json`, JSON.stringify(subtitle, null, 1), 'utf8');
  const t = wordsFromSubtitle(text, lang, durMs, subtitle);
  return {audioPath, ext: 'mp3', durMs: Math.round(durMs), words: t.words, granularity: t.granularity, usageCharacters: 0};
}
