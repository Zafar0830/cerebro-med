from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from backend.database import get_db
from backend.models import QueueItem, Doctor, ClinicInfo
from backend.queue_engine import QueueEngine, is_time_in_window

router = APIRouter(prefix="/api/queue", tags=["Queue"])

class TakeQueueRequest(BaseModel):
    patient_name: str = Field(..., min_length=2, max_length=100)
    patient_phone: str = Field(..., min_length=7, max_length=20)
    doctor_id: int
    source: str = "web"
    preferred_time: Optional[str] = None
    booking_date: Optional[str] = None
    telegram_chat_id: Optional[int] = None
    bypass_time_check: Optional[bool] = False

class QueueActionRequest(BaseModel):
    queue_id: int

class CallNextRequest(BaseModel):
    doctor_id: Optional[int] = None

@router.post("/call-next")
async def call_next_queue(payload: Optional[CallNextRequest] = None, db: AsyncSession = Depends(get_db)):
    try:
        doc_id = payload.doctor_id if (payload and payload.doctor_id != 0) else None
        data = await QueueEngine.call_next_patient(doc_id, db)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/take")
async def take_queue(payload: TakeQueueRequest, db: AsyncSession = Depends(get_db)):
    doc = await db.get(Doctor, payload.doctor_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Shifokor topilmadi")

    today = datetime.now().date()
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    # Date Validation: O'tgan sanani tanlab bo'lmaydi (1 kun oldin tanlash imkoni yo'q, faqat 1 kun uchun amal qiladi)
    target_booking_date = today
    if payload.booking_date:
        try:
            parsed_date = datetime.strptime(payload.booking_date.strip(), "%Y-%m-%d").date()
            if parsed_date < today:
                raise HTTPException(
                    status_code=400,
                    detail="1 kun oldin (o'tgan sanaga) navbat olib bo'lmaydi! Iltimos, bugun yoki kelgusi sanani tanlang."
                )
            target_booking_date = parsed_date
        except ValueError:
            pass

    # 1. Klinika ish vaqti va dam olish kuni sozlamalari
    res_c = await db.execute(select(ClinicInfo))
    clinic = res_c.scalars().first()
    queue_start = clinic.queue_start_time if clinic and clinic.queue_start_time else "08:00"
    queue_end = clinic.queue_end_time if clinic and clinic.queue_end_time else "16:00"
    sunday_closed = clinic.sunday_closed if (clinic and clinic.sunday_closed is not None) else True
    display_end = "24:00" if queue_end == "00:00" else queue_end

    # 2. Yakshanba kuni navbat olishni bloklash (yakshanba dam olish kuni)
    if sunday_closed and target_booking_date.weekday() == 6:
        raise HTTPException(
            status_code=400,
            detail="Yakshanba — dam olish kuni! Navbat olish bo'limi yakshanba kuni ishlamaydi. Iltimos, dushanbadan shanbagacha bo'lgan kunlarni tanlang."
        )

    # 3. Navbat olish soati tekshiruvi
    pref_time = payload.preferred_time.strip() if payload.preferred_time else None
    if pref_time:
        if not is_time_in_window(pref_time, queue_start, queue_end):
            raise HTTPException(
                status_code=400,
                detail=f"Navbat olish vaqti faqat {queue_start} dan {display_end} oralig'ida bo'lishi mumkin!"
            )

    if payload.source == "web" and not payload.bypass_time_check:
        if target_booking_date == today:
            now_time_str = datetime.now().strftime("%H:%M")
            if not is_time_in_window(now_time_str, queue_start, queue_end):
                raise HTTPException(
                    status_code=400,
                    detail=f"Navbat olish soati {queue_start} dan {display_end} gacha belgilangan. Hozirda bugun uchun navbat olish yopiq!"
                )

    # Preferred Time & Conflict Check (Only target date booking permitted)
    pref_time = payload.preferred_time.strip() if payload.preferred_time else None
    if pref_time:
        stmt_check = select(QueueItem).where(
            QueueItem.doctor_id == payload.doctor_id,
            QueueItem.booking_date == target_booking_date,
            QueueItem.preferred_time == pref_time,
            QueueItem.status.in_(["waiting", "called", "in_progress"])
        )
        res_check = await db.execute(stmt_check)
        existing = res_check.scalars().first()
        if existing:
            slots_data = await QueueEngine.get_doctor_available_slots(payload.doctor_id, db, target_date_str=str(target_booking_date))
            raise HTTPException(
                status_code=409,
                detail={
                    "error": "SLOT_CONFLICT",
                    "message": f"Siz belgilagan vaqtingizda ({pref_time}) boshqa mijoz yozilgan.",
                    "recommended_slots": slots_data["available_slots"][:5],
                    "available_slots": slots_data["available_slots"]
                }
            )

    next_num, ticket_code = await QueueEngine.get_next_daily_number(db, source=payload.source)
    
    new_item = QueueItem(
        daily_number=next_num,
        ticket_code=ticket_code,
        patient_name=payload.patient_name.strip(),
        patient_phone=payload.patient_phone.strip(),
        doctor_id=payload.doctor_id,
        source=payload.source,
        status="waiting",
        booking_date=target_booking_date,
        preferred_time=pref_time,
        is_scheduled=bool(pref_time),
        telegram_chat_id=payload.telegram_chat_id,
        created_at=datetime.now()
    )
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)

    # Broadcast updated queue state to all connected TVs & dashboards
    state = await QueueEngine.broadcast_queue_sync(payload.doctor_id, db)

    # Find this patient in upcoming list
    patient_info = next((u for u in state["upcoming"] if u["id"] == new_item.id), None)
    
    eta_time = pref_time if pref_time else (patient_info["estimated_time"] if patient_info else datetime.now().strftime("%H:%M"))
    
    warning_notice = "⚠️ Ushbu vaqt shifokor qabuli xronometrajiga asosan taxminiy hisoblangan. Navbatingiz bu vaqtdan sal oldin yoki sal keyinroq kelishi mumkin. Iltimos, 10–15 daqiqa oldin zalda hozir bo‘ling!"

    return {
        "success": True,
        "ticket": {
            "id": new_item.id,
            "daily_number": new_item.daily_number,
            "ticket_code": new_item.ticket_code or ticket_code,
            "queue_number": new_item.ticket_code or ticket_code,
            "patient_name": new_item.patient_name,
            "doctor_id": doc.id,
            "doctor_name": doc.full_name,
            "room_number": doc.room_number,
            "preferred_time": new_item.preferred_time,
            "is_scheduled": new_item.is_scheduled,
            "position": patient_info["position"] if patient_info else 1,
            "wait_minutes": patient_info["wait_minutes"] if patient_info else int(doc.avg_consultation_minutes),
            "estimated_time": eta_time,
            "current_serving": state["current_serving"],
            "warning_notice": warning_notice,
            "created_at": new_item.created_at.strftime("%H:%M:%S")
        }
    }

