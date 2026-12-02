# 🧠 CEREBRO MED UMARBEK — Tibbiyot Markazi & Jonli Navbat Ekotizimi

"CEREBRO MED UMARBEK" XUSUSIY KORXONASI uchun ishlab chiqilgan zamonaviy, uch qatlamli tibbiy axborot va real vaqtli navbat boshqaruv tizimi.

---

## 🏛️ Rasmiy Yuridik Ma'lumotlar
- **Yuridik nomi**: "CEREBRO MED UMARBEK" XUSUSIY KORXONASI
- **Davlat litsenziyasi**: № 152480 (Reestr tartib raqami: `L-29082043`)
- **STIR (INN)**: `310833334`
- **Amal qilish muddati**: `30.10.2023` dan `30.10.2028` gacha (5 yil)
- **Vakolatli organ**: O‘zbekiston Respublikasi Sog‘liqni saqlash vazirligi
- **Manzil**: Qashqadaryo viloyati, Yakkabog‘ tumani, Jaychi MFY, Amir Temur ko‘chasi, 15-uy
- **Aloqa**: `+998 75 560 03 03`

---

## 🏗️ Tizim Ekologiyasi va Arxitekturasi

Tizim uchta mustaqil qatlamdan tashkil topgan:
```
[Sayt (Mijoz 3D UI)]      [Smart TV Ekrani (Web Audio)]      [Telegram Bot (Async FSM)]
         │                               │                               │
         └───────────────────────┬───────┴───────────────────────────────┘
                                 │ HTTP REST / WebSocket
                                 ▼
                     ┌───────────────────────┐
                     │   FastAPI Gateway     │
                     └───────────┬───────────┘
                                 │
                   ┌─────────────┴─────────────┐
                   ▼                           ▼
        ┌─────────────────────┐     ┌─────────────────────┐
        │  SQLite / Async ORM │     │  QueueEngine        │
        │ (Doimiy ma'lumotlar)│     │ (Vaqt kalkulyatori) │
        └─────────────────────┘     └─────────────────────┘
```

1. **Taqdimot qatlami (Frontend)**:
   - **Asosiy sayt (`/`)**: TailwindCSS (v3.4), Three.js (WebGL 3D interaktiv bosh miya va neyron tolalari particle system), 3D Tilt Card (Litsenziya bloki), Jonli onlayn 3D talon moduli.
   - **Smart TV Tablosi (`/tv`)**: 1080p/4K to‘liq ekran formati, Web Audio API orqali dual-tone chime (587.33Hz -> 880Hz), brauzer `window.speechSynthesis` moduli (Uzbekcha ovozli e'lon, 0.88 tezlikda), 3 marta neon pulsatsiya animatsiyasi.
   - **Shifokor Ish Stoli (`/doctor`)**: Qabuldagi bemor xronometraji (sekundomer: `04:22 / 10:00`), `[ 📢 Chaqirish ]`, `[ 🔁 Qayta chaqirish ]`, `[ ✅ Qabul tugadi ]`, `[ ❌ Kelmadi / Bekor qilish ]` tugmalari.

2. **Ilova qatlami (Backend)**:
   - Python 3.11+, **FastAPI**, **Uvicorn ASGI**, **SQLAlchemy 2.0 (Async ORM)**, **WebSocket Manager**.
   - Asinxron Telegram Bot xizmati (kontakt yuborish, talon yaratish, chaqiruvda tebranishli push-xabarnoma).

3. **Dinamik Vaqt Hisoblash Algoritmi (Matematik Model)**:
   - $T_{current} = \max(0, T_{avg} - t_{elapsed})$ ($t_{elapsed} \ge T_{avg}$ bo'lsa 1 daqiqa kechikish buferi).
   - $ETA_i = T_{hozir} + T_{current} + ((i - 1) \times T_{avg})$
   - Navbat bekor qilinganda (`cancelled`) yoki yangi bemor qo'shilganda butun navbat avtomatik siljiydi va WebSocket orqali barcha ekranlarga darhol `QUEUE_SYNC` broadcast qilinadi.

---

## 🚀 O'rnatish va Ishga Tushirish

### 1. Bog'liqliklarni o'rnatish:
```bash
pip install -r requirements.txt
```

### 2. Loyihani ishga tushirish:
```bash
python run.py
```

### 3. Brauzerda ochish:
- 🌐 **Asosiy Sayt**: [http://localhost:8000/](http://localhost:8000/)
- 📺 **Smart TV Tablo**: [http://localhost:8000/tv](http://localhost:8000/tv)
- 👨‍⚕️ **Shifokor Ish Stoli**: [http://localhost:8000/doctor](http://localhost:8000/doctor)
- 📖 **Swagger API Hujjatlari**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🤖 Telegram Bot Sozlamasi (Ixtiyoriy)
Agar Telegram bot orqali navbat olishni faollashtirmoqchi bo'lsangiz:
1. `@BotFather` dan olingan bot tokeningizni o'rnating:
   ```bash
   $env:TELEGRAM_BOT_TOKEN="BOT_TOKENINGIZNI_YOZING"
   ```
2. Loyihani qayta ishga tushiring: `python run.py`.

