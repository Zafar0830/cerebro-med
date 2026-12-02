import asyncio
import urllib.parse
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from backend.models import QueueItem, Doctor, ClinicInfo

def number_to_uzbek_ordinal(n: int) -> str:
    """Converts a number to an Uzbek ordinal word string (e.g. 12 -> O'n ikkinchi)"""
    units = ["", "birinchi", "ikkinchi", "uchinchi", "to'rtinchi", "beshinchi", 
             "oltinchi", "yettinchi", "sakkizinchi", "to'qqizinchi"]
    tens = ["", "o'n", "yigirma", "o'ttiz", "qirq", "ellik", 
            "oltmish", "yetmish", "sakson", "to'qson"]
    
    if n <= 0:
        return str(n)
    if n < 10:
        return units[n].capitalize()
    elif n < 100:
        t = n // 10
        u = n % 10
        if u == 0:
            ten_ordinals = {
                1: "O'ninchi", 2: "Yigirmanchi", 3: "O'ttizinchi", 4: "Qirqinchi",
                5: "Elliginchi", 6: "Oltmishinchi", 7: "Yetmishinchi", 8: "Saksoninchi", 9: "To'qsoninchi"
            }
            return ten_ordinals.get(t, f"{n}-chi")
        return f"{tens[t].capitalize()} {units[u]}"
    else:
        return f"{n}-raqamli"

def room_to_uzbek(room_str: str) -> str:
    """Converts room like '1-xona' to 'birinchi xonaga'"""
    room_map = {
        "1-xona": "birinchi xonaga",
        "2-xona": "ikkinchi xonaga",
        "3-xona": "uchinchi xonaga",
        "4-xona": "to'rtinchi xonaga",
        "5-xona": "beshinchi xonaga"
    }
    return room_map.get(room_str.strip().lower(), f"{room_str}ga")

def parse_time_minutes(time_str: str, default_minutes: int, is_end: bool = False) -> int:
    """
    Parses 'HH:MM' string to minutes from start of day (0 to 1440).
    If is_end=True, '00:00', '24:00', or '23:59' is converted to 1440 (midnight end of day).
    """
    if not time_str:
        return default_minutes
    t = time_str.strip()
    if is_end and t in ("00:00", "24:00", "23:59"):
        return 24 * 60
    try:
        parts = t.split(":")
        h = int(parts[0])
        m = int(parts[1]) if len(parts) > 1 else 0
        return h * 60 + m
    except Exception:
        return default_minutes

def is_time_in_window(check_time_str: str, start_str: str, end_str: str) -> bool:
    """
    Checks if check_time_str ('HH:MM') is within start_str and end_str.
    Supports windows ending at '00:00' / '24:00' as midnight.
    """
    chk_m = parse_time_minutes(check_time_str, 0)
    s_m = parse_time_minutes(start_str, 8 * 60)
    e_m = parse_time_minutes(end_str, 24 * 60, is_end=True)
    if e_m <= s_m:
        e_m = 24 * 60
    return s_m <= chk_m <= e_m

class WebSocketManager:
    def __init__(self):
        self.active_connections: List[Any] = []

    async def connect(self, websocket: Any):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: Any):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)

ws_manager = WebSocketManager()

