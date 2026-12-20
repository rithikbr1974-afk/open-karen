# Open Karen

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/rithikbr1974-afk/open-karen)](../../releases)
[![Platform: Windows 10/11 x64](https://img.shields.io/badge/platform-Windows%2010%2F11%20x64-0078D6.svg)](#requirements)
[![Downloads](https://img.shields.io/github/downloads/rithikbr1974-afk/open-karen/total)](../../releases)

**A free, local-first voice assistant for Windows that can actually use your PC.**

![Karen demo](docs/media/karen-demo.gif)

Say **"Karen"**, then ask. She answers out loud in a natural voice, and she can act on what you ask: open apps, click
and type in them, run your PC, read and reply to Gmail, manage your Calendar, see through your webcam, research
topics, remind you, and control your smart home. She also chats with you on Telegram from your phone. The wake word,
the voice, face unlock and hand tracking all run **on your own PC**, and the AI uses free API tiers.

## Highlights
- **Hands-free:** a personal wake word trained on your own voice, plus push-to-talk (Space) and typing. Say "Karen"
  while she talks and she stops and listens.
- **Natural local voice:** Kokoro text-to-speech on your CPU. She starts speaking about a second after the AI's first
  word.
- **Uses your PC:** apps, volume and media, windows, keyboard shortcuts, files, settings, screenshots, and "click
  Save" through Windows UI Automation.
- **Karen Desk, the screen agent:** for jobs with no ready-made tool she looks at the window, then clicks and types
  step by step. You can watch it work and stop it any time.
- **Gmail, Calendar, Drive, Docs, Sheets** (after a one-time Google sign-in).
- **Your phone:** chat with Karen on Telegram (photos, PDFs, voice notes), or pair an Android phone for calls and
  messages.
- **Smart home:** Alexa and Tuya (IR remotes, robot vacuum), asking before high-power appliances.
- **Extras:** webcam "what am I holding?", research reports, meeting notes, study mode, an optional anime avatar, a
  floating Island, reminders, timers and a morning briefing. See [docs/FEATURES.md](docs/FEATURES.md).
- **Asks before it matters:** sends, deletes, shutdowns and high-power appliances need your spoken "yes".
- **Free to run:** Gemini and Groq free tiers; Groq also does cloud speech-to-text, with a local fallback.

## Quick start
1. Download the latest `Open-Karen-v1.1-Windows.zip` from the [Releases page](../../releases). It includes the small `uv`
   tool the setup uses; a git clone or "Download ZIP" works too, as SETUP.bat then fetches `uv` itself.
2. Unzip it to a short path without special characters, such as `C:\OpenKaren`. Avoid OneDrive-synced folders such
   as Documents. Don't run it from inside the zip.
3. Double-click **`SETUP.bat`** (10-20 minutes, about 2.5 GB download). It installs its own Python inside the
   folder, then Karen's packages and models, then asks for your name, city, country and free keys, and offers a microphone check.
4. Double-click **`START_KAREN.bat`**. Say *"Karen, what's the weather?"*, or press **Space** to talk.

Windows SmartScreen may warn about a downloaded `.bat` file: click *More info, then Run anyway*. Every file is plain
text, so you can read it first.

## Requirements
- Windows 10 or 11, **64-bit (x64)**. A normal laptop CPU is enough; no graphics card is needed.
- 8 GB RAM (16 GB is better) and about **4 GB free disk**.
- A microphone and speakers. A webcam is optional (face unlock, "what am I holding?", hand gestures).
- The Microsoft Visual C++ runtime (`winget install Microsoft.VCRedist.2015+.x64`) and the WebView2 runtime, which
  Windows 11 and up-to-date Windows 10 already have.
- A free Gemini and/or Groq API key. The setup shows where to get them.

## What's free and what needs a key
| Feature | Needs |
|---|---|
| Voice, wake word, face unlock, hand tracking | Nothing: runs on your PC |
| Everyday chat | Free Gemini and/or Groq key |
| Cloud speech-to-text | Free Groq key (otherwise local `small.en`, a bit slower) |
| PC control, reminders, timers, weather, news | Same free keys |
| Gmail, Calendar, Drive, Docs, Sheets | Free Google OAuth client (see [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)) |
| Karen on Telegram | Free bot token from @BotFather |
| Free AI pictures | Free Cloudflare account |
| Images, screen agent and power mode at their best | Optional OpenRouter credits (pennies); the screen agent also runs on Groq |
| Alexa, Tuya, Android phone | Your own account or device, see the guide |

## Privacy and safety
- **Local:** wake word, text-to-speech, face unlock, hand tracking, your memories, reminders and notes (`data/`),
  and your voice model (`models/`). Your keys live only in `.env`.
- **Sent to the AI provider you configured:** what you *ask*, as with any AI assistant. Chat goes to Gemini first,
  then Groq, then OpenRouter. Google's free Gemini tier may use prompts to improve Google's products; Groq keeps
  requests up to 30 days for abuse checks unless Zero Data Retention is on.
- **Requests that use tools** (email, calendar, files, camera, screen) go only to the *private* backends: Groq once
  you turn its Zero Data Retention on, and OpenRouter (zero-data-retention providers only). **If you have neither,
  Karen falls back to your first configured backend, e.g. Gemini's free tier, for those requests too.** For mail
  and files, set up one of the two first (the setup wizard asks about Groq).
- **Asks first:** before she sends, deletes, shuts down or switches a high-power appliance, Karen asks "yes or no?"
  out loud. Power mode (hands a bigger job to Open Interpreter) asks before the task and again before risky steps,
  and logs every code block.
- **Karen Desk (screen agent):** she reads windows through UI Automation and, when needed, a marked screenshot, and
  does up to 5 actions per step with live progress. **Press Esc or move the mouse to stop her at once.** Risky
  clicks (buy, send, delete) ask first.
- **Prompt injection:** text in an email or web page can try to steer an AI. Keep the confirm list on and read what
  she asks before saying yes. See [SECURITY.md](SECURITY.md).
- The Cortex ("what was said near me") is off by default; if you turn it on, overheard text stays on your PC for
  24 hours.

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the open-source parts Karen is built on.

## The buttons
| File | What it does |
|---|---|
| `SETUP.bat` | Installs everything and runs the first-time questions. Safe to run again. |
| `START_KAREN.bat` | Opens Karen's window, then listens for "Karen". |
| `CHANGE_SETTINGS.bat` | Changes your name, city and keys (Enter keeps a value). |
| `TRAIN_VOICE.bat` | Teaches Karen **your** voice saying "Karen" (a personal wake word). |
| `TRAIN_FACE.bat` | Teaches Karen your face for face unlock. |
| `TRAIN_HANDS.bat` | Hand-gesture trainer for the 3D viewer and phone mirror. |
| `PHONE_CHAT.bat` | Karen on Telegram: chat, send photos, PDFs and voice notes. |

## Try saying
- "Karen, what's the weather tomorrow?" / "Good morning" (briefing)
- "Karen, remind me to call Mom at 6 pm" / "set a timer for 10 minutes"
- "Karen, open Spotify and play some music" / "turn the volume down" / "take a screenshot"
- "Karen, any new emails?" / "what's on my calendar today?" (after Google sign-in)
- "Karen, what am I holding?" (webcam) / "research the best budget phones"
- "Karen, translate good morning into Spanish" / "start a pomodoro"
- "repeat that" / "say it slower" / "work mode" / "love mode"

## FAQ and troubleshooting
- **SETUP.bat stopped:** check your internet connection and run it again; finished steps are skipped.
- **She doesn't hear "Karen":** run `.venv\Scripts\python.exe main.py --mic` to check the level, or train your own
  wake word with `TRAIN_VOICE.bat`.
- **No answers:** add a key with `CHANGE_SETTINGS.bat`.
- **Unzipped to a folder with spaces or in OneDrive:** move it to something like `C:\OpenKaren`.
- More fixes: [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md). Logs are in `logs\karen.log`.

## Guides
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md): keys, Google, Telegram, phone, Alexa, start with Windows, fixes.
- [docs/TRAINING.md](docs/TRAINING.md): voice, face and hand training.
- [docs/FEATURES.md](docs/FEATURES.md): everything Karen can do.
- [docs/AVATARS.md](docs/AVATARS.md): the anime avatar, your own characters, and motion capture.

## Roadmap
Smoother first-run setup, more Karen Desk skills for everyday apps, a lighter always-on footprint, and a polished
installer. Ideas and votes welcome in the issues.

## Contributing
Bug reports, ideas and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). To report a security
problem privately, see [SECURITY.md](SECURITY.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Licence
Open Karen's own code is under the [MIT licence](LICENSE): use it, change it and share it freely. The models and
libraries it downloads keep their own licences (see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
