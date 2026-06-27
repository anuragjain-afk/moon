<div align="center">

<!-- Animated title with SVG -->
<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=40&duration=3000&pause=1000&color=7C4DFF&center=true&vCenter=true&width=600&height=80&lines=%F0%9F%8C%99+Moon+AI+Assistant;Your+Personal+Desktop+AI;Voice+%7C+Text+%7C+Action" alt="Moon AI Assistant" />

<br/>

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/PyQt6-6.x-41CD52?style=for-the-badge&logo=qt&logoColor=white"/>
  <img src="https://img.shields.io/badge/AI-Groq%20%7C%20Gemini-7C4DFF?style=for-the-badge&logo=openai&logoColor=white"/>
  <img src="https://img.shields.io/badge/Platform-Windows-0078D4?style=for-the-badge&logo=windows&logoColor=white"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge"/>
</p>

<p>
  <img src="https://img.shields.io/github/stars/anuragjain-afk/moon?style=social"/>
  <img src="https://img.shields.io/github/forks/anuragjain-afk/moon?style=social"/>
  <img src="https://img.shields.io/github/issues/anuragjain-afk/moon?style=flat-square&color=7C4DFF"/>
</p>

---

*A full-featured, beautifully designed Windows desktop AI assistant — powered by LLMs, with voice I/O, intent-based automation, and a premium dark-mode GUI.*

</div>

---

## 🖥️ Interface Preview

<div align="center">
  <img src="assets/screenshot.png" width="500" alt="Moon Desktop GUI" />
  <br/>
  <sub>Moon's sleek dark-mode chat interface with intent badges, voice input, and animated message bubbles.</sub>
</div>

---

## ✨ Features

<div align="center">
  <img src="assets/features.png" width="700" alt="Moon Features Overview" />
</div>

<br/>

| Feature | Description |
|---|---|
| 🤖 **AI Conversations** | Powered by **Groq (LLaMA 3.3 70B)** or **Google Gemini** — fast, natural chat |
| 🌐 **Browser Control** | Open websites, search Google or YouTube by voice or text |
| 🚀 **App Launcher** | Launch Notepad, VS Code, Chrome, Discord, and more |
| 📁 **File Manager** | Create, delete, rename, search files and folders |
| ⚙️ **System Commands** | Screenshot, volume, shutdown, lock, time/date, battery |
| 🎤 **Voice Mode** | Push-to-talk microphone input + Windows SAPI5 text-to-speech |
| 🧠 **Persistent Memory** | Remembers your name, preferences, projects — across sessions |
| 💬 **Desktop GUI** | Premium PyQt6 dark-mode window with fade-in animated chat bubbles |

---

## 📐 Architecture

```
User Input (voice / text)
         ↓
  Intent Detection  ←── keyword + entity matching (modules/intent.py)
         ↓
   Module Router   ←── dispatches to the right handler (moon.py)
         ↓
 ┌───────┴────────────────────────────────────┐
 │                                            │
 browser.py   apps.py   files.py   system.py │
 memory.py    ai.py     voice.py              │
 └───────┬────────────────────────────────────┘
         ↓
  Response → spoken aloud (TTS) + shown in GUI bubble
```

---

## 🗂️ Project Structure

```
MOON/
│
├── main.py              # Entry point  (--cli / --voice / default GUI)
├── moon.py              # Core orchestrator — intent → route → execute
├── config.py            # API keys, paths, settings
│
├── modules/
│   ├── ai.py            # LLM interface (Groq / Gemini backends)
│   ├── intent.py        # Intent detection + entity extraction
│   ├── memory.py        # Long-term memory (profile, preferences, facts)
│   ├── browser.py       # Open sites, Google search, YouTube
│   ├── apps.py          # Launch desktop applications
│   ├── files.py         # Create / delete / rename / search files
│   ├── system.py        # OS commands (shutdown, screenshot, volume…)
│   └── voice.py         # TTS (pyttsx3) + STT (SpeechRecognition)
│
├── ui/
│   ├── app.py           # MoonWindow — main PyQt6 GUI window
│   ├── worker.py        # Background QThread for non-blocking AI calls
│   ├── styles.py        # Dark-mode QSS theme (indigo/obsidian palette)
│   └── components/
│       ├── chat_bubble.py      # Animated fade-in message bubbles
│       ├── input_bar.py        # Text input + mic + send button
│       └── status_indicator.py # Intent/status badge overlay
│
├── data/
│   ├── memory.json      # Persistent user profile
│   ├── history.json     # Rolling conversation log (last 20 turns)
│   └── intents.json     # Intent → site/app/command mappings
│
├── assets/
│   ├── moon_icon.png    # App icon
│   ├── screenshot.png   # GUI preview
│   └── features.png     # Feature banner
│
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### 1. Prerequisites

- Python **3.11+**
- Windows 10/11
- A free API key from [console.groq.com](https://console.groq.com) (or Google Gemini)

### 2. Clone & Install

```bash
git clone https://github.com/anuragjain-afk/moon.git
cd moon
pip install -r requirements.txt
```

### 3. Configure

Edit **`config.py`**:

```python
AI_PROVIDER  = "groq"                     # or "gemini"
GROQ_API_KEY = "your_groq_api_key_here"
```

### 4. Run

```bash
# 🖥️  Desktop GUI  (recommended)
python main.py