class QueueEngine:
    @staticmethod
    async def get_next_daily_number(db: AsyncSession, source: str = "web") -> tuple[int, str]:
        """
        Finds next sequential daily number for the given source (today):
        - If source == 'reception' (Jonli): prefix 'J', counts today's reception queues -> (count, f"J-{count}")
        - Else (Onlayn - web/telegram): prefix 'O', counts today's non-reception queues -> (count, f"O-{count}")
        """
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        is_reception = (source == "reception")
        if is_reception:
            stmt = select(func.max(QueueItem.daily_number)).where(
                QueueItem.created_at >= today_start,
                QueueItem.source == "reception"
            )
            prefix = "J"
        else:
            stmt = select(func.max(QueueItem.daily_number)).where(
                QueueItem.created_at >= today_start,
                QueueItem.source != "reception"
            )
            prefix = "O"
        res = await db.execute(stmt)
        max_num = res.scalar() or 0
        next_num = max_num + 1
        ticket_code = f"{prefix}-{next_num}"
        return next_num, ticket_code

    @staticmethod
    async def get_doctor_avg_time(doctor_id: int, db: AsyncSession) -> float:
        """
        Calculates T_avg: Average duration of last 3 completed consultations.
        Default is 10.0 minutes if no history exists.
        """
        stmt = (
            select(QueueItem)
            .where(
                QueueItem.doctor_id == doctor_id,
                QueueItem.status == "completed",
                QueueItem.started_at.isnot(None),
                QueueItem.finished_at.isnot(None)
            )
            .order_by(desc(QueueItem.finished_at))
            .limit(3)
        )
        res = await db.execute(stmt)
        items = res.scalars().all()

        durations = []
        for it in items:
            if it.started_at and it.finished_at:
                diff_minutes = (it.finished_at - it.started_at).total_seconds() / 60.0
                if 1.0 <= diff_minutes <= 60.0:
                    durations.append(diff_minutes)

        if durations:
            avg_time = round(sum(durations) / len(durations), 1)
        else:
            # Fallback to doctor's configured avg time or 10.0
            doc = await db.get(Doctor, doctor_id)
            avg_time = doc.avg_consultation_minutes if doc else 10.0

        # Update doctor's table
        doc = await db.get(Doctor, doctor_id)
        if doc and abs(doc.avg_consultation_minutes - avg_time) > 0.05:
            doc.avg_consultation_minutes = avg_time
            await db.commit()

        return avg_time

    @staticmethod
    async def calculate_queue_state(doctor_id: int, db: AsyncSession) -> Dict[str, Any]:
        """
        Dynamic Queue Math Model:
        T_current = max(0, T_avg - t_elapsed)
        If t_elapsed >= T_avg -> T_current = 1 min buffer
        ETA_i = T_now + T_current + ((i - 1) * T_avg)
        """
        now = datetime.now()
        today = now.date()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        t_avg = await QueueEngine.get_doctor_avg_time(doctor_id, db)

        # 1. Active consultation (called or in_progress) TODAY
        stmt_active = (
            select(QueueItem)
            .where(
                QueueItem.doctor_id == doctor_id,
                QueueItem.status.in_(["called", "in_progress"]),
                or_(
                    QueueItem.called_at >= today_start,
                    QueueItem.booking_date == today,
                    and_(QueueItem.booking_date.is_(None), QueueItem.created_at >= today_start)
                )
            )
            .order_by(desc(QueueItem.called_at))
            .limit(1)
        )
        res_active = await db.execute(stmt_active)
        active_patient = res_active.scalars().first()

        t_current = 0.0
        elapsed_seconds = 0
        if active_patient:
            start_ref = active_patient.started_at or active_patient.called_at or now
            t_elapsed_min = (now - start_ref).total_seconds() / 60.0
            elapsed_seconds = int((now - start_ref).total_seconds())
            if t_elapsed_min >= t_avg:
                t_current = 1.0  # 1-minute delay buffer
            else:
                t_current = max(0.0, t_avg - t_elapsed_min)

        # 2. Waiting queue for TODAY
        stmt_waiting = (
            select(QueueItem)
            .where(
                QueueItem.doctor_id == doctor_id,
                QueueItem.status == "waiting",
                or_(
                    QueueItem.booking_date == today,
                    and_(QueueItem.booking_date.is_(None), QueueItem.created_at >= today_start)
                )
            )
            .order_by(QueueItem.daily_number.asc())
        )
        res_waiting = await db.execute(stmt_waiting)
        waiting_list = res_waiting.scalars().all()

        doc = await db.get(Doctor, doctor_id)
        doctor_name = doc.full_name if doc else "Shifokor"
        room_number = doc.room_number if doc else "1-xona"

        upcoming = []
        for idx, item in enumerate(waiting_list, start=1):
            # ETA formula: T_now + T_current + ((i - 1) * T_avg)
            wait_min = t_current + ((idx - 1) * t_avg)
            eta_time = now + timedelta(minutes=wait_min)
            ticket = item.ticket_code or (f"J-{item.daily_number}" if item.source == "reception" else f"O-{item.daily_number}")
            is_paid = (item.payment_status == "paid" or (item.payment_amount and item.payment_amount > 0))
            status_label = "Tasdiqlangan" if is_paid else "Jarayonda"
            upcoming.append({
                "id": item.id,
                "queue_number": ticket,
                "ticket_code": ticket,
                "daily_number": item.daily_number,
                "patient_name": item.patient_name,
                "patient_phone": item.patient_phone,
                "source": item.source or "web",
                "payment_amount": float(item.payment_amount or 0.0),
                "payment_status": "paid" if is_paid else "unpaid",
                "is_confirmed": is_paid,
                "status_label": status_label,
                "call_count": item.call_count or 0,
                "booking_date": str(item.booking_date) if item.booking_date else str(now.date()),
                "preferred_time": item.preferred_time,
                "doctor_id": doctor_id,
                "doctor_name": doctor_name,
                "room_number": room_number,
                "wait_minutes": int(round(wait_min)),
                "estimated_time": eta_time.strftime("%H:%M"),
                "position": idx
            })

        # 3. Today's completed patients & revenue for this doctor
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        stmt_completed = (
            select(QueueItem)
            .where(
                QueueItem.doctor_id == doctor_id,
                QueueItem.created_at >= today_start,
                QueueItem.status == "completed"
            )
            .order_by(desc(QueueItem.finished_at))
        )
        res_completed = await db.execute(stmt_completed)
        completed_items = res_completed.scalars().all()

        completed_count = len(completed_items)
        today_revenue = sum(float(it.payment_amount or 0.0) for it in completed_items if (it.payment_status == "paid" or (it.payment_amount and it.payment_amount > 0)))

        completed_list = [{
            "id": it.id,
            "queue_number": it.ticket_code or (f"J-{it.daily_number}" if it.source == "reception" else f"O-{it.daily_number}"),
            "ticket_code": it.ticket_code or (f"J-{it.daily_number}" if it.source == "reception" else f"O-{it.daily_number}"),
            "daily_number": it.daily_number,
            "patient_name": it.patient_name,
            "source": it.source or "web",
            "payment_amount": float(it.payment_amount or 0.0),
            "payment_status": it.payment_status or ("paid" if (it.payment_amount and it.payment_amount > 0) else "unpaid"),
            "finished_at": it.finished_at.strftime("%H:%M") if it.finished_at else "--:--"
        } for it in completed_items]

        active_ticket = None
        if active_patient:
            active_ticket = active_patient.ticket_code or (f"J-{active_patient.daily_number}" if active_patient.source == "reception" else f"O-{active_patient.daily_number}")

        return {
            "doctor_id": doctor_id,
            "doctor_name": doctor_name,
            "room_number": room_number,
            "average_wait_minutes": t_avg,
            "current_serving": active_ticket,
            "current_patient": {
                "id": active_patient.id,
                "queue_number": active_ticket,
                "ticket_code": active_ticket,
                "daily_number": active_patient.daily_number,
                "patient_name": active_patient.patient_name,
                "patient_phone": active_patient.patient_phone,
                "source": active_patient.source or "web",
                "payment_amount": float(active_patient.payment_amount or 0.0),
                "payment_status": active_patient.payment_status or ("paid" if (active_patient.payment_amount and active_patient.payment_amount > 0) else "unpaid"),
                "doctor_name": doctor_name,
                "room_number": room_number,
                "status": active_patient.status,
                "call_count": active_patient.call_count or 1,
                "elapsed_seconds": elapsed_seconds
            } if active_patient else None,
            "upcoming": upcoming,
            "total_waiting": len(upcoming),
            "doctor_stats": {
                "completed_count": completed_count,
                "today_revenue": today_revenue,
                "online_waiting": len([u for u in upcoming if u["source"] != "reception"]),
                "live_waiting": len([u for u in upcoming if u["source"] == "reception"])
            },
            "completed_list": completed_list
        }

    @staticmethod
    async def calculate_clinic_queue_state(db: AsyncSession) -> Dict[str, Any]:
        """Calculates queue state across the entire clinic for waiting hall Smart TVs"""
        now = datetime.now()
        today = now.date()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        stmt_active = (
            select(QueueItem)
            .where(
                QueueItem.status.in_(["called", "in_progress"]),
                or_(
                    QueueItem.called_at >= today_start,
                    QueueItem.booking_date == today,
                    and_(QueueItem.booking_date.is_(None), QueueItem.created_at >= today_start)
                )
            )
            .order_by(desc(QueueItem.called_at))
            .limit(1)
        )
        res_active = await db.execute(stmt_active)
        active_patient = res_active.scalars().first()
        active_doc = await db.get(Doctor, active_patient.doctor_id) if active_patient else None

        docs_res = await db.execute(select(Doctor))
        all_doctors = {d.id: d for d in docs_res.scalars().all()}

        all_upcoming = []
        for d_id in all_doctors.keys():
            d_state = await QueueEngine.calculate_queue_state(d_id, db)
            all_upcoming.extend(d_state["upcoming"])
        all_upcoming.sort(key=lambda x: x["queue_number"])

        # Clean upcoming list including full patient info for dashboards & Smart TVs
        clean_upcoming = [{
            "id": u["id"],
            "queue_number": u["queue_number"],
            "ticket_code": u.get("ticket_code", u["queue_number"]),
            "daily_number": u.get("daily_number"),
            "patient_name": u["patient_name"],
            "patient_phone": u.get("patient_phone", ""),
            "source": u.get("source", "web"),
            "doctor_id": u.get("doctor_id"),
            "doctor_name": u.get("doctor_name", "Dr. Umarbek"),
            "room_number": u.get("room_number", "1-xona"),
            "payment_amount": float(u.get("payment_amount", 0.0) or 0.0),
            "payment_status": u.get("payment_status", "unpaid"),
            "call_count": u.get("call_count", 0),
            "preferred_time": u.get("preferred_time"),
            "estimated_time": u.get("estimated_time"),
            "wait_minutes": u.get("wait_minutes", 0),
            "is_confirmed": u.get("is_confirmed", False),
            "status_label": u.get("status_label", "Jarayonda"),
            "booking_date": u.get("booking_date"),
            "position": u.get("position", 1)
        } for u in all_upcoming]

        online_upcoming = [u for u in clean_upcoming if u["source"] != "reception"]
        live_upcoming = [u for u in clean_upcoming if u["source"] == "reception"]

        # Today's completed patients & revenue clinic-wide
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        stmt_completed = (
            select(QueueItem)
            .where(
                QueueItem.created_at >= today_start,
                QueueItem.status == "completed"
            )
            .order_by(desc(QueueItem.finished_at))
        )
        res_completed = await db.execute(stmt_completed)
        completed_items = res_completed.scalars().all()

        completed_count = len(completed_items)
        today_revenue = sum(float(it.payment_amount or 0.0) for it in completed_items if (it.payment_status == "paid" or (it.payment_amount and it.payment_amount > 0)))

        completed_list = [{
            "id": it.id,
            "queue_number": it.ticket_code or (f"J-{it.daily_number}" if it.source == "reception" else f"O-{it.daily_number}"),
            "ticket_code": it.ticket_code or (f"J-{it.daily_number}" if it.source == "reception" else f"O-{it.daily_number}"),
            "daily_number": it.daily_number,
            "patient_name": it.patient_name,
            "source": it.source or "web",
            "payment_amount": float(it.payment_amount or 0.0),
            "payment_status": it.payment_status or ("paid" if (it.payment_amount and it.payment_amount > 0) else "unpaid"),
            "finished_at": it.finished_at.strftime("%H:%M") if it.finished_at else "--:--"
        } for it in completed_items]

        active_ticket = None
        if active_patient:
            active_ticket = active_patient.ticket_code or (f"J-{active_patient.daily_number}" if active_patient.source == "reception" else f"O-{active_patient.daily_number}")

        return {
            "doctor_id": 0,
            "doctor_name": "Barcha Shifokorlar (Umumiy)",
            "room_number": "Barcha Xonalar",
            "average_wait_minutes": 10.0,
            "current_serving": active_ticket,
            "current_patient": {
                "id": active_patient.id,
                "queue_number": active_ticket,
                "ticket_code": active_ticket,
                "daily_number": active_patient.daily_number,
                "patient_name": active_patient.patient_name,
                "patient_phone": active_patient.patient_phone,
                "source": active_patient.source or "web",
                "payment_amount": float(active_patient.payment_amount or 0.0),
                "payment_status": active_patient.payment_status or ("paid" if (active_patient.payment_amount and active_patient.payment_amount > 0) else "unpaid"),
                "doctor_name": active_doc.full_name if active_doc else "Dr. Umarbek G'ulomov",
                "room_number": active_doc.room_number if active_doc else "1-xona",
                "status": active_patient.status if active_patient else "standby",
                "call_count": active_patient.call_count or 1,
                "elapsed_seconds": 0
            } if active_patient else None,
            "upcoming": clean_upcoming,
            "online_upcoming": online_upcoming,
            "live_upcoming": live_upcoming,
            "total_waiting": len(clean_upcoming),
            "total_online": len(online_upcoming),
            "total_live": len(live_upcoming),
            "doctor_stats": {
                "completed_count": completed_count,
                "today_revenue": today_revenue,
                "online_waiting": len(online_upcoming),
                "live_waiting": len(live_upcoming)
            },
            "completed_list": completed_list
        }

    @staticmethod
    async def broadcast_queue_sync(doctor_id: int, db: AsyncSession):
        doc_state = await QueueEngine.calculate_queue_state(doctor_id, db)
        clinic_state = await QueueEngine.calculate_clinic_queue_state(db)
        payload = {
            "event": "QUEUE_SYNC",
            "doctor_id": doctor_id,
            "data": clinic_state,
            "doc_state": doc_state
        }
        await ws_manager.broadcast(payload)

        # Notify waiting telegram patients if any
        try:
            from backend.bot.bot import telegram_bot
            if telegram_bot.token:
                for up in doc_state.get("upcoming", []):
                    item = await db.get(QueueItem, up["id"])
                    if item and item.telegram_chat_id:
                        asyncio.create_task(
                            telegram_bot.notify_queue_updated(
                                chat_id=item.telegram_chat_id,
                                queue_number=item.daily_number,
                                new_eta=up["estimated_time"],
                                people_ahead=up["position"] - 1
                            )
                        )
        except Exception:
            pass

        return doc_state

    @staticmethod
    async def get_doctor_available_slots(doctor_id: int, db: AsyncSession, target_date_str: Optional[str] = None) -> Dict[str, Any]:
        """
        Calculates available consultation time slots based on admin clinic working hours (e.g. 08:00 - 16:00, or 08:00 - 00:00),
        checks Sunday closure and booked conflicts for target_date.
        """
        now = datetime.now()
        today = now.date()

        # Parse target date
        target_date = today
        if target_date_str:
            try:
                target_date = datetime.strptime(target_date_str.strip(), "%Y-%m-%d").date()
            except Exception:
                target_date = today

        # Get clinic configuration
        res_c = await db.execute(select(ClinicInfo))
        clinic = res_c.scalars().first()
        queue_start = clinic.queue_start_time if clinic and clinic.queue_start_time else "08:00"
        queue_end = clinic.queue_end_time if clinic and clinic.queue_end_time else "16:00"
        sunday_closed = clinic.sunday_closed if (clinic and clinic.sunday_closed is not None) else True

        display_end = "24:00" if queue_end == "00:00" else queue_end

        # Sunday check (yakshanba kuni navbat olish bo'limi ishlamasin)
        if target_date.weekday() == 6 and sunday_closed:
            return {
                "doctor_id": doctor_id,
                "target_date": str(target_date),
                "is_sunday": True,
                "is_closed": True,
                "all_slots": [],
                "booked_slots": [],
                "available_slots": [],
                "queue_start_time": queue_start,
                "queue_end_time": queue_end,
                "display_end_time": display_end,
                "mode_notice": "Yakshanba — dam olish kuni. Navbat olish va qabul mavjud emas.",
                "warning_notice": "🛑 Yakshanba — dam olish kuni. Navbat olish bo'limi ishlamaydi."
            }

        # Generate standard slots based on admin configured hours (e.g. 08:00 to 16:00 or 08:00 to 00:00)
        start_m = parse_time_minutes(queue_start, 8 * 60)
        end_m = parse_time_minutes(queue_end, 24 * 60, is_end=True)
        if end_m <= start_m:
            end_m = 24 * 60

        slot_duration = 20  # 20 minutes interval
        standard_slots = []
        cur_m = start_m
        # If end is 1440 (midnight), last slot begins at 23:40
        max_slot = end_m if end_m < 1440 else (1440 - slot_duration)
        while cur_m <= max_slot:
            h = cur_m // 60
            m = cur_m % 60
            standard_slots.append(f"{h:02d}:{m:02d}")
            cur_m += slot_duration

        # Fetch booked slots for the target date and doctor
        stmt = (
            select(QueueItem.preferred_time)
            .where(
                QueueItem.doctor_id == doctor_id,
                QueueItem.booking_date == target_date,
                QueueItem.status.in_(["waiting", "called", "in_progress"]),
                QueueItem.preferred_time.isnot(None)
            )
        )
        res = await db.execute(stmt)
        booked_slots = set(s for s in res.scalars().all() if s)

        unbooked_slots = [s for s in standard_slots if s not in booked_slots]

        if target_date == today:
            cur_time_str = now.strftime("%H:%M")
            future_unbooked = [s for s in unbooked_slots if s >= cur_time_str]
            available_slots = future_unbooked
        else:
            available_slots = unbooked_slots

        return {
            "doctor_id": doctor_id,
            "target_date": str(target_date),
            "is_sunday": False,
            "is_closed": False,
            "all_slots": standard_slots,
            "booked_slots": list(booked_slots),
            "available_slots": available_slots,
            "queue_start_time": queue_start,
            "queue_end_time": queue_end,
            "display_end_time": display_end,
            "mode_notice": f"Sizga ma'qul vaqtda navbat olish rejimidasiz. O‘zingizga qulay borish vaqtini tanlang ({queue_start} dan {display_end} gacha).",
            "warning_notice": "⚠️ Ushbu vaqt shifokor qabuli xronometrajiga asosan taxminiy hisoblangan. Navbatingiz bu vaqtdan sal oldin yoki sal keyinroq kelishi mumkin. Iltimos, 10–15 daqiqa oldin zalda hozir bo‘ling!"
        }

    @staticmethod
    async def call_next_patient(doctor_id: Optional[int], db: AsyncSession) -> Dict[str, Any]:
        """
        Alternating 1:1 Dispatcher:
        Calls 1 patient from Jonli (reception) and 1 from Onlayn (web/telegram) alternately.
        If one queue is empty, smoothly takes from the other.
        """
        # 1. Check last called patient's source to alternate
        stmt_last = (
            select(QueueItem)
            .where(
                QueueItem.status.in_(["called", "in_progress", "completed"]),
                QueueItem.doctor_id == doctor_id if doctor_id else True
            )
            .order_by(desc(QueueItem.called_at))
            .limit(1)
        )
        res_last = await db.execute(stmt_last)
        last_item = res_last.scalars().first()

        # If last called was reception (jonli), prefer onlayn (web/telegram); otherwise prefer jonli
        prefer_onlayn = bool(last_item and last_item.source == "reception")

        today = datetime.now().date()
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        stmt_base = select(QueueItem).where(
            QueueItem.status == "waiting",
            or_(
                QueueItem.booking_date == today,
                and_(QueueItem.booking_date.is_(None), QueueItem.created_at >= today_start)
            )
        )
        if doctor_id:
            stmt_base = stmt_base.where(QueueItem.doctor_id == doctor_id)

        next_item = None
        if prefer_onlayn:
            # Try Onlayn first
            stmt_onlayn = stmt_base.where(QueueItem.source != "reception").order_by(QueueItem.daily_number.asc()).limit(1)
            res = await db.execute(stmt_onlayn)
            next_item = res.scalars().first()
            if not next_item:
                stmt_jonli = stmt_base.where(QueueItem.source == "reception").order_by(QueueItem.daily_number.asc()).limit(1)
                res = await db.execute(stmt_jonli)
                next_item = res.scalars().first()
        else:
            # Try Jonli first
            stmt_jonli = stmt_base.where(QueueItem.source == "reception").order_by(QueueItem.daily_number.asc()).limit(1)
            res = await db.execute(stmt_jonli)
            next_item = res.scalars().first()
            if not next_item:
                stmt_onlayn = stmt_base.where(QueueItem.source != "reception").order_by(QueueItem.daily_number.asc()).limit(1)
                res = await db.execute(stmt_onlayn)
                next_item = res.scalars().first()

        if not next_item:
            raise ValueError("Kutish zalida navbat kutayotgan bemorlar yo'q")

        return await QueueEngine.call_patient(next_item.id, db)

    @staticmethod
    async def call_patient(queue_id: int, db: AsyncSession) -> Dict[str, Any]:
        """
        Doctor calls a patient:
        Sets status = 'called', records called_at, started_at, and increments call_count.
        If previous patient was called/in_progress without completing or cancelling,
        they return to waiting queue with call_count >= 1 ('1 marta chaqirilgan') and do NOT disappear.
        Generates source-specific announcement:
        - Jonli: 'Diqqat! Jonli navbatda turgan {num_ord} raqamli bemor, {room_uz} kiring!'
        - Onlayn: 'Diqqat! {num_ord} raqamli bemor {patient_name}, {room_uz}, shifokor qabuliga marhamat!'
        Emits PATIENT_CALLED and updates QUEUE_SYNC.
        """
        item = await db.get(QueueItem, queue_id)
        if not item:
            raise ValueError("Queue item not found")

        doc = await db.get(Doctor, item.doctor_id)
        room_name = doc.room_number if doc else "1-xona"
        doctor_name = doc.full_name if doc else "Shifokor"

        # Return any previously active uncompleted patient for this doctor to waiting queue with call_count
        stmt_prev = select(QueueItem).where(
            QueueItem.doctor_id == item.doctor_id,
            QueueItem.status.in_(["called", "in_progress"]),
            QueueItem.id != item.id
        )
        prev_res = await db.execute(stmt_prev)
        prev_called = prev_res.scalars().all()
        for p in prev_called:
            p.status = "waiting"
            if not p.call_count or p.call_count < 1:
                p.call_count = 1

        now = datetime.now()
        item.status = "called"
        item.call_count = (item.call_count or 0) + 1
        item.called_at = now
        item.started_at = now
        await db.commit()
        await db.refresh(item)

        num_ord = number_to_uzbek_ordinal(item.daily_number)
        room_uz = room_to_uzbek(room_name)
        is_jonli = (item.source == "reception")
        ticket = item.ticket_code or (f"J-{item.daily_number}" if is_jonli else f"O-{item.daily_number}")

        if is_jonli:
            audio_text = f"Diqqat! Jonli navbatdagi {num_ord} raqamli bemor, {room_uz} kirsin!"
        else:
            audio_text = f"Diqqat! Onlayn navbatdagi {num_ord} raqamli bemor {item.patient_name}, {room_uz}, shifokor qabuliga marhamat!"

        audio_url = f"/api/tts?text={urllib.parse.quote(audio_text)}&lang=uz"

        # Pre-cache audio asynchronously
        try:
            from backend.tts import generate_speech_file
            asyncio.create_task(generate_speech_file(audio_text, "uz"))
        except Exception:
            pass

        called_payload = {
            "event": "PATIENT_CALLED",
            "data": {
                "queue_id": item.id,
                "queue_number": ticket,
                "ticket_code": ticket,
                "daily_number": item.daily_number,
                "patient_name": item.patient_name,
                "doctor_name": doctor_name,
                "room": room_name,
                "source": item.source,
                "is_jonli": is_jonli,
                "audio_text": audio_text,
                "audio_url": audio_url
            }
        }
        await ws_manager.broadcast(called_payload)

        # If patient registered via Telegram, send urgent call alert
        if item.telegram_chat_id:
            try:
                from backend.bot.bot import telegram_bot
                asyncio.create_task(
                    telegram_bot.notify_patient_called(
                        chat_id=item.telegram_chat_id,
                        queue_number=ticket,
                        room=room_name,
                        doctor_name=doctor_name
                    )
                )
            except Exception:
                pass

        await QueueEngine.broadcast_queue_sync(item.doctor_id, db)
        return called_payload["data"]

    @staticmethod
    async def recall_patient(queue_id: int, db: AsyncSession) -> Dict[str, Any]:
        """Re-calls active patient on TV with chime & speech"""
        item = await db.get(QueueItem, queue_id)
        if not item:
            raise ValueError("Queue item not found")

        doc = await db.get(Doctor, item.doctor_id)
        room_name = doc.room_number if doc else "1-xona"
        doctor_name = doc.full_name if doc else "Shifokor"

        num_ord = number_to_uzbek_ordinal(item.daily_number)
        room_uz = room_to_uzbek(room_name)
        is_jonli = (item.source == "reception")
        ticket = item.ticket_code or (f"J-{item.daily_number}" if is_jonli else f"O-{item.daily_number}")

        if is_jonli:
            audio_text = f"Diqqat! Jonli navbatdagi {num_ord} raqamli bemor, {room_uz} kirsin!"
        else:
            audio_text = f"Diqqat! Onlayn navbatdagi {num_ord} raqamli bemor {item.patient_name}, {room_uz}, shifokor qabuliga marhamat!"
        audio_url = f"/api/tts?text={urllib.parse.quote(audio_text)}&lang=uz"

        try:
            from backend.tts import generate_speech_file
            asyncio.create_task(generate_speech_file(audio_text, "uz"))
        except Exception:
            pass

        item.call_count = (item.call_count or 0) + 1
        await db.commit()

        called_payload = {
            "event": "PATIENT_CALLED",
            "data": {
                "queue_id": item.id,
                "queue_number": ticket,
                "ticket_code": ticket,
                "daily_number": item.daily_number,
                "patient_name": item.patient_name,
                "doctor_name": doctor_name,
                "room": room_name,
                "source": item.source,
                "is_jonli": is_jonli,
                "call_count": item.call_count,
                "audio_text": audio_text,
                "audio_url": audio_url
            }
        }
        await ws_manager.broadcast(called_payload)
        return called_payload["data"]

    @staticmethod
    async def skip_absent_patient(queue_id: int, db: AsyncSession) -> Dict[str, Any]:
        """
        Shifokor chaqirganda bemor yo'q bo'lsa (kelmagan bo'lsa):
        Bemor o'chib ketmaydi, status = 'waiting' bo'lib, call_count >= 1 saqlanadi ('1 marta chaqirilgan').
        Keyingi navbatdagi bemor avtomatik chaqiriladi.
        Agar keyingi bemor bo'lmasa, navbat holati yangilanib zalga sync qilinadi.
        """
        item = await db.get(QueueItem, queue_id)
        if not item:
            raise ValueError("Queue item not found")

        item.status = "waiting"
        item.call_count = max(1, (item.call_count or 0))
        await db.commit()
        await db.refresh(item)

        # Try to call next patient for this doctor
        try:
            next_data = await QueueEngine.call_next_patient(item.doctor_id, db)
            return {
                "success": True,
                "skipped_id": item.id,
                "patient_name": item.patient_name,
                "call_count": item.call_count,
                "called_next": True,
                "next_patient": next_data
            }
        except Exception:
            # No next patient waiting right now
            await QueueEngine.broadcast_queue_sync(item.doctor_id, db)
            return {
                "success": True,
                "skipped_id": item.id,
                "patient_name": item.patient_name,
                "call_count": item.call_count,
                "called_next": False,
                "message": f"№ {item.ticket_code or item.daily_number} ({item.patient_name}) ro'yxatda '{item.call_count} marta chaqirilgan' deb saqlandi. Hozirda keyingi kutayotgan bemor yo'q."
            }

    @staticmethod
    async def complete_patient(queue_id: int, db: AsyncSession) -> Dict[str, Any]:
        """
        Completes current patient visit:
        Sets finished_at, updates T_avg, re-indexes queue, and broadcasts sync.
        """
        item = await db.get(QueueItem, queue_id)
        if not item:
            raise ValueError("Queue item not found")

        item.status = "completed"
        item.finished_at = datetime.now()
        await db.commit()
        await db.refresh(item)

        # Recalculate T_avg and broadcast
        await QueueEngine.broadcast_queue_sync(item.doctor_id, db)
        return {"id": item.id, "status": "completed"}

    @staticmethod
    async def cancel_patient(queue_id: int, db: AsyncSession) -> Dict[str, Any]:
        """
        Cancels patient queue:
        Sets status = 'cancelled', re-indexes queue immediately, and broadcasts sync.
        """
        item = await db.get(QueueItem, queue_id)
        if not item:
            raise ValueError("Queue item not found")

        item.status = "cancelled"
        item.finished_at = datetime.now()
        await db.commit()
        await db.refresh(item)

        await QueueEngine.broadcast_queue_sync(item.doctor_id, db)
        return {"id": item.id, "status": "cancelled"}

    @staticmethod
    async def clean_expired_daily_queues(db: AsyncSession, include_all_active: bool = False) -> Dict[str, Any]:
        """
        00:00 da o'tgan kungi barcha yopilmagan (waiting, called, in_progress) navbatlarni o'chirish / tozalash.
        Yangi kun uchun hisoblagich 1 dan boshlanadi va yangidan hisoblanadi.
        include_all_active=True bo'lsa, faol navbatlarni to'liq tozalaydi (admin majburiy tozalashi yoki yangi kun uchun).
        """
        now = datetime.now()
        today = now.date()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        if include_all_active:
            stmt_expired = select(QueueItem).where(
                QueueItem.status.in_(["waiting", "called", "in_progress"])
            )
        else:
            stmt_expired = select(QueueItem).where(
                QueueItem.status.in_(["waiting", "called", "in_progress"]),
                or_(
                    QueueItem.booking_date < today,
                    and_(QueueItem.booking_date.is_(None), QueueItem.created_at < today_start)
                )
            )
        res = await db.execute(stmt_expired)
        expired_items = res.scalars().all()

        cleaned_count = len(expired_items)
        for item in expired_items:
            await db.delete(item)

        if cleaned_count > 0:
            await db.commit()

        # Broadcast fresh queue state across clinic (Smart TV, Doctor dashboards)
        clinic_state = await QueueEngine.calculate_clinic_queue_state(db)
        await ws_manager.broadcast({
            "event": "QUEUE_SYNC",
            "message": "DAILY_RESET_00_00",
            "data": clinic_state
        })

        return {
            "success": True,
            "cleaned_count": cleaned_count,
            "reset_date": str(today),
            "timestamp": now.strftime("%Y-%m-%d %H:%M:%S")
        }