@router.get("/slots/{doctor_id}")
async def get_doctor_slots(doctor_id: int, date: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    doc = await db.get(Doctor, doctor_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Shifokor topilmadi")
    return await QueueEngine.get_doctor_available_slots(doctor_id, db, target_date_str=date)

@router.get("/status-all")
async def get_clinic_queue_status(db: AsyncSession = Depends(get_db)):
    return await QueueEngine.calculate_clinic_queue_state(db)

@router.get("/status/{doctor_id}")
async def get_queue_status(doctor_id: int, db: AsyncSession = Depends(get_db)):
    if doctor_id == 0:
        return await QueueEngine.calculate_clinic_queue_state(db)
    doc = await db.get(Doctor, doctor_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Shifokor topilmadi")
    return await QueueEngine.calculate_queue_state(doctor_id, db)

@router.get("/ticket/{queue_id}")
async def get_ticket_status(queue_id: int, db: AsyncSession = Depends(get_db)):
    item = await db.get(QueueItem, queue_id)
    if not item:
        raise HTTPException(status_code=404, detail="Talon topilmadi")

    doc = await db.get(Doctor, item.doctor_id)
    state = await QueueEngine.calculate_queue_state(item.doctor_id, db)
    
    patient_info = next((u for u in state["upcoming"] if u["id"] == item.id), None)
    eta_time = item.preferred_time if (item.preferred_time and item.is_scheduled) else (patient_info["estimated_time"] if patient_info else "--:--")

    warning_notice = "⚠️ Ushbu vaqt shifokor qabuli xronometrajiga asosan taxminiy hisoblangan. Navbatingiz bu vaqtdan sal oldin yoki sal keyinroq kelishi mumkin. Iltimos, 10–15 daqiqa oldin zalda hozir bo‘ling!"

    return {
        "ticket_id": item.id,
        "daily_number": item.daily_number,
        "patient_name": item.patient_name,
        "doctor_name": doc.full_name if doc else "Shifokor",
        "room_number": doc.room_number if doc else "1-xona",
        "status": item.status,
        "preferred_time": item.preferred_time,
        "is_scheduled": item.is_scheduled,
        "current_serving": state["current_serving"],
        "position": patient_info["position"] if patient_info else 0,
        "wait_minutes": patient_info["wait_minutes"] if patient_info else 0,
        "estimated_time": eta_time,
        "warning_notice": warning_notice
    }

@router.post("/call/{queue_id}")
async def call_patient(queue_id: int, db: AsyncSession = Depends(get_db)):
    try:
        data = await QueueEngine.call_patient(queue_id, db)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/recall/{queue_id}")
async def recall_patient(queue_id: int, db: AsyncSession = Depends(get_db)):
    try:
        data = await QueueEngine.recall_patient(queue_id, db)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/skip-absent/{queue_id}")
async def skip_absent_patient(queue_id: int, db: AsyncSession = Depends(get_db)):
    """Bemor chaqirilganda yo'q bo'lsa (kelmagan bo'lsa): o'chib ketmasdan '1 marta chaqirilgan' deb qoladi va keyingisi chaqiriladi"""
    try:
        data = await QueueEngine.skip_absent_patient(queue_id, db)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/complete/{queue_id}")
async def complete_patient(queue_id: int, db: AsyncSession = Depends(get_db)):
    try:
        data = await QueueEngine.complete_patient(queue_id, db)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/cancel/{queue_id}")
async def cancel_patient(queue_id: int, db: AsyncSession = Depends(get_db)):
    try:
        data = await QueueEngine.cancel_patient(queue_id, db)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/restore/{queue_id}")
async def restore_patient(queue_id: int, db: AsyncSession = Depends(get_db)):
    try:
        item = await db.get(QueueItem, queue_id)
        if not item:
            raise HTTPException(status_code=404, detail="Talon topilmadi")
        item.status = "waiting"
        await db.commit()
        await QueueEngine.broadcast_queue_sync(item.doctor_id, db)
        return {"success": True, "message": "Navbat qayta kutishga olindi"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{queue_id}")
async def delete_patient_queue(queue_id: int, db: AsyncSession = Depends(get_db)):
    """Adashib navbat olgan bemorni bazadan butunlay o'chirib tashlash"""
    try:
        item = await db.get(QueueItem, queue_id)
        if not item:
            raise HTTPException(status_code=404, detail="Navbat topilmadi")
        doc_id = item.doctor_id
        await db.delete(item)
        await db.commit()
        await QueueEngine.broadcast_queue_sync(doc_id, db)
        return {"success": True, "message": "Navbat muvaffaqiyatli o'chirildi"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