# ⌨️  Terminal text mode
python main.py --cli

# 🎤  Terminal voice mode
python main.py --voice
```

---

## 🎮 Usage Examples

<details>
<summary><b>💬 Natural conversation</b></summary>

```
You: What is the time?
Moon: It's 3:14 PM.

You: Tell me a joke
Moon: Why do programmers prefer dark mode? Because light attracts bugs! 🐛
```
</details>

<details>
<summary><b>🌐 Browser & Search</b></summary>

```
You: Open YouTube
Moon: Opening YouTube...

You: Search for Python tutorials on Google
Moon: Searching for Python tutorials...

You: Go to github.com
Moon: Navigating to GitHub...
```
</details>

<details>
<summary><b>🧠 Memory</b></summary>

```
You: My name is Anurag
Moon: Got it! I'll remember that your name is 'Anurag'.

You: I prefer Python and VS Code
Moon: Got it! I'll remember your preferences.

You: What do you know about me?
Moon:
  Profile:
    Name: Anurag
  Preferences:
    Language: Python
    Editor: VS Code
```
</details>

<details>
<summary><b>⚙️ System Commands</b></summary>

```
You: Take a screenshot
Moon: Screenshot saved to your Desktop.

You: What's my battery level?
Moon: Battery is at 78% and charging.

You: Mute volume
Moon: Volume muted.
```
</details>

<details>
<summary><b>📁 File Operations</b></summary>

```
You: Create a file called notes.txt
Moon: Created file: notes.txt

You: Create a folder called Projects
Moon: Created folder: Projects

You: Delete notes.txt
Moon: Deleted notes.txt
```
</details>

---

## 🧩 Supported Intents

| Intent | Example Phrases |
|---|---|
| `ask_ai` | "Explain recursion", "Write me a poem" |
| `open_browser` | "Open YouTube", "Go to github.com" |
| `search_web` | "Search Python tutorials", "Google the news" |
| `open_app` | "Launch Notepad", "Open VS Code", "Start Chrome" |
| `file_operation` | "Create test.txt", "Delete old.py", "Rename a to b" |
| `system_command` | "Screenshot", "What's the time?", "Mute", "Shutdown" |
| `remember_info` | "My name is X", "I prefer dark mode", "I live in Mumbai" |
| `recall_info` | "What's my name?", "What do you know about me?" |

---

## 🛠️ Technology Stack

| Layer | Technology | Why |
|---|---|---|
| Language | Python 3.11+ | Best AI + automation ecosystem |
| AI (primary) | Groq — LLaMA 3.3 70B | Free, fast, powerful |
| AI (alt) | Google Gemini | Premium option |
| GUI | PyQt6 | Native, modern, cross-platform |
| STT | SpeechRecognition + Google | Free online transcription |
| TTS | pyttsx3 (Windows SAPI5) | Offline, no API key needed |
| File ops | pathlib + shutil | Reliable standard library |
| System ops | os + pyautogui + psutil | Windows-native control |
| Memory | JSON files | Simple, portable, zero-dependency |

---

## 🔧 Configuration Reference

```python
# config.py

AI_PROVIDER    = "groq"            # "groq" or "gemini"
GROQ_API_KEY   = "gsk_..."         # Get from console.groq.com
GROQ_MODEL     = "llama-3.3-70b-versatile"
GEMINI_API_KEY = "..."             # Get from aistudio.google.com
GEMINI_MODEL   = "gemini-2.0-flash-lite"

VOICE_MIC_INDEX = None             # None = system default mic
VOICE_LANGUAGE  = "en-IN"         # Language code for STT

MEMORY_FILE  = "data/memory.json"
HISTORY_FILE = "data/history.json"
MAX_HISTORY  = 20                  # Rolling conversation window size

ASSISTANT_NAME = "Moon"
USER_NAME      = "You"
```

---

## 📋 Requirements

```
google-genai        # Google Gemini API
groq                # Groq API (Llama 3.3)
pyautogui           # Screenshots & automation
SpeechRecognition   # Microphone → text (STT)
pyttsx3             # Text → speech (TTS, offline)
pyaudio             # Microphone access
PyQt6               # Desktop GUI
```

Install all at once:
```bash
pip install -r requirements.txt
```

---

## 🗺️ Roadmap

- [x] Phase 1 — AI conversation backbone
- [x] Phase 2 — Intent detection & routing
- [x] Phase 3 — Browser, app, file, system modules
- [x] Phase 4 — Voice interface (TTS + STT)
- [x] Phase 5 — Persistent memory system
- [x] Phase 6 — Desktop GUI (PyQt6)
- [ ] Phase 7 — Wake word detection ("Hey Moon")
- [ ] Phase 8 — Plugin system (weather, calendar, email)
- [ ] Phase 9 — Packaging as a standalone `.exe`

---

## 🤝 Contributing

Contributions are welcome! To get started:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

<div align="center">

Made with ❤️ by [Anurag Jain](https://github.com/anuragjain-afk)

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=16&duration=4000&pause=2000&color=7C4DFF&center=true&vCenter=true&width=500&lines=Thanks+for+checking+out+Moon!+%F0%9F%8C%99;Star+%E2%AD%90+the+repo+if+you+found+it+useful!" alt="Footer" />

</div>
