<div align="center">
  <h1>🕊️ Zagel (زاجل)</h1>
  <p><strong>Real-Time Messaging & WebRTC Video Calls</strong></p>

  [![CI](https://github.com/laila2005/messaging-system/actions/workflows/ci.yml/badge.svg)](https://github.com/laila2005/messaging-system/actions/workflows/ci.yml)
  [![Next.js](https://img.shields.io/badge/Next.js-16-black?logo=next.js)](https://nextjs.org/)
  [![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
  [![WebRTC](https://img.shields.io/badge/WebRTC-P2P-333333?logo=webrtc)](https://webrtc.org/)
  [![Capacitor](https://img.shields.io/badge/Capacitor-Android-119EFF?logo=capacitor)](https://capacitorjs.com/)
  [![Electron](https://img.shields.io/badge/Electron-Desktop-47848F?logo=electron)](https://www.electronjs.org/)
</div>

<br />

**[▶ Open the live preview](https://zagel-orpin.vercel.app/)** · backend runs on a Hugging Face Space · [Architecture write-up](https://my-portfolio-mm2c.vercel.app/writing/zagel-websocket-architecture)

## 📖 Overview

A real-time chat and video-calling platform: private 1-on-1 messaging and WebRTC calls across web, desktop and mobile. It uses a **Next.js** frontend wrapped in **Electron** and **Capacitor**, backed by a **FastAPI** WebSocket server.

## ✨ Key Features

- **Real-time messaging over WebSockets:** one account can hold several live sessions; messages are delivered to the recipient's connected sockets, with online presence.
- **WebRTC audio and video calls:** peer-to-peer media, signalled through the backend, so call media does not pass through the server.
- **Accounts and contacts:** registration and login with JWT tokens, avatars, connection requests (send / accept / reject), contact sync, and user blocking.
- **Message tools:** file attachments, voice memos, link previews, and AI smart replies and summaries.
- **Moderation and retention:** a basic keyword filter on message content (four hard-coded words, a placeholder rather than real toxicity detection) and an admin endpoint that deletes old messages.
- **One codebase, three targets:** a Next.js web app, a Windows desktop app via Electron, and an Android app via Capacitor.

## ⚠️ What it cannot do (yet)

- **No end-to-end encryption in this repository.** Transport uses HTTPS/WSS and passwords are hashed, but the server can read message text. I have not measured encryption overhead here.
- **No published latency benchmark.** This repo has no load-test script, so I make no latency claim here.
- **Moderation is a toy keyword list**, not a trained model.
- **Test coverage is small:** five backend tests (register, duplicate register, login, current user, AI summarize) run in CI; the frontend and WebSocket paths are untested.
- The web app is still in development: usable, not feature-complete.

---

## 🏗️ System Architecture

```mermaid
graph TD
    %% Frontend Clients
    subgraph Clients["Client Applications"]
        Web["Web App (Next.js)"]
        Desktop["Desktop (Electron)"]
        Mobile["Mobile (Capacitor)"]
    end

    %% API Gateway & Server
    subgraph Backend["FastAPI Backend Server"]
        REST["REST API (Auth, Uploads, Admin)"]
        WS["WebSocket Manager (Signaling & Chat)"]
    end

    %% Database Layer
    subgraph DataLayer["Persistence Layer"]
        DB[(PostgreSQL / SQLite)]
        Storage[Local / Cloud File Storage]
    end

    %% Connections
    Clients -->|HTTPS| REST
    Clients <-->|WSS| WS
    REST --> DB
    REST --> Storage
    WS --> DB
    
    %% WebRTC Connection
    Web <-->|"WebRTC P2P (video/audio)"| Desktop
    Desktop <-->|"WebRTC P2P (video/audio)"| Mobile
```

---

## 🚀 Quick Start Guide

### 1. Start the Backend
Create `backend/.env` from `.env.example` and set `ENCRYPTION_KEY` to a random string of at least 32 characters (the API refuses to start without it).

The backend runs on Python 3.10+ and uses FastAPI.
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

### 2. Start the Frontend Web App
The frontend is built on Next.js 16, React 19 and TailwindCSS.
```bash
cd frontend
npm install
npm run dev
```
Navigate to `http://localhost:3005` in your browser.

### 3. Run Native Wrappers
- **Windows Desktop:** `npm run electron`
- **Android App:** `npx cap sync android` -> `npx cap open android`

---

## 🗄️ Repository Structure
- `/backend` - FastAPI server, SQLAlchemy models, WebSockets, and AI endpoints.
- `/frontend` - Next.js React application, TailwindCSS styling, and native wrapper configurations.
- `/archive_v1` - Legacy Python TCP socket implementations (V1).
- `/docs` - Extensive project documentation and deployment guides.
