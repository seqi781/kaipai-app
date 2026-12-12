## What it costs

Kaipai itself is free, on Kaipai Web and Kaipai Local alike. What you pay for is the AI model:

- Kaipai Local: with Claude Code signed in on your computer, it uses your Claude subscription;
- Kaipai Local and Kaipai Web: enter an API key (Anthropic, OpenAI, DeepSeek, OpenRouter …) and pay the model provider for what you use;
- Kaipai Web: when the site provides a shared key, a new account has a trial allowance that costs you nothing; after it, enter your own key. See [Kaipai Web](web.md).

Some numbers to go by: the 35 short videos made in one night cost about $0.30 each (Claude Sonnet). What each video cost is on the [Videos page](https://seqi.usehooo.com/en/works/).

Every turn of the conversation shows what it cost. Workflows and background tasks can have a spending limit ($2 per run by default) and stop when they reach it.

Some plugins charge separately: “AI images, video & voice” charges per image, per second and per character, and ElevenLabs by usage; the prices are in the plugin descriptions. Local voice-over (Kokoro, Piper) is free, and Codex images use the ChatGPT plan Codex is signed in with, so nothing is billed on Kaipai's side.

## Privacy: Kaipai Local

- Your footage stays on your computer. To understand it, Kaipai sends frames and text taken from it to the AI model you chose.
- Kaipai Local sends anonymous usage data once a day to help improve Kaipai: the version, the system, whether each turn worked, how long it took and what it cost, and which tools it used. No conversations, file names, footage or keys.
- You can see everything that's sent under “Plugins → This computer”, and turn it off there at any time, or run `kaipai telemetry off` in a terminal.

## Privacy: Kaipai Web

- The server stores your user name, your password (only a salted hash; nobody can read the original), the sign-in cookie, and the footage you upload, your projects, your settings and the keys you enter.
- These are used only to let you use Kaipai, and are not sold to or shared with anyone. Only you can see your projects, and each person's Kaipai is kept apart from the others.
- Your conversations with Kaipai, and frames and text taken from your footage, go to the model provider you chose; their privacy policies apply.
- The only cookie is the one signing in needs; there are no advertising or analytics cookies.
- To export or delete your account and all its data, contact Kaipai Web's admin.
- Kaipai Web's own “Privacy” page (at the bottom of its sign-in page) is the one that counts.

If your footage shouldn't leave your computer, use Kaipai Local.
