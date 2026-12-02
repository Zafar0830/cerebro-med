import asyncio
import logging
from typing import Dict, Any, Optional
import httpx
from datetime import datetime
from sqlalchemy import select
from backend.config import settings
from backend.database import AsyncSessionLocal
from backend.models import QueueItem, Doctor, ClinicInfo
from backend.queue_engine import QueueEngine

logger = logging.getLogger("telegram_bot")

user_fsm_state: Dict[int, Dict[str, Any]] = {}

class TelegramBotService:
    def __init__(self, token: Optional[str] = None):
        self.token = token or settings.TELEGRAM_BOT_TOKEN
        self.base_url = f"https://api.telegram.org/bot{self.token}" if self.token else None
        self.is_running = False
        self._polling_task: Optional[asyncio.Task] = None

    async def api_request(self, method: str, payload: dict) -> Optional[dict]:
        if not self.token or not self.base_url:
            return None
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                res = await client.post(f"{self.base_url}/{method}", json=payload)
                if res.status_code == 200:
                    return res.json().get("result")
                else:
                    logger.warning(f"Telegram API {method} error: {res.text}")
                    return None
        except Exception as e:
            logger.error(f"Telegram API exception on {method}: {e}")
            return None

    async def send_message(self, chat_id: int, text: str, reply_markup: Optional[dict] = None) -> Optional[dict]:
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        if reply_markup:
            payload["reply_markup"] = reply_markup
        return await self.api_request("sendMessage", payload)

    async def notify_patient_called(self, chat_id: int, queue_number: int, room: str, doctor_name: str):
        text = (
            f"🚨 <b>DIQQAT! SIZNING NAVBATINGIZ KELDI!</b>\n\n"
            f"🎫 Talon raqami: <b>№ {queue_number}</b>\n"
            f"🚪 Qabul xonasi: <b>{room}</b>\n"
            f"👨‍⚕️ Shifokor: <b>{doctor_name}</b>\n\n"
            f"<i>Iltimos, kechikmasdan shifokor xonasiga kiring!</i>"
        )
        await self.send_message(chat_id, text)

    async def notify_queue_updated(self, chat_id: int, queue_number: int, new_eta: str, people_ahead: int):
        text = (
            f"⏳ <b>Navbat vaqti yangilandi</b>\n\n"
            f"🎫 Sizning raqamingiz: <b>№ {queue_number}</b>\n"
            f"⏰ Yangi taxminiy kirish vaqti: <b>{new_eta}</b>\n"
            f"👥 Oldingizda: <b>{people_ahead} nafar bemor</b>\n\n"
            f"<i>Iltimos, klinika kutish zaliga yaqinroq bo'ling!</i>"
        )
        await self.send_message(chat_id, text)

    async def handle_update(self, update: dict):
        if "message" in update:
            msg = update["message"]
            chat_id = msg.get("chat", {}).get("id")
            text = msg.get("text", "")
            contact = msg.get("contact")

            if not chat_id:
                return

            state_info = user_fsm_state.get(chat_id, {})
            current_step = state_info.get("step")

            if text == "/start":
                user_fsm_state[chat_id] = {"step": "START"}
                welcome_text = (
                    f"🧠 <b>\"CEREBRO MED UMARBEK\" XK</b>\n"
                    f"<i>Bosh miya va asab tizimi klinikasiga xush kelibsiz!</i>\n\n"
                    f"📜 <b>Davlat litsenziyasi:</b> № 152480\n"
                    f"📍 <b>Manzil:</b> Qashqadaryo viloyati, Yakkabog‘ t., Amir Temur ko'chasi 15-uy\n"
                    f"📞 <b>Aloqa:</b> +998 75 560 03 03\n\n"
                    f"Quyidagi tugmalar orqali navbat olishingiz yoki holatini tekshirishingiz mumkin:"
                )
                keyboard = {
                    "keyboard": [
                        [{"text": "📝 Navbat olish"}],
                        [{"text": "🎫 Mening talonim"}, {"text": "🏥 Klinika haqida"}]
                    ],
                    "resize_keyboard": True
                }
                await self.send_message(chat_id, welcome_text, keyboard)
                return

            if text == "🏥 Klinika haqida":
                info_text = (
                    f"🏥 <b>\"CEREBRO MED UMARBEK\" XUSUSIY KORXONASI</b>\n\n"
                    f"• STIR: 310833334\n"
                    f"• Litsenziya: № 152480 (Reestr: L-29082043)\n"
                    f"• Amal qilish muddati: 30.10.2023 — 30.10.2028\n"
                    f"• Yo'nalishlar: Nevrologiya, Bosh miya qon aylanishi, EEG, MRT, UZI, Fizioterapiya\n"
                    f"• Ish tartibi: 08:00 - 18:00 (Dush - Shanba)"
                )
                await self.send_message(chat_id, info_text)
                return

            if text == "🎫 Mening talonim":
                await self.show_user_active_ticket(chat_id)
                return

            if text == "📝 Navbat olish":
                user_fsm_state[chat_id] = {"step": "WAITING_CONTACT"}
                ask_contact = (
                    "Iltimos, shaxsiy telefon raqamingizni tasdiqlash uchun "
                    "pastdagi <b>«📱 Telefon raqamni yuborish»</b> tugmasini bosing yoki raqamingizni yozib yuboring (+998901234567):"
                )
                contact_kb = {
                    "keyboard": [
                        [{"text": "📱 Telefon raqamni yuborish", "request_contact": True}],
                        [{"text": "❌ Bekor qilish"}]
                    ],
                    "resize_keyboard": True,
                    "one_time_keyboard": True
                }
                await self.send_message(chat_id, ask_contact, contact_kb)
                return

            if text == "❌ Bekor qilish":
                user_fsm_state[chat_id] = {"step": "START"}
                await self.send_message(chat_id, "Amal bekor qilindi. Bosh sahifa.", {
                    "keyboard": [[{"text": "📝 Navbat olish"}], [{"text": "🎫 Mening talonim"}]],
                    "resize_keyboard": True
                })
                return

            # FSM: WAITING_CONTACT
            if current_step == "WAITING_CONTACT":
                phone = None
                if contact:
                    phone = contact.get("phone_number")
                elif text and len(text) >= 7:
                    phone = text.strip()

                if not phone:
                    await self.send_message(chat_id, "Iltimos, to'g'ri telefon raqam kiriting!")
                    return

                user_fsm_state[chat_id] = {
                    "step": "WAITING_NAME",
                    "phone": phone
                }
                await self.send_message(chat_id, "Bemorning <b>Ism va Familiyasini</b> kiriting:\n(Masalan: <i>Zafar G'ulomov</i>)")
                return

            # FSM: WAITING_NAME
            if current_step == "WAITING_NAME":
                if len(text.strip()) < 3:
                    await self.send_message(chat_id, "Iltimos, to'liq ism-familiyangizni kiriting:")
                    return

                user_fsm_state[chat_id]["patient_name"] = text.strip()
                user_fsm_state[chat_id]["step"] = "WAITING_DOCTOR"

                # Fetch doctors from database
                async with AsyncSessionLocal() as db:
                    res = await db.execute(select(Doctor))
                    doctors = res.scalars().all()

                inline_kb = {
                    "inline_keyboard": [
                        [{"text": f"👨‍⚕️ {d.full_name} ({d.room_number})", "callback_data": f"doc_{d.id}"}]
                        for d in doctors
                    ]
                }
                await self.send_message(chat_id, "Qaysi shifokor qabuliga navbat olmoqchisiz?", inline_kb)
                return

        elif "callback_query" in update:
            cb = update["callback_query"]
            chat_id = cb.get("message", {}).get("chat", {}).get("id")
            data = cb.get("data", "")
            cb_id = cb.get("id")

            # Acknowledge callback query
            await self.api_request("answerCallbackQuery", {"callback_query_id": cb_id})

            if data.startswith("doc_"):
                doctor_id = int(data.split("_")[1])
                user_fsm_state[chat_id]["doctor_id"] = doctor_id
                async with AsyncSessionLocal() as db:
                    doc = await db.get(Doctor, doctor_id)
                    doc_name = doc.full_name if doc else "Shifokor"
                    room_num = doc.room_number if doc else "1-xona"

                mode_kb = {
                    "inline_keyboard": [
                        [{"text": "⚡ Tezkor navbat (Hozir borish)", "callback_data": f"mode_instant_{doctor_id}"}],
                        [{"text": "🕒 Ma'qul vaqtni tanlash", "callback_data": f"mode_pref_{doctor_id}"}]
                    ]
                }
                await self.send_message(
                    chat_id,
                    f"👨‍⚕️ Shifokor: <b>{doc_name}</b> ({room_num})\n\n"
                    f"Iltimos, o'zingizga qulay navbat turini tanlang:",
                    mode_kb
                )

            elif data.startswith("mode_instant_"):
                doctor_id = int(data.split("_")[2])
                st = user_fsm_state.get(chat_id, {})
                patient_name = st.get("patient_name", "Bemor")
                patient_phone = st.get("phone", "+998")

                async with AsyncSessionLocal() as db:
                    doc = await db.get(Doctor, doctor_id)
                    if not doc:
                        await self.send_message(chat_id, "Kechirasiz, tanlangan shifokor topilmadi.")
                        return

                    today = datetime.now().date()
                    next_num, ticket_code = await QueueEngine.get_next_daily_number(db, source="telegram")
                    new_item = QueueItem(
                        daily_number=next_num,
                        ticket_code=ticket_code,
                        patient_name=patient_name,
                        patient_phone=patient_phone,
                        doctor_id=doctor_id,
                        source="telegram",
                        status="waiting",
                        booking_date=today,
                        is_scheduled=False,
                        telegram_chat_id=chat_id,
                        created_at=datetime.now()
                    )
                    db.add(new_item)
                    await db.commit()
                    await db.refresh(new_item)

                    state = await QueueEngine.broadcast_queue_sync(doctor_id, db)
                    p_info = next((u for u in state["upcoming"] if u["id"] == new_item.id), None)

                    eta_time = p_info["estimated_time"] if p_info else "--:--"
                    people_ahead = (p_info["position"] - 1) if p_info else 0

                user_fsm_state[chat_id] = {"step": "START", "active_queue_id": new_item.id}

                ticket_text = (
                    f"🏥 <b>\"Cerebro Med Umarbek\" XK</b>\n"
                    f"═══════════════════════\n"
                    f"🎫 <b>Sizning navbatingiz: № {new_item.daily_number}</b>\n"
                    f"👨‍⚕️ Shifokor: <b>{doc.full_name}</b>\n"
                    f"🚪 Qabul: <b>{doc.room_number}</b> ({doc.specialty})\n"
                    f"⚡ Turi: <b>Tezkor navbat</b>\n"
                    f"⏳ Taxminiy kirish vaqti: <b>{eta_time}</b>\n"
                    f"👥 Oldingizda: <b>{people_ahead} nafar bemor bor</b>\n"
                    f"═══════════════════════\n"
                    f"⚠️ <i>Ushbu vaqt shifokor qabuli xronometrajiga asosan taxminiy hisoblangan. Navbatingiz bu vaqtdan sal oldin yoki sal keyinroq kelishi mumkin. Iltimos, 10–15 daqiqa oldin zalda hozir bo‘ling!</i>"
                )
                cancel_kb = {
                    "inline_keyboard": [
                        [{"text": "❌ Navbatimni bekor qilish", "callback_data": f"cancel_{new_item.id}"}]
                    ]
                }
                await self.send_message(chat_id, ticket_text, cancel_kb)

            elif data.startswith("mode_pref_"):
                doctor_id = int(data.split("_")[2])
                async with AsyncSessionLocal() as db:
                    slots_info = await QueueEngine.get_doctor_available_slots(doctor_id, db)
                    available_slots = slots_info.get("available_slots", [])

                if not available_slots:
                    await self.send_message(
                        chat_id,
                        "Kechirasiz, bugun uchun barcha qabul vaqtlari band. Siz tezkor navbat olishingiz mumkin."
                    )
                    return

                # Build 3-column inline button grid
                grid = []
                row = []
                for s in available_slots[:18]:
                    row.append({"text": f"🕒 {s}", "callback_data": f"slot_{doctor_id}_{s}"})
                    if len(row) == 3:
                        grid.append(row)
                        row = []
                if row:
                    grid.append(row)

                pref_msg = (
                    f"🕒 <b>Sizga ma'qul vaqtda navbat olish rejimidasiz.</b>\n\n"
                    f"O‘zingizga qulay borish vaqtini tanlang. Sizga ma'qul vaqt bo‘lishi bilan avtomatik tarzda o‘zim navbat olib beraman!\n\n"
                    f"<i>Bugungi bo'sh vaqtlardan birini bosing:</i>"
                )
                await self.send_message(chat_id, pref_msg, {"inline_keyboard": grid})

            elif data.startswith("slot_"):
                parts = data.split("_")
                doctor_id = int(parts[1])
                chosen_slot = parts[2]

                st = user_fsm_state.get(chat_id, {})
                patient_name = st.get("patient_name", "Bemor")
                patient_phone = st.get("phone", "+998")

                today = datetime.now().date()
                today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

                async with AsyncSessionLocal() as db:
                    # Check conflict
                    stmt_check = select(QueueItem).where(
                        QueueItem.doctor_id == doctor_id,
                        QueueItem.created_at >= today_start,
                        QueueItem.preferred_time == chosen_slot,
                        QueueItem.status.in_(["waiting", "called", "in_progress"])
                    )
                    res_c = await db.execute(stmt_check)
                    conflict = res_c.scalars().first()

                    if conflict:
                        # Conflict detected: recommend available slots
                        slots_info = await QueueEngine.get_doctor_available_slots(doctor_id, db)
                        available = slots_info.get("available_slots", [])
                        grid = []
                        row = []
                        for s in available[:12]:
                            row.append({"text": f"🕒 {s}", "callback_data": f"slot_{doctor_id}_{s}"})
                            if len(row) == 3:
                                grid.append(row)
                                row = []
                        if row:
                            grid.append(row)

                        warn_text = (
                            f"⚠️ <b>Siz belgilagan vaqtingizda ({chosen_slot}) boshqa mijoz yozilgan.</b>\n\n"
                            f"Iltimos, quyidagi bo'sh vaqtlardan birini tanlang:"
                        )
                        await self.send_message(chat_id, warn_text, {"inline_keyboard": grid})
                        return

                    doc = await db.get(Doctor, doctor_id)
                    next_num, ticket_code = await QueueEngine.get_next_daily_number(db, source="telegram")
                    new_item = QueueItem(
                        daily_number=next_num,
                        ticket_code=ticket_code,
                        patient_name=patient_name,
                        patient_phone=patient_phone,
                        doctor_id=doctor_id,
                        source="telegram",
                        status="waiting",
                        booking_date=today,
                        preferred_time=chosen_slot,
                        is_scheduled=True,
                        telegram_chat_id=chat_id,
                        created_at=datetime.now()
                    )
                    db.add(new_item)
                    await db.commit()
                    await db.refresh(new_item)

                    state = await QueueEngine.broadcast_queue_sync(doctor_id, db)
                    p_info = next((u for u in state["upcoming"] if u["id"] == new_item.id), None)
                    people_ahead = (p_info["position"] - 1) if p_info else 0

                user_fsm_state[chat_id] = {"step": "START", "active_queue_id": new_item.id}

                ticket_text = (
                    f"🏥 <b>\"Cerebro Med Umarbek\" XK</b>\n"
                    f"═══════════════════════\n"
                    f"🎫 <b>Sizning navbatingiz: № {new_item.daily_number}</b>\n"
                    f"👨‍⚕️ Shifokor: <b>{doc.full_name}</b>\n"
                    f"🚪 Qabul: <b>{doc.room_number}</b> ({doc.specialty})\n"
                    f"🕒 Belgilangan vaqtingiz: <b>{chosen_slot}</b>\n"
                    f"👥 Oldingizda: <b>{people_ahead} nafar bemor</b>\n"
                    f"═══════════════════════\n"
                    f"⚠️ <i>Ushbu vaqt shifokor qabuli xronometrajiga asosan taxminiy hisoblangan. Navbatingiz bu vaqtdan sal oldin yoki sal keyinroq kelishi mumkin. Iltimos, 10–15 daqiqa oldin zalda hozir bo‘ling!</i>"
                )
                cancel_kb = {
                    "inline_keyboard": [
                        [{"text": "❌ Navbatimni bekor qilish", "callback_data": f"cancel_{new_item.id}"}]
                    ]
                }
                await self.send_message(chat_id, ticket_text, cancel_kb)

            elif data.startswith("cancel_"):
                queue_id = int(data.split("_")[1])
                async with AsyncSessionLocal() as db:
                    item = await db.get(QueueItem, queue_id)
                    if item and item.status in ["waiting", "called"]:
                        await QueueEngine.cancel_patient(queue_id, db)
                        cancel_msg = (
                            f"❌ <b>№ {item.daily_number}</b> raqamli navbatingiz bekor qilindi.\n\n"
                            f"<i>Eslatma: Agar qaytadan navbat olsangiz, qoidalarga muvofiq navbat oxiridan yangi raqam beriladi.</i>"
                        )
                        await self.send_message(chat_id, cancel_msg)
                    else:
                        await self.send_message(chat_id, "Navbat allaqachon bekor qilingan yoki yakunlangan.")

    async def show_user_active_ticket(self, chat_id: int):
        async with AsyncSessionLocal() as db:
            stmt = (
                select(QueueItem)
                .where(
                    QueueItem.telegram_chat_id == chat_id,
                    QueueItem.status.in_(["waiting", "called"])
                )
                .order_by(QueueItem.created_at.desc())
                .limit(1)
            )
            res = await db.execute(stmt)
            item = res.scalars().first()

            if not item:
                await self.send_message(
                    chat_id, 
                    "Sizda hozirda faol navbat mavjud emas. Navbat olish uchun «📝 Navbat olish» tugmasini bosing."
                )
                return

            doc = await db.get(Doctor, item.doctor_id)
            state = await QueueEngine.calculate_queue_state(item.doctor_id, db)
            p_info = next((u for u in state["upcoming"] if u["id"] == item.id), None)
            eta_time = p_info["estimated_time"] if p_info else "--:--"
            people_ahead = (p_info["position"] - 1) if p_info else 0

            eta_disp = f"🕒 {item.preferred_time}" if (item.preferred_time and item.is_scheduled) else (p_info["estimated_time"] if p_info else "--:--")

            ticket_text = (
                f"🎫 <b>Sizning faol taloningiz: № {item.daily_number}</b>\n"
                f"👨‍⚕️ Shifokor: <b>{doc.full_name if doc else 'Shifokor'}</b>\n"
                f"🚪 Xona: <b>{doc.room_number if doc else '1-xona'}</b>\n"
                f"📊 Holati: <b>{'Ko‘rikka chaqirildi!' if item.status == 'called' else 'Kutmoqda'}</b>\n"
                f"⏰ Belgilangan/Taxminiy vaqt: <b>{eta_disp}</b>\n"
                f"👥 Oldingizda: <b>{people_ahead} nafar bemor</b>\n\n"
                f"⚠️ <i>Ushbu vaqt shifokor qabuli xronometrajiga asosan taxminiy hisoblangan. Navbatingiz bu vaqtdan sal oldin yoki sal keyinroq kelishi mumkin. Iltimos, 10–15 daqiqa oldin zalda hozir bo‘ling!</i>"
            )
            cancel_kb = {
                "inline_keyboard": [
                    [{"text": "❌ Navbatimni bekor qilish", "callback_data": f"cancel_{item.id}"}]
                ]
            }
            await self.send_message(chat_id, ticket_text, cancel_kb)

    async def start_polling(self):
        if not self.token:
            logger.info("Telegram Bot token not provided, polling skipped. Add TELEGRAM_BOT_TOKEN to enable.")
            return

        self.is_running = True
        offset = 0
        logger.info("Telegram Bot polling started...")
        while self.is_running:
            try:
                updates = await self.api_request("getUpdates", {"offset": offset, "timeout": 25})
                if updates and isinstance(updates, list):
                    for update in updates:
                        offset = max(offset, update.get("update_id", 0) + 1)
                        asyncio.create_task(self.handle_update(update))
            except Exception as e:
                logger.error(f"Polling loop exception: {e}")
                await asyncio.sleep(5)
            await asyncio.sleep(0.5)

    def run_in_background(self):
        if self.token and not self._polling_task:
            self._polling_task = asyncio.create_task(self.start_polling())

telegram_bot = TelegramBotService()

