from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from backend.database import get_db
from backend.models import Doctor, QueueItem

router = APIRouter(prefix="/api/doctors", tags=["Doctors"])

@router.get("")
async def get_doctors(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Doctor))
    doctors = res.scalars().all()

    now = datetime.now()
    today = now.date()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    output = []
    for doc in doctors:
        # Count waiting patients (faqat bugungi navbatlar)
        stmt = (
            select(func.count(QueueItem.id))
            .where(
                QueueItem.doctor_id == doc.id,
                QueueItem.status == "waiting",
                or_(
                    QueueItem.booking_date == today,
                    and_(QueueItem.booking_date.is_(None), QueueItem.created_at >= today_start)
                )
            )
        )
        count_res = await db.execute(stmt)
        waiting_count = count_res.scalar() or 0

        # Count online waiting
        stmt_online = (
            select(func.count(QueueItem.id))
            .where(
                QueueItem.doctor_id == doc.id,
                QueueItem.status == "waiting",
                QueueItem.source != "reception",
                or_(
                    QueueItem.booking_date == today,
                    and_(QueueItem.booking_date.is_(None), QueueItem.created_at >= today_start)
                )
            )
        )
        online_waiting_count = (await db.execute(stmt_online)).scalar() or 0

        # Count live waiting
        stmt_live = (
            select(func.count(QueueItem.id))
            .where(
                QueueItem.doctor_id == doc.id,
                QueueItem.status == "waiting",
                QueueItem.source == "reception",
                or_(
                    QueueItem.booking_date == today,
                    and_(QueueItem.booking_date.is_(None), QueueItem.created_at >= today_start)
                )
            )
        )
        live_waiting_count = (await db.execute(stmt_live)).scalar() or 0

        # Find currently serving (faqat bugun chaqirilgan/ko'rilayotgan)
        stmt_active = (
            select(QueueItem.daily_number)
            .where(
                QueueItem.doctor_id == doc.id,
                QueueItem.status.in_(["called", "in_progress"]),
                or_(
                    QueueItem.booking_date == today,
                    and_(QueueItem.booking_date.is_(None), QueueItem.created_at >= today_start)
                )
            )
            .order_by(QueueItem.called_at.desc())
            .limit(1)
        )
        active_res = await db.execute(stmt_active)
        curr = active_res.scalar()

        output.append({
            "id": doc.id,
            "full_name": doc.full_name,
            "specialty": doc.specialty,
            "room_number": doc.room_number,
            "avg_consultation_minutes": doc.avg_consultation_minutes,
            "status": doc.status,
            "waiting_count": waiting_count,
            "online_waiting_count": online_waiting_count,
            "live_waiting_count": live_waiting_count,
            "current_serving": curr
        })
    return output

