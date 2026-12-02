import uvicorn
from backend.config import settings

if __name__ == "__main__":
    print("=" * 60)
    print("🧠 CEREBRO MED UMARBEK — Tibbiyot Markazi Tizimi Ishga Tushmoqda")
    print(f"🌐 Asosiy Sayt:         http://localhost:{settings.PORT}/")
    print(f"📺 Smart TV Tablo:      http://localhost:{settings.PORT}/tv")
    print(f"👨‍⚕️ Shifokor Paneli:     http://localhost:{settings.PORT}/doctor")
    print(f"📖 API Hujjatlari:      http://localhost:{settings.PORT}/docs")
    print("=" * 60)
    uvicorn.run("backend.main:app", host=settings.HOST, port=settings.PORT, reload=True)

