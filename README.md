# bf-chat

A personal, self-hosted copy of **[RisuAI](https://github.com/kwaroran/RisuAI)**
(GPL-3.0, © its authors) that runs entirely in the browser — no backend, chats
never leave the phone. It is built automatically from the unmodified upstream
source (pinned commit) by the GitHub Actions workflow in this repo and served
via GitHub Pages.

**Live site:** https://manichenhere.github.io/bf-chat/

Also included: `card/bf-character-card.json` — a ready-to-import boyfriend
character card (Character Card Spec V2) for English conversation practice. The
same file is published with the site at
https://manichenhere.github.io/bf-chat/bf-character-card.json

## Add it to the iPhone home screen

1. Open the live site in **Safari**.
2. Tap the **Share** button → **Add to Home Screen** → **Add**.
3. It launches full-screen like a real app (RisuAI ships a PWA manifest with
   `display: standalone`).

## Set up the AI (SiliconFlow, free tier)

The app needs an API key to talk to a model. SiliconFlow （硅基流动） offers
free-quota models and an OpenAI-compatible API:

1. Register at https://cloud.siliconflow.cn and create an API key
   (控制台 → API 密钥）. New accounts get free credit; several models are
   marked 免费 (free).
2. In RisuAI, open **Settings → API / Model settings** and add a
   **Custom Provider** (OpenAI-compatible):
   - Endpoint / Base URL: `https://api.siliconflow.cn/v1`
   - API Key: paste your SiliconFlow key
   - Model: pick a free chat model, e.g. `Qwen/Qwen2.5-7B-Instruct`
     (or any model marked free in SiliconFlow's model list)
3. Select that model in the model picker and start chatting.

Menu labels follow the current RisuAI UI and may vary slightly by version.

## Import the boyfriend character card

1. Open https://manichenhere.github.io/bf-chat/bf-character-card.json in
   Safari and save the file (Share → Save to Files), **or** transfer
   `card/bf-character-card.json` from this repo to the phone.
2. In RisuAI, open the character list → **Import Character** (the import /
   download icon) → choose the JSON file.
3. Open a chat with **Ethan** and say hello.

He chats freely in American English, flirts like a boyfriend, gently corrects
English mistakes with the natural phrasing, and adds a Chinese translation of
his lines whenever you ask （翻译） or write in Chinese.

## License / attribution

RisuAI is licensed under **GPL-3.0**; its full source is available at
https://github.com/kwaroran/RisuAI (this deployment builds commit
`7be08696497b7e0f7ae219cf58e1812ef2129df6` from source — no binaries are
redistributed from anywhere else). The character card in `card/` is an
original work released under the same terms as this repository.
