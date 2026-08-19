<div align="center">

# 🧠 AURA
### Autonomous Personal AI Operating System

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-6.0-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://typescriptlang.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

**AURA** is a privacy-focused, locally-run AI operating system that gives you a personal AI assistant living right on your desktop — capable of voice commands, desktop automation, document intelligence, reminders, memory, and more.

</div>

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎙️ **NOTTY Voice Agent** | Background wake-word assistant ("Hey Notty") with STT/TTS and desktop action execution |
| 🤖 **AI Chat** | Conversational AI with pluggable providers (OpenAI, local/fallback) |
| 🖥️ **Desktop Automation** | Open apps/files, control media, adjust volume, lock PC, search the web |
| 📄 **Document RAG** | Upload PDFs & Word docs — ask questions, get answers from your own files |
| 🧠 **Persistent Memory** | AURA remembers facts about you across sessions (key-value memory store) |
| ✅ **Task Management** | Create, track, and complete tasks through the UI or voice |
| 🔔 **Smart Reminders** | Time-based reminders with a background checker loop |
| 🛡️ **Security Audit** | Action validation with configurable risk thresholds, full audit log |
| 🔐 **Auth System** | JWT-based authentication with bcrypt password hashing |
| ⚙️ **Settings Panel** | Manage AI provider, security thresholds, and voice preferences in-app |

---

## 🏗️ Architecture

```
AURA/
├── backend/                  # FastAPI Python backend
│   ├── app/
│   │   ├── ai/               # AI provider abstraction (OpenAI / fallback)
│   │   ├── api/              # REST API routers (chat, auth, tasks, voice…)
│   │   ├── core/             # Config, database, security utilities
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── notty/            # NOTTY voice agent (wake-word, STT, TTS, tray)
│   │   │   ├── pipeline/     # Wake-word → STT → TTS pipeline
│   │   │   ├── security/     # Action allowlist & validator
│   │   │   └── system/       # Startup manager, mic tester
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── services/         # Business logic (RAG, memory, reminders…)
│   │   └── tools/            # Desktop, file, system & reminder tools
│   ├── sandbox/              # Demo workspace & media files
│   ├── tests/                # Pytest test suite
│   ├── requirements.txt
│   └── run.py                # Dev server entry point
│
├── frontend/                 # React + TypeScript + Vite frontend
│   └── src/
│       ├── api/              # Axios API client
│       ├── components/       # Reusable UI components
│       ├── context/          # Auth & Theme context providers
│       ├── pages/            # Dashboard, Chat, Tasks, Memory, Settings…
│       └── types/            # TypeScript type definitions
│
├── notty.bat                 # One-click NOTTY tray launcher (Windows)
└── .env.example              # Environment variable template
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Windows** (NOTTY voice agent uses Windows SAPI for TTS)

---

### 1. Clone the Repository

```bash
git clone https://github.com/bibekkumar-sah18/AURA---Autonomous-Personal-AI-Operating-System-ROLE.git
cd AURA---Autonomous-Personal-AI-Operating-System-ROLE
```

### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp ../.env.example ../.env
# Edit .env with your settings (see Configuration section below)

# Start the backend server
python run.py
```

The API will be available at **http://localhost:8000**
Interactive docs: **http://localhost:8000/docs**

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

The frontend will be available at **http://localhost:5173**

### 4. Launch NOTTY (Optional — Windows only)

Double-click **`notty.bat`** from the root directory to launch the NOTTY background voice assistant in the system tray. Say **"Hey Notty"** to activate it.

---

## ⚙️ Configuration

Copy `.env.example` to `.env` and configure:

```env
# Security
SECRET_KEY=your-strong-random-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080   # 7 days

# Database
DATABASE_URL=sqlite:///./aura.db

# AI Provider: "fallback" (no API key needed), "openai", or "local"
AI_PROVIDER=fallback
OPENAI_API_KEY=sk-...              # Required if AI_PROVIDER=openai
OPENAI_API_BASE=https://api.openai.com/v1
AI_MODEL=gpt-4o-mini

# Security Risk Threshold: LOW, MEDIUM, HIGH, CRITICAL
CONFIRMATION_RISK_THRESHOLD=HIGH
```

