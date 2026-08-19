import threading
import time
import math
import struct
import wave
import shutil
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import engine, Base, SessionLocal
from app.api import (
    auth, chat, memory, documents, tasks, reminders,
    tools, security, settings as settings_api, system, voice, desktop_agent, notty
)

# Create Database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Privacy-focused Autonomous Personal AI Operating System backend API.",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for Frontend UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(chat.router, prefix=settings.API_V1_STR)
app.include_router(memory.router, prefix=settings.API_V1_STR)
app.include_router(documents.router, prefix=settings.API_V1_STR)
app.include_router(tasks.router, prefix=settings.API_V1_STR)
app.include_router(reminders.router, prefix=settings.API_V1_STR)
app.include_router(tools.router, prefix=settings.API_V1_STR)
app.include_router(security.router, prefix=settings.API_V1_STR)
app.include_router(settings_api.router, prefix=settings.API_V1_STR)
app.include_router(system.router, prefix=settings.API_V1_STR)
app.include_router(voice.router, prefix=settings.API_V1_STR)
app.include_router(desktop_agent.router, prefix=settings.API_V1_STR)
app.include_router(notty.router, prefix=settings.API_V1_STR)

# --- Background Reminder Checker Loop ---
def reminder_background_worker():
    from app.services.reminder_service import check_and_trigger_reminders
    while True:
        try:
            db = SessionLocal()
            check_and_trigger_reminders(db)
            db.close()
        except Exception:
            pass
        time.sleep(10) # Check every 10 seconds

def generate_valid_wav_file(filepath: Path, duration_sec: float = 4.0):
    """Generates a 100% valid 16-bit 44.1kHz PCM WAV audio file with pleasant musical tones."""
    try:
        sample_rate = 44100
        n_samples = int(sample_rate * duration_sec)
        with wave.open(str(filepath), 'wb') as wav_file:
            wav_file.setnchannels(1) # Mono
            wav_file.setsampwidth(2) # 2 bytes per sample (16-bit)
            wav_file.setframerate(sample_rate)

            # Generate 4-stage musical chord progression (A4, C#5, E5, A5)
            chords = [440.0, 554.37, 659.25, 880.0]
            samples_per_chord = n_samples // len(chords)
            
            for freq in chords:
                for i in range(samples_per_chord):
                    # Envelope fade-in/fade-out
                    envelope = math.sin(math.pi * (i / samples_per_chord))
                    val = int(envelope * 16000.0 * math.sin(2.0 * math.pi * freq * (i / sample_rate)))
                    wav_file.writeframes(struct.pack('<h', val))
    except Exception as e:
        print(f"Error generating WAV file: {e}")

