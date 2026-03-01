<div align="center">

# ⚡ ResumeForge

### AI-Powered Resume Builder — Free & Open Source

Build professional, ATS-optimized resumes with AI enhancement, multiple premium templates, and multi-format export — all running locally on your machine. No subscriptions. No data collection. Your data stays yours.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

<br />

[**Quick Start**](#-quick-start) · [**Features**](#-features) · [**Templates**](#-templates) · [**API Docs**](#-api) · [**Contributing**](#-contributing)

<br />

<img src="https://img.shields.io/badge/⚠️_NOTE-This_is_a_local_app._No_server_needed.-FFA500?style=for-the-badge" />

</div>

---

## 🚀 Quick Start

```bash
# Clone and run — one command
git clone https://github.com/YOUR_USERNAME/resumeforge.git
cd resumeforge
python deploy.py
```

The deploy script handles everything automatically:
- ✅ Creates Python virtual environment
- ✅ Installs all backend + frontend dependencies
- ✅ Initializes SQLite database
- ✅ Prompts for optional AI API keys
- ✅ Launches both servers
- ✅ Opens the app in your browser

**That's it.** No Docker, no cloud, no configuration files to edit.

> **Requirements:** Python 3.10+ and Node.js 18+ installed on your system.

---

## ✨ Features

### 🎯 Core
- **6 Premium PDF Templates** — Professional, Cyber Dark, Modern Minimal, Tech Developer, Executive Premium, Creative Bold
- **Multi-Format Export** — PDF, DOCX, and JSON with pixel-perfect rendering
- **Real-Time Preview** — See changes instantly as you type
- **Auto-Save** — Never lose your work (saves every 2 seconds)
- **Import from PDF** — Upload any existing resume or LinkedIn PDF export

### 🤖 AI-Powered (Optional)
- **Content Enhancement** — Rewrite bullets to be more impactful and quantified
- **ATS Score Analysis** — Get a compatibility score with actionable improvement tips
- **Summary Generation** — AI-written professional summaries from your experience
- **Cover Letter Generator** — Tailored cover letters for specific job applications
- **Dual AI Support** — Works with Claude (Anthropic) or Gemini (Google)

### 🔒 Privacy & Security
- **100% Local** — Everything runs on your machine, no external servers
- **Zero Data Collection** — No analytics, no tracking, no telemetry
- **Your Keys, Your Control** — AI keys are stored locally in `.env`, never transmitted elsewhere
- **Security Headers** — X-Frame-Options, CSP, HSTS, XSS protection built-in
- **Rate Limiting** — Built-in protection against abuse
- **Input Validation** — File size limits, filename sanitization, Pydantic schema validation

### 🛠️ Developer-Friendly
- **RESTful API** — Full CRUD with Swagger docs at `/api/docs`
- **Hot Reload** — Both frontend and backend auto-reload on changes
- **SQLite** — Zero-config database, single file, no setup
- **Type-Safe** — TypeScript frontend + Pydantic backend schemas

---

## 🎨 Templates

<table>
<tr>
<td align="center" width="33%">
<strong>Professional Clean</strong><br/>
<sub>ATS-optimized • Single column • Clean lines</sub>
</td>
<td align="center" width="33%">
<strong>Cyber Dark</strong><br/>
<sub>Dark theme • Sidebar layout • Skill badges</sub>
</td>
<td align="center" width="33%">
<strong>Modern Minimal</strong><br/>
<sub>Light design • Emerald accents • Underline headers</sub>
</td>
</tr>
<tr>
<td align="center" width="33%">
<strong>Tech Developer</strong><br/>
<sub>Terminal-style headers • Dark header bar • Monospace</sub>
</td>
<td align="center" width="33%">
<strong>Executive Premium</strong><br/>
<sub>Navy header • Gold accents • Elegant typography</sub>
</td>
<td align="center" width="33%">
<strong>Creative Bold</strong><br/>
<sub>Pink accent stripe • Bold badges • High contrast</sub>
</td>
</tr>
</table>

All templates support: full contact info, summary, experience with bullet points, education with GPA, skills, projects with URLs, certifications with issuer/date, and languages with proficiency levels.

---

## 📁 Project Structure

```
resumeforge/
├── backend/                    # FastAPI Python backend
│   ├── app/
│   │   ├── api/endpoints/      # REST API routes
│   │   │   ├── resumes.py      # CRUD operations
│   │   │   ├── exports.py      # PDF/DOCX/JSON export
│   │   │   ├── imports.py      # PDF import & parsing
│   │   │   ├── ai.py           # AI enhancement endpoints
│   │   │   └── cover_letters.py
│   │   ├── core/
│   │   │   ├── config.py       # Settings & environment
│   │   │   └── database.py     # SQLite + async SQLAlchemy
│   │   ├── models/             # Database models
│   │   ├── schemas/            # Pydantic validation schemas
│   │   └── services/
│   │       ├── export_service.py   # 6 PDF templates + DOCX + JSON
│   │       ├── import_service.py   # PDF parsing (AI + regex fallback)
│   │       └── ai_service.py       # Claude & Gemini integration
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Next.js 15 React frontend
│   ├── src/
│   │   ├── app/
│   │   │   ├── resumes/        # Resume list, editor, create new
│   │   │   └── settings/       # API key status & system info
│   │   ├── components/         # Preview, Toasts, ErrorBoundary
│   │   └── lib/                # API client, Zustand store, utils
│   ├── package.json
│   └── Dockerfile
├── deploy.py                   # One-click setup & launch script
├── docker-compose.yml          # Docker deployment option
├── .env.example                # Configuration template
└── .gitignore
```

---

## 🔌 API

When running in debug mode, full interactive API docs are available at `http://localhost:8000/api/docs`.

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/resumes` | List all resumes |
| `POST` | `/api/v1/resumes` | Create resume |
| `GET` | `/api/v1/resumes/:id` | Get resume by ID |
| `PUT` | `/api/v1/resumes/:id` | Update resume |
| `DELETE` | `/api/v1/resumes/:id` | Delete resume |
| `POST` | `/api/v1/resumes/:id/duplicate` | Duplicate resume |
| `POST` | `/api/v1/resumes/:id/export?format=pdf` | Export (pdf/docx/json) |
| `GET` | `/api/v1/templates` | List available templates |
| `POST` | `/api/v1/import/resume-pdf` | Import resume from PDF |
| `POST` | `/api/v1/import/linkedin-pdf` | Import LinkedIn PDF |
| `POST` | `/api/v1/ai/enhance` | AI content enhancement |
| `POST` | `/api/v1/ai/ats-score` | ATS compatibility analysis |
| `POST` | `/api/v1/ai/generate-summary` | AI summary generation |
| `POST` | `/api/v1/cover-letters/generate` | AI cover letter generation |
| `GET` | `/api/health` | System health check |

---

## ⚙️ Configuration

Copy `.env.example` to `.env` and customize:

```env
# Database
DATABASE_URL=sqlite+aiosqlite:///./resumeforge.db

# Debug mode (enables /api/docs, verbose errors)
DEBUG=True

# AI API Keys (optional — at least one for AI features)
CLAUDE_API_KEY=sk-ant-...
GEMINI_API_KEY=AIza...

# Security
MAX_UPLOAD_SIZE_MB=10
RATE_LIMIT_PER_MINUTE=60
```

> **AI keys are optional.** The app works fully without them — you just won't have AI enhancement, ATS scoring, or auto-generated summaries. You can add keys anytime.

---

## 🐳 Docker

```bash
docker-compose up --build
```

This builds and runs both backend and frontend containers. The app will be available at `http://localhost:3000`.

---

## 🏗️ Manual Setup (Development)

<details>
<summary>Click to expand</summary>

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env         # Edit with your keys
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

</details>

---

## 🛡️ Security

ResumeForge is designed with security as a first-class concern:

- **No secrets in code** — All sensitive values loaded from environment variables
- **Error sanitization** — Internal errors are never exposed to clients in production
- **Security headers** — `X-Content-Type-Options`, `X-Frame-Options`, `X-XSS-Protection`, `Referrer-Policy`, `Permissions-Policy`, `HSTS`
- **Rate limiting** — Configurable per-minute request limits per IP
- **Input validation** — Pydantic schemas on all endpoints, file size limits on uploads
- **CORS restrictions** — Explicit origin allowlist, specific HTTP methods
- **Filename sanitization** — Export filenames stripped of path traversal characters
- **No telemetry** — Zero external network calls (except optional AI API when you trigger it)
- **Swagger disabled in production** — API docs only available when `DEBUG=True`

---

## 🤝 Contributing

Contributions are welcome! Here are some ways to help:

- 🐛 **Bug Reports** — Open an issue with steps to reproduce
- 🎨 **New Templates** — Add PDF templates in `export_service.py`
- 🌐 **Translations** — Help make ResumeForge multilingual
- 📝 **Documentation** — Improve guides, add examples
- ⭐ **Star the repo** — Helps others discover it

---

## 📄 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS, Zustand, Framer Motion |
| **Backend** | FastAPI, SQLAlchemy (async), Pydantic, Python 3.10+ |
| **Database** | SQLite (zero-config, single file) |
| **PDF Export** | fpdf2 (pure Python, no system dependencies) |
| **DOCX Export** | python-docx |
| **PDF Import** | pdfplumber |
| **AI** | Anthropic Claude / Google Gemini (optional) |
| **Deploy** | Single Python script / Docker Compose |

---

## 📜 License

MIT License — use it for anything. See [LICENSE](LICENSE) for details.

---

<div align="center">

**Created by [Maor Dayan](https://www.linkedin.com/in/maordayan/) — Built for job seekers, by someone who's been there.**

If this helped you land an interview, consider giving it a ⭐

</div>
