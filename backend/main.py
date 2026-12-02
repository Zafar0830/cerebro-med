from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import os
import asyncio
from datetime import datetime, timedelta
from typing import Optional

from backend.config import settings
from backend.database import init_db, AsyncSessionLocal
from backend.queue_engine import QueueEngine
from backend.routes.queue import router as queue_router
from backend.routes.doctors import router as doctors_router
from backend.routes.services import router as services_router
from backend.routes.ws import router as ws_router
from backend.routes.admin import router as admin_router
from backend.bot.bot import telegram_bot
from backend.tts import generate_speech_file
from fastapi.responses import FileResponse, Response

async def midnight_daily_reset_scheduler():
    """
    00:00 da o'tgan kungi ochratlarni tozalab, yangi kunda 1 dan hisoblashni
    ta'minlaydigan avtomatik fon vazifasi (Daemon).
    """
    # 1. Server ishga tushganda eski unserved navbatlarni tozalab olish
    try:
        async with AsyncSessionLocal() as session:
            res = await QueueEngine.clean_expired_daily_queues(session)
            if res.get("cleaned_count", 0) > 0:
                print(f"[STARTUP] O'tgan kungi {res['cleaned_count']} ta eskirgan navbat tozalandi.")
    except Exception as e:
        print(f"[STARTUP_CLEANUP_ERR] {e}")

    # 2. Har kecha 00:00:01 da tozalash sikli
    while True:
        try:
            now = datetime.now()
            tomorrow = now.date() + timedelta(days=1)
            next_midnight = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 0, 1)
            sleep_sec = (next_midnight - now).total_seconds()
            if sleep_sec < 1:
                sleep_sec = 1
            await asyncio.sleep(sleep_sec)

            # 00:00:01 bo'lganda tozalash
            async with AsyncSessionLocal() as session:
                res = await QueueEngine.clean_expired_daily_queues(session)
                print(f"[00:00_RESET] Yangi kun boshlandi. O'chirilgan navbatlar soni: {res.get('cleaned_count', 0)}")
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"[MIDNIGHT_SCHEDULER_ERR] {e}")
            await asyncio.sleep(60)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB & seed data
    await init_db()
    # Start Telegram Bot if token exists
    telegram_bot.run_in_background()
    # Start Midnight 00:00 Daily Reset Daemon
    reset_task = asyncio.create_task(midnight_daily_reset_scheduler())
    yield
    reset_task.cancel()
    try:
        await reset_task
    except asyncio.CancelledError:
        pass

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="CEREBRO MED UMARBEK XK - Bosh miya va asab tizimi klinikasi boshqaruv va navbat ekotizimi",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_no_cache_headers(request: Request, call_next):
    response = await call_next(request)
    # Always prevent caching for real-time APIs, pages, and dynamic widgets
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# Static and Templates
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
static_dir = os.path.join(base_dir, "static")
templates_dir = os.path.join(base_dir, "templates")

os.makedirs(static_dir, exist_ok=True)
os.makedirs(templates_dir, exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)

# Routers
app.include_router(queue_router)
app.include_router(doctors_router)
app.include_router(services_router)
app.include_router(ws_router)
app.include_router(admin_router)

# Neural Studio-Quality TTS Endpoint
@app.get("/api/tts")
async def get_tts_audio(text: str, lang: str = "uz", voice: Optional[str] = None):
    file_path = await generate_speech_file(text, lang=lang, voice=voice)
    if not file_path or not file_path.exists():
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="Audio generation failed")
    return FileResponse(file_path, media_type="audio/mpeg")

# Page Routes
@app.get("/")
async def home_page(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "CEREBRO MED UMARBEK"})

@app.get("/tv")
async def tv_page(request: Request):
    return templates.TemplateResponse(request=request, name="tv.html", context={"title": "CEREBRO MED - Jonli Tablo"})

@app.get("/doctor")
async def doctor_page(request: Request):
    return templates.TemplateResponse(request=request, name="doctor.html", context={"title": "CEREBRO MED - Shifokor Paneli"})

@app.get("/admin")
async def admin_page(request: Request):
    return templates.TemplateResponse(request=request, name="admin.html", context={"title": "CEREBRO MED - Bosh Shifokor & Admin Paneli"})

@app.get("/qabul")
async def qabul_page(request: Request):
    return templates.TemplateResponse(request=request, name="admin.html", context={"title": "CEREBRO MED - Qabul Bo'limi"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host=settings.HOST, port=settings.PORT, reload=True)