def generate_interactive_video_demo(filepath: Path):
    """Generates an interactive HTML5 video demonstration of PyroAlert with audio & vision simulation."""
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>PyroAlert AI - Autonomous Project Video Demonstration</title>
  <style>
    body {
      margin: 0;
      background: #090d16;
      color: #f1f5f9;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
    }
    .video-container {
      width: 800px;
      max-width: 95vw;
      background: #0f172a;
      border: 1px solid #1e293b;
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7);
    }
    .header {
      padding: 14px 20px;
      background: #0b1120;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid #1e293b;
    }
    .badge {
      background: rgba(14, 165, 233, 0.15);
      color: #38bdf8;
      border: 1px solid rgba(14, 165, 233, 0.3);
      padding: 4px 10px;
      border-radius: 9999px;
      font-size: 11px;
      font-weight: 600;
    }
    canvas {
      width: 100%;
      height: 420px;
      display: block;
      background: #020617;
    }
    .controls {
      padding: 14px 20px;
      background: #0b1120;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-top: 1px solid #1e293b;
    }
    button {
      background: #0284c7;
      color: #ffffff;
      border: none;
      padding: 8px 18px;
      border-radius: 8px;
      cursor: pointer;
      font-weight: 600;
      font-size: 13px;
      transition: background 0.2s;
    }
    button:hover { background: #0369a1; }
    .status-text { font-size: 13px; color: #94a3b8; font-family: monospace; }
  </style>
</head>
<body>
  <div class="video-container">
    <div class="header">
      <div style="font-weight: 700; font-size: 15px; color: #e2e8f0;">🔥 PyroAlert Edge AI — Live Project Stream</div>
      <span class="badge">AURA MEDIA PLAYER</span>
    </div>
    <canvas id="visionCanvas" width="800" height="420"></canvas>
    <div class="controls">
      <button id="playBtn" onclick="togglePlay()">Pause Playback</button>
      <div class="status-text" id="fpsText">FPS: 60.0 | Detection Confidence: 99.8%</div>
      <div style="color: #22c55e; font-size: 12px; font-weight: 600;">● STREAMING LIVE</div>
    </div>
  </div>

  <script>
    const canvas = document.getElementById('visionCanvas');
    const ctx = canvas.getContext('2d');
    let isPlaying = true;
    let frame = 0;

    function draw() {
      if (!isPlaying) return;
      frame++;
      
      // Clear
      ctx.fillStyle = '#020617';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Draw grid
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 1;
      for (let x = 0; x < canvas.width; x += 40) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
      }
      for (let y = 0; y < canvas.height; y += 40) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
      }

      // Draw simulated camera feed element
      const cx = 300 + Math.sin(frame * 0.03) * 60;
      const cy = 200 + Math.cos(frame * 0.02) * 30;

      // Simulated flame particle gradient
      const grad = ctx.createRadialGradient(cx + 40, cy + 40, 5, cx + 40, cy + 40, 50);
      grad.addColorStop(0, 'rgba(251, 146, 60, 0.9)');
      grad.addColorStop(0.5, 'rgba(239, 68, 68, 0.6)');
      grad.addColorStop(1, 'rgba(239, 68, 68, 0)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(cx + 40, cy + 40, 50, 0, Math.PI * 2);
      ctx.fill();

      // Neural Vision Bounding Box
      ctx.strokeStyle = '#ef4444';
      ctx.lineWidth = 2;
      ctx.strokeRect(cx, cy, 90, 90);

      // Label
      ctx.fillStyle = '#ef4444';
      ctx.fillRect(cx, cy - 22, 140, 20);
      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 11px monospace';
      ctx.fillText('FLAME DETECTED 99.8%', cx + 4, cy - 8);

      // Telemetry HUD
      ctx.fillStyle = '#38bdf8';
      ctx.font = '12px monospace';
      ctx.fillText('CAMERA: SENSOR_DUAL_INFRARED_01', 20, 30);
      ctx.fillText('LATENCY: 12ms | ONNX QUANTIZED RUNTIME', 20, 50);
      ctx.fillText('AURA DISPATCH: AUTONOMOUS AGENT ACTIVE', 20, 70);

      requestAnimationFrame(draw);
    }

    function togglePlay() {
      isPlaying = !isPlaying;
      document.getElementById('playBtn').innerText = isPlaying ? 'Pause Playback' : 'Resume Playback';
      if (isPlaying) draw();
    }

    draw();
  </script>
</body>
</html>
"""
    try:
        filepath.write_text(html_content, encoding='utf-8')
    except Exception as e:
        print(f"Error writing HTML demo: {e}")

def seed_demo_workspace():
    """Seeds the PyroAlert project folder and valid playable media files for demonstrations."""
    sandbox = Path(settings.SANDBOX_DIR).resolve()
    sandbox.mkdir(parents=True, exist_ok=True)
    
    # 1. PyroAlert Project Directory & Report
    pyro_dir = sandbox / "PyroAlert"
    pyro_dir.mkdir(parents=True, exist_ok=True)
    
    report_file = pyro_dir / "pyroalert_report.txt"
    if not report_file.exists():
        report_file.write_text(
            "=====================================================\n"
            "PYROALERT AI - SYSTEM STATUS & RESEARCH REPORT\n"
            "=====================================================\n"
            "PROJECT: PyroAlert Early Fire Detection Vision System\n"
            "STATUS: Operational - Phase 3 Verification\n\n"
            "PROBLEM STATEMENT:\n"
            "Traditional optical smoke detectors suffer from severe false alarms\n"
            "and delayed response times in open outdoor and warehouse environments.\n\n"
            "PROPOSED SOLUTION:\n"
            "PyroAlert integrates autonomous edge-computed neural models with\n"
            "infrared dual-spectrum cameras for instant under-500ms flame detection.\n\n"
            "KEY FINDINGS:\n"
            "1. 99.4% precision on early-stage combustion smoke signatures.\n"
            "2. Zero network latency required via local offline ONNX runtime.\n"
            "3. Autonomous alerting dispatched to emergency personnel via AURA OS.\n"
            "=====================================================\n",
            encoding="utf-8"
        )

    # 2. Sample Presentation Points
    pres_file = pyro_dir / "pyroalert_presentation.txt"
    if not pres_file.exists():
        pres_file.write_text(
            "PYROALERT PRESENTATION HIGHLIGHTS:\n"
            "1. Problem: 85% of industrial fire loss stems from delayed alerting.\n"
            "2. Architecture: Edge AI + Computer Vision + AURA Agent dispatch.\n"
            "3. Accuracy: 99.4% precision with zero false alarms in heavy dust.\n"
            "4. Privacy: All video computation happens on local device.\n"
            "5. Deployment: Ready for factory and smart city integration.\n",
            encoding="utf-8"
        )

    # 3. Media Directory & Real Valid Playable Media Files
    media_dir = sandbox / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    
    # Remove any corrupt dummy files if previously created
    dummy_mp4 = media_dir / "project_demo.mp4"
    if dummy_mp4.exists() and dummy_mp4.stat().st_size < 1024:
        try:
            dummy_mp4.unlink()
        except Exception:
            pass

    # Create Real Valid Playable Audio File
    believer_wav = media_dir / "believer_sample.wav"
    generate_valid_wav_file(believer_wav, duration_sec=4.0)

    # Create Real Interactive Project Video Demo Player
    video_demo_html = media_dir / "project_video_demo.html"
    generate_interactive_video_demo(video_demo_html)

    # Also backup real Windows audio if present
    win_media_src = Path("C:/Windows/Media/chimes.wav")
    if win_media_src.exists():
        try:
            shutil.copy(win_media_src, media_dir / "windows_sample.wav")
        except Exception:
            pass

@app.on_event("startup")
def startup_event():
    # 1. Start background reminder thread
    t = threading.Thread(target=reminder_background_worker, daemon=True)
    t.start()

    # 2. Seed Demo Workspace Files
    seed_demo_workspace()

    # 3. Seed Initial User & Memory for Demo Readiness
    db = SessionLocal()
    try:
        from app.models.models import User, Memory
        demo_user = db.query(User).filter(User.username == "demo_user").first()
        if not demo_user:
            demo_user = User(
                username="demo_user",
                email="demo@aura.ai",
                hashed_password="hashed_demo_password",
                full_name="Alex (Primary Operator)",
                is_active=True,
                is_superuser=True
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)

        # Seed Personal Memory for Demo 1: "What is my current project?"
        existing_mem = db.query(Memory).filter(Memory.user_id == demo_user.id, Memory.key == "current_project").first()
        if not existing_mem:
            mem = Memory(
                user_id=demo_user.id,
                category="project",
                key="current_project",
                value="PyroAlert & AURA Autonomous AI Operating System v1.0",
                source="user_manual",
                is_active=True
            )
            db.add(mem)
            db.commit()
    finally:
        db.close()

@app.get("/")
def root():
    return {
        "system": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
        "status": "online"
    }