> **Tip:** Use `AI_PROVIDER=fallback` to run fully offline with no API key required.

---

## 🎙️ NOTTY — Voice Desktop Agent

NOTTY is AURA's always-on background assistant. It runs in the system tray and responds to your voice.

**How it works:**

1. **Say "Hey Notty"** — wake-word detection triggers (low CPU, local)
2. NOTTY responds: *"Yes boss."*
3. **Speak your command** — transcribed via Windows Speech Recognition
4. AURA's AI parses the intent and executes the action
5. NOTTY speaks the result back to you via Windows SAPI TTS

**Supported Voice Commands:**

| Category | Examples |
|---|---|
| App Control | *"Open Chrome"*, *"Close Notepad"* |
| File / Folder | *"Open my Documents folder"*, *"Open report.pdf"* |
| Media | *"Play music"*, *"Pause"*, *"Next track"*, *"Volume up"* |
| System | *"Lock the computer"*, *"System status"* |
| Web | *"Search for Python tutorials"*, *"Open youtube.com"* |
| Reminders | *"Remind me to call John at 5 PM"* |

All actions are validated against a strict security allowlist before execution.

---

## 📡 API Overview

| Endpoint Prefix | Description |
|---|---|
| `POST /api/v1/auth/...` | Register, login, JWT token management |
| `GET/POST /api/v1/chat/...` | AI chat & conversation history |
| `GET/POST /api/v1/memory/...` | Read & write personal memory |
| `GET/POST /api/v1/tasks/...` | Task CRUD |
| `GET/POST /api/v1/reminders/...` | Reminder management |
| `POST /api/v1/documents/upload` | Upload PDFs/Word docs for RAG |
| `POST /api/v1/documents/query` | Ask questions about uploaded docs |
| `GET/POST /api/v1/notty/...` | NOTTY voice agent control |
| `GET/POST /api/v1/desktop-agent/...` | Direct desktop action execution |
| `GET /api/v1/system/metrics` | CPU, RAM, disk usage |
| `GET/POST /api/v1/security/...` | Audit log & risk management |

Full interactive API docs: **http://localhost:8000/docs**

---

## 🧪 Running Tests

```bash
cd backend
venv\Scripts\activate
pytest tests/ -v
```

---

## 🛡️ Privacy & Security

- **100% local by default** — no data leaves your machine when using `AI_PROVIDER=fallback`
- All uploaded documents are stored locally under `backend/uploads/`
- JWT authentication with bcrypt password hashing
- Desktop actions validated against a configurable security allowlist
- Risk threshold (`LOW` → `CRITICAL`) determines which actions require confirmation

---

## 🔧 Tech Stack

**Backend**
- [FastAPI](https://fastapi.tiangolo.com/) — async Python web framework
- [SQLAlchemy](https://sqlalchemy.org/) — ORM with SQLite
- [Pydantic v2](https://docs.pydantic.dev/) — data validation
- [PyJWT](https://pyjwt.readthedocs.io/) + [passlib](https://passlib.readthedocs.io/) — auth
- [PyPDF](https://pypdf.readthedocs.io/) + [python-docx](https://python-docx.readthedocs.io/) — document parsing

**Frontend**
- [React 19](https://react.dev/) + [TypeScript](https://typescriptlang.org/)
- [Vite 8](https://vitejs.dev/) — blazing-fast build tool
- [Tailwind CSS 4](https://tailwindcss.com/) — utility-first styling
- [Lucide React](https://lucide.dev/) — icon library
- [Axios](https://axios-http.com/) — HTTP client

**NOTTY Agent**
- Windows SAPI — text-to-speech
- Windows Speech Recognition — speech-to-text
- System tray integration via `pystray`

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push and open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

<div align="center">

Built with ❤️ by [bibekkumar-sah18](https://github.com/bibekkumar-sah18)

</div>
