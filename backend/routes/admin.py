import os
from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel, Field
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, or_, and_
from datetime import datetime, date

from backend.database import get_db
from backend.models import QueueItem, Doctor, Service, ClinicInfo
from backend.queue_engine import QueueEngine, ws_manager

router = APIRouter(prefix="/api/admin", tags=["Admin"])

ADMIN_TOKEN = "cerebro_admin_session_token_123"

class LoginRequest(BaseModel):
    username: str
    password: str

class DoctorCreateUpdate(BaseModel):
    full_name: str
    specialty: str
    room_number: str
    avg_consultation_minutes: float = 10.0
    status: str = "active"

class ServiceCreateUpdate(BaseModel):
    category: str
    name: str
    description: str
    price: float
    image_url: str

class ClinicUpdate(BaseModel):
    name: str
    license_number: str
    reestr_number: str
    stir: str
    phone_primary: str
    address: str
    issuing_authority: str
    queue_start_time: Optional[str] = "08:00"
    queue_end_time: Optional[str] = "16:00"
    sunday_closed: Optional[bool] = True

class AdminQuickQueue(BaseModel):
    patient_name: str
    patient_phone: Optional[str] = ""
    doctor_id: Optional[int] = None
    payment_amount: Optional[float] = 0.0
    payment_status: Optional[str] = "unpaid"
    source: str = "reception"

class PaymentUpdate(BaseModel):
    amount: float
    status: str = "paid"

# 1. Login
@router.post("/login")

def _get_allowed_passwords(fallback: list[str]) -> set[str]:
    raw = os.getenv("ADMIN_PASSWORDS", "").strip()
    if raw:
        items = [x.strip() for x in raw.split(",") if x.strip()]
        if items:
            return set(items)
    return set(fallback)

async def admin_login(payload: LoginRequest):
    u = payload.username.strip().lower()
    p = payload.password.strip()

    # 1-akount: Qabul Bo'limi (login: qabul, parol: 12345 yoki 123)
    if u in ["qabul", "reception"] and p in _get_allowed_passwords(["12345", "123", "qabul", "@WSX1qaz"]):
        return {
            "success": True,
            "token": "cerebro_qabul_token_12345",
            "user": {
                "username": "qabul",
                "role": "qabul",
                "role_title": "Qabul Bo'limi"
            }
        }

    # 2-akount: Admin Panel (login: admin, root, administrator, bosh_admin, cerebro)
    if u in ["admin", "administrator", "root", "bosh_admin", "cerebro", "shifokor_admin"] and p in _get_allowed_passwords(["123", "12345", "321", "admin", "root", "@wsx1qaz", "@WSX1qaz"]):
        return {
            "success": True,
            "token": "cerebro_admin_token_123",
            "user": {
                "username": "admin",
                "role": "admin",
                "role_title": "Bosh Administrator"
            }
        }

    # 3-akount: Shifokorlar (Shaxsiy kabinetlar)
    # Dr. Umarbek (1-xona)
    if u in ["umarbek", "dr_umarbek", "1-xona", "xona1", "shifokor1"] and p in _get_allowed_passwords(["123", "12345", "shifokor", "@WSX1qaz"]):
        return {
            "success": True,
            "token": "cerebro_doctor_token_1",
            "redirect_url": "/doctor",
            "doctor_id": 1,
            "user": {
                "username": u,
                "role": "doctor",
                "doctor_id": 1,
                "doctor_name": "Dr. Umarbek G'ulomov",
                "room_number": "1-xona",
                "role_title": "Dr. Umarbek G'ulomov (1-xona)"
            }
        }

    # Dr. Nilufar (2-xona)
    if u in ["nilufar", "dr_nilufar", "2-xona", "xona2", "shifokor2"] and p in _get_allowed_passwords(["123", "12345", "shifokor", "@WSX1qaz"]):
        return {
            "success": True,
            "token": "cerebro_doctor_token_2",
            "redirect_url": "/doctor",
            "doctor_id": 2,
            "user": {
                "username": u,
                "role": "doctor",
                "doctor_id": 2,
                "doctor_name": "Dr. Nilufar Karimova",
                "room_number": "2-xona",
                "role_title": "Dr. Nilufar Karimova (2-xona)"
            }
        }

    # Dr. Jasur (3-xona)
    if u in ["jasur", "dr_jasur", "3-xona", "xona3", "shifokor3"] and p in _get_allowed_passwords(["123", "12345", "shifokor", "@WSX1qaz"]):
        return {
            "success": True,
            "token": "cerebro_doctor_token_3",
            "redirect_url": "/doctor",
            "doctor_id": 3,
            "user": {
                "username": u,
                "role": "doctor",
                "doctor_id": 3,
                "doctor_name": "Dr. Jasur Rahmonov",
                "room_number": "3-xona",
                "role_title": "Dr. Jasur Rahmonov (3-xona)"
            }
        }

    # Umumiy Shifokor logini (redirects to /doctor)
    if u in ["shifokor", "doctor"] and p in _get_allowed_passwords(["123", "12345", "shifokor", "@WSX1qaz"]):
        return {
            "success": True,
            "token": "cerebro_doctor_token_123",
            "redirect_url": "/doctor",
            "user": {
                "username": u,
                "role": "doctor",
                "role_title": "Shifokor"
            }
        }

    raise HTTPException(
        status_code=401,
        detail="Noto'g'ri login yoki parol! (Qabul: qabul/12345, Admin: admin/123, Shifokor: shifokor/123 yoki umarbek/123)"
    )

class DoctorCabinetLogin(BaseModel):
    doctor_id: int
    password: str

@router.post("/doctor-login")
async def doctor_cabinet_login(payload: DoctorCabinetLogin, db: AsyncSession = Depends(get_db)):
    doc = await db.get(Doctor, payload.doctor_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Shifokor topilmadi")
    p = payload.password.strip()
    if p not in ["123", "12345", "shifokor", "@WSX1qaz", f"123{doc.id}", f"{doc.id}123"]:
        raise HTTPException(status_code=401, detail="Parol noto'g'ri! Standart parol: 123")
    return {
        "success": True,
        "token": f"doctor_{doc.id}_token_{doc.room_number}",
        "doctor": {
            "id": doc.id,
            "full_name": doc.full_name,
            "room_number": doc.room_number,
            "specialty": doc.specialty,
            "avg_consultation_minutes": doc.avg_consultation_minutes
        }
    }

# 2. Get All Queues and Statistics (Supports Calendar Date Filter & Lifetime Archive)
@router.get("/queues")
async def get_all_queues(
    date_filter: Optional[str] = None,
    doctor_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(QueueItem)

    # 1. Date Filtering
    now_date = datetime.now().date()
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
    active_filter_label = f"Bugun ({now_date})"

    if date_filter == "all":
        active_filter_label = "Barcha Davr (Arxiv)"
    elif date_filter:
        try:
            target_date = datetime.strptime(date_filter, "%Y-%m-%d").date()
            d_start = datetime.combine(target_date, datetime.min.time())
            d_end = datetime.combine(target_date, datetime.max.time())
            if target_date == now_date:
                # Bugungi kun tanlanganda: bugungi barcha yozuvlar + hozir aktiv turganlar
                stmt = stmt.where(
                    or_(
                        and_(QueueItem.created_at >= d_start, QueueItem.created_at <= d_end),
                        QueueItem.booking_date == target_date,
                        QueueItem.status.in_(["waiting", "called", "in_progress"])
                    )
                )
                active_filter_label = f"Bugun ({target_date})"
            else:
                # O'tmishdagi yoki boshqa kun: o'sha kungi barcha yozuvlar (arxiv va hisobot)
                stmt = stmt.where(
                    or_(
                        and_(QueueItem.created_at >= d_start, QueueItem.created_at <= d_end),
                        QueueItem.booking_date == target_date
                    )
                )
                active_filter_label = str(target_date)
        except Exception:
            stmt = stmt.where(
                or_(
                    QueueItem.created_at >= today_start,
                    QueueItem.booking_date == now_date,
                    QueueItem.status.in_(["waiting", "called", "in_progress"])
                )
            )
            active_filter_label = f"Bugun ({now_date})"
    else:
        # Default (filtrlarsiz yoki bo'sh kelganda): bugungi barcha yozuvlar + hozir aktiv turganlar
        stmt = stmt.where(
            or_(
                QueueItem.created_at >= today_start,
                QueueItem.booking_date == now_date,
                QueueItem.status.in_(["waiting", "called", "in_progress"])
            )
        )
        active_filter_label = f"Bugun ({now_date})"

    if doctor_id:
        stmt = stmt.where(QueueItem.doctor_id == doctor_id)

    stmt = stmt.order_by(QueueItem.created_at.desc(), QueueItem.daily_number.desc())
    res = await db.execute(stmt)
    items = res.scalars().all()

    # Get doctors map
    doc_res = await db.execute(select(Doctor))
    doctors = {d.id: d for d in doc_res.scalars().all()}

    output = []
    total_revenue = 0.0
    online_count = 0
    live_count = 0
    stats = {
        "waiting": 0,
        "serving": 0,
        "completed": 0,
        "cancelled": 0,
        "total": len(items),
        "total_revenue": 0.0,
        "online_count": 0,
        "live_count": 0,
        "active_filter": active_filter_label
    }

    for it in items:
        doc = doctors.get(it.doctor_id)
        if it.status == "waiting":
            stats["waiting"] += 1
        elif it.status in ["called", "in_progress"]:
            stats["serving"] += 1
        elif it.status == "completed":
            stats["completed"] += 1
        elif it.status == "cancelled":
            stats["cancelled"] += 1

        if it.source == "reception":
            live_count += 1
        else:
            online_count += 1

        amt = float(it.payment_amount or 0.0)
        p_status = it.payment_status or ("paid" if amt > 0 else "unpaid")
        if p_status == "paid":
            total_revenue += amt

        t_code = it.ticket_code or (f"J-{it.daily_number}" if it.source == "reception" else f"O-{it.daily_number}")
        output.append({
            "id": it.id,
            "daily_number": it.daily_number,
            "ticket_code": t_code,
            "queue_number": t_code,
            "patient_name": it.patient_name,
            "patient_phone": it.patient_phone or "",
            "doctor_id": it.doctor_id,
            "doctor_name": doc.full_name if doc else "Shifokor",
            "room_number": doc.room_number if doc else "1-xona",
            "source": it.source,
            "status": it.status,
            "call_count": it.call_count or 0,
            "payment_amount": amt,
            "payment_status": p_status,
            "preferred_time": it.preferred_time,
            "is_scheduled": it.is_scheduled,
            "booking_date": str(it.booking_date) if it.booking_date else None,
            "date_full": it.created_at.strftime("%Y-%m-%d %H:%M") if it.created_at else None,
            "created_at": it.created_at.strftime("%H:%M:%S") if it.created_at else None,
            "called_at": it.called_at.strftime("%H:%M:%S") if it.called_at else None,
            "finished_at": it.finished_at.strftime("%H:%M:%S") if it.finished_at else None,
        })

    stats["total_revenue"] = total_revenue
    stats["online_count"] = online_count
    stats["live_count"] = live_count

    return {
        "success": True,
        "stats": stats,
        "queues": output
    }

# 3. Reception Quick Add Queue (Qabul bo'limidan faqat kasalxonaga kelganlarga jonli navbat beriladi)
@router.post("/queues/quick-add")
async def admin_quick_add(payload: AdminQuickQueue, db: AsyncSession = Depends(get_db)):
    doc = None
    if payload.doctor_id:
        doc = await db.get(Doctor, payload.doctor_id)
    if not doc:
        # Default to first active doctor
        doc_res = await db.execute(select(Doctor).where(Doctor.status == "active").order_by(Doctor.id.asc()))
        doc = doc_res.scalars().first()
        if not doc:
            raise HTTPException(status_code=404, detail="Faol shifokor topilmadi")

    next_num, ticket_code = await QueueEngine.get_next_daily_number(db, source="reception")
    today = datetime.now().date()

    amt = float(payload.payment_amount or 0.0)
    p_status = "paid" if amt > 0 else (payload.payment_status or "unpaid")

    new_item = QueueItem(
        daily_number=next_num,
        ticket_code=ticket_code,
        patient_name=payload.patient_name.strip(),
        patient_phone=(payload.patient_phone or "").strip(),
        doctor_id=doc.id,
        source="reception",  # Qabul bo'limi kasalxonaga kelgan bemorlarga faqat jonli navbat beradi
        status="waiting",
        payment_amount=amt,
        payment_status=p_status,
        booking_date=today,
        created_at=datetime.now()
    )
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)

    await QueueEngine.broadcast_queue_sync(doc.id, db)
    return {
        "success": True,
        "item_id": new_item.id,
        "daily_number": new_item.daily_number,
        "ticket_code": new_item.ticket_code,
        "queue_number": new_item.ticket_code,
        "ticket": {
            "id": new_item.id,
            "daily_number": new_item.daily_number,
            "ticket_code": new_item.ticket_code,
            "queue_number": new_item.ticket_code,
            "patient_name": new_item.patient_name,
            "patient_phone": new_item.patient_phone,
            "doctor_name": doc.full_name,
            "room_number": doc.room_number,
            "source": "reception",
            "payment_amount": amt,
            "payment_status": p_status,
            "created_at": new_item.created_at.strftime("%H:%M:%S")
        }
    }

@router.post("/queues/{queue_id}/payment")
async def update_queue_payment(queue_id: int, payload: PaymentUpdate, db: AsyncSession = Depends(get_db)):
    item = await db.get(QueueItem, queue_id)
    if not item:
        raise HTTPException(status_code=404, detail="Navbat topilmadi")
    item.payment_amount = float(payload.amount)
    item.payment_status = payload.status
    await db.commit()
    await db.refresh(item)
    await QueueEngine.broadcast_queue_sync(item.doctor_id, db)
    return {"success": True, "queue_id": item.id, "payment_amount": item.payment_amount, "payment_status": item.payment_status}

@router.delete("/queues/{queue_id}")
async def admin_delete_queue(queue_id: int, db: AsyncSession = Depends(get_db)):
    """Qabul bo'limi va Admin paneldan adashib olingan navbatni o'chirib tashlash"""
    item = await db.get(QueueItem, queue_id)
    if not item:
        raise HTTPException(status_code=404, detail="Navbat topilmadi")
    doc_id = item.doctor_id
    await db.delete(item)
    await db.commit()
    await QueueEngine.broadcast_queue_sync(doc_id, db)
    return {"success": True, "message": "Navbat bazadan o'chirildi"}

# 4. Doctors CRUD
@router.post("/doctors")
async def add_doctor(payload: DoctorCreateUpdate, db: AsyncSession = Depends(get_db)):
    doc = Doctor(
        full_name=payload.full_name.strip(),
        specialty=payload.specialty.strip(),
        room_number=payload.room_number.strip(),
        avg_consultation_minutes=payload.avg_consultation_minutes,
        status=payload.status
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return {"success": True, "doctor": doc}

@router.put("/doctors/{doc_id}")
async def update_doctor(doc_id: int, payload: DoctorCreateUpdate, db: AsyncSession = Depends(get_db)):
    doc = await db.get(Doctor, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Shifokor topilmadi")
    doc.full_name = payload.full_name.strip()
    doc.specialty = payload.specialty.strip()
    doc.room_number = payload.room_number.strip()
    doc.avg_consultation_minutes = payload.avg_consultation_minutes
    doc.status = payload.status
    await db.commit()
    return {"success": True, "doctor": doc}

@router.delete("/doctors/{doc_id}")
async def delete_doctor(doc_id: int, db: AsyncSession = Depends(get_db)):
    doc = await db.get(Doctor, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Shifokor topilmadi")
    await db.delete(doc)
    await db.commit()
    return {"success": True}

# 5. Services CRUD
@router.post("/services")
async def add_service(payload: ServiceCreateUpdate, db: AsyncSession = Depends(get_db)):
    svc = Service(
        category=payload.category.strip(),
        name=payload.name.strip(),
        description=payload.description.strip(),
        price=payload.price,
        image_url=payload.image_url.strip()
    )
    db.add(svc)
    await db.commit()
    await db.refresh(svc)
    return {"success": True, "service": svc}

@router.put("/services/{svc_id}")
async def update_service(svc_id: int, payload: ServiceCreateUpdate, db: AsyncSession = Depends(get_db)):
    svc = await db.get(Service, svc_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Xizmat topilmadi")
    svc.category = payload.category.strip()
    svc.name = payload.name.strip()
    svc.description = payload.description.strip()
    svc.price = payload.price
    svc.image_url = payload.image_url.strip()
    await db.commit()
    return {"success": True, "service": svc}

@router.delete("/services/{svc_id}")
async def delete_service(svc_id: int, db: AsyncSession = Depends(get_db)):
    svc = await db.get(Service, svc_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Xizmat topilmadi")
    await db.delete(svc)
    await db.commit()
    return {"success": True}

# 6. Clinic Info (Get & Update)
@router.get("/clinic")
async def get_clinic_info(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(ClinicInfo))
    clinic = res.scalars().first()
    return {
        "name": clinic.name if clinic else "CEREBRO MED UMARBEK XK",
        "license_number": clinic.license_number if clinic else "152480",
        "reestr_number": clinic.reestr_number if clinic else "1004144",
        "stir": clinic.stir if clinic else "309536124",
        "phone_primary": clinic.phone_primary if clinic else "+998755600303",
        "address": clinic.address if clinic else "Qashqadaryo viloyati, Yakkabog‘ tumani, Mustaqillik shoh ko‘chasi, 45-uy",
        "issuing_authority": clinic.issuing_authority if clinic else "O'zbekiston Respublikasi Sog'liqni Saqlash Vazirligi",
        "queue_start_time": clinic.queue_start_time if clinic and clinic.queue_start_time else "08:00",
        "queue_end_time": clinic.queue_end_time if clinic and clinic.queue_end_time else "16:00",
        "sunday_closed": clinic.sunday_closed if (clinic and clinic.sunday_closed is not None) else True
    }

@router.put("/clinic")
async def update_clinic_info(payload: ClinicUpdate, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(ClinicInfo))
    clinic = res.scalars().first()
    if not clinic:
        clinic = ClinicInfo()
        db.add(clinic)

    clinic.name = payload.name.strip()
    clinic.license_number = payload.license_number.strip()
    clinic.reestr_number = payload.reestr_number.strip()
    clinic.stir = payload.stir.strip()
    clinic.phone_primary = payload.phone_primary.strip()
    clinic.address = payload.address.strip()
    clinic.issuing_authority = payload.issuing_authority.strip()
    if payload.queue_start_time:
        clinic.queue_start_time = payload.queue_start_time.strip()
    if payload.queue_end_time:
        clinic.queue_end_time = payload.queue_end_time.strip()
    if payload.sunday_closed is not None:
        clinic.sunday_closed = payload.sunday_closed
    await db.commit()
    await db.refresh(clinic)

    # Broadcast updated schedule to all connected live widgets and dashboards
    try:
        await ws_manager.broadcast({
            "event": "CLINIC_CONFIG_UPDATED",
            "data": {
                "queue_start_time": clinic.queue_start_time,
                "queue_end_time": clinic.queue_end_time,
                "sunday_closed": clinic.sunday_closed
            }
        })
    except Exception:
        pass

    return {"success": True, "clinic": clinic}

class ResetDailyRequest(BaseModel):
    clear_all_active: Optional[bool] = False

# 7. 00:00 Daily Reset Endpoint
@router.post("/queues/reset-daily")
async def reset_daily_queues(payload: Optional[ResetDailyRequest] = None, db: AsyncSession = Depends(get_db)):
    """
    00:00 da yoki admin buyrug'i bilan navbatlarni tozalash va yangi kunni 1 dan boshlash.
    """
    clear_all = payload.clear_all_active if payload else False
    result = await QueueEngine.clean_expired_daily_queues(db, include_all_active=clear_all)
    return result


# 8. Analitika & Grafik Hisobotlar (BI Dashboard API)
@router.get("/analytics")
async def get_analytics(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Oylar kesimida daromadlar solishtirmasi, tanlangan oy haftalari dinamikasi,
    hafta kunlari kesimida bemorlar oqimi, fasllar bo'yicha kasallik tarqalishi
    va shifokorlar samaradorligi hisoboti.
    """
    now = datetime.now()
    target_year = year if year else now.year
    target_month = month if (month and 1 <= month <= 12) else now.month

    # Get all non-cancelled queue items
    stmt = select(QueueItem).where(QueueItem.status != "cancelled")
    res = await db.execute(stmt)
    all_items = res.scalars().all()

    # Get doctors
    doc_res = await db.execute(select(Doctor))
    doctors = {d.id: d for d in doc_res.scalars().all()}

    month_names = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"]
    dow_names = ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"]
    week_labels = ["1-Hafta (1-7)", "2-Hafta (8-14)", "3-Hafta (15-21)", "4-Hafta (22-28)", "5-Hafta (29-31)"]
    season_names = ["Bahor (Mart-May)", "Yoz (Iyun-Avg)", "Kuz (Sent-Noy)", "Qish (Dek-Fev)"]

    monthly_patients = [0] * 12
    monthly_revenue = [0.0] * 12

    weekly_patients = [0] * 5
    weekly_revenue = [0.0] * 5

    dow_patients = [0] * 7
    dow_revenue = [0.0] * 7

    season_patients = [0] * 4
    season_revenue = [0.0] * 4

    sources_count = {"reception": 0, "web": 0, "telegram": 0}

    doc_stats = {
        d_id: {
            "id": d_id,
            "name": d.full_name,
            "room": d.room_number,
            "specialty": d.specialty,
            "patients": 0,
            "revenue": 0.0,
            "month_patients": 0,
            "month_revenue": 0.0
        }
        for d_id, d in doctors.items()
    }

    available_years = set([now.year])
    total_year_patients = 0
    total_year_revenue = 0.0
    total_month_patients = 0
    total_month_revenue = 0.0

    for it in all_items:
        # Determine datetime
        dt = it.created_at
        if not dt and it.booking_date:
            dt = datetime.combine(it.booking_date, datetime.min.time())
        if not dt:
            continue

        available_years.add(dt.year)

        amt = float(it.payment_amount or 0.0)
        is_paid = (it.payment_status == "paid" or amt > 0)
        rev = amt if is_paid else 0.0

        # Target year analysis
        if dt.year == target_year:
            dow = dt.weekday()
            dow_patients[dow] += 1
            dow_revenue[dow] += rev

            total_year_patients += 1
            total_year_revenue += rev

            # Month index (0-11)
            m_idx = dt.month - 1
            monthly_patients[m_idx] += 1
            monthly_revenue[m_idx] += rev

            # Season index: Bahor=3,4,5 (0); Yoz=6,7,8 (1); Kuz=9,10,11 (2); Qish=12,1,2 (3)
            if dt.month in [3, 4, 5]:
                s_idx = 0
            elif dt.month in [6, 7, 8]:
                s_idx = 1
            elif dt.month in [9, 10, 11]:
                s_idx = 2
            else:
                s_idx = 3
            season_patients[s_idx] += 1
            season_revenue[s_idx] += rev

            # Sources
            src = it.source or "reception"
            if src in sources_count:
                sources_count[src] += 1
            else:
                sources_count["reception"] += 1

            # Doctor stats for year
            if it.doctor_id in doc_stats:
                doc_stats[it.doctor_id]["patients"] += 1
                doc_stats[it.doctor_id]["revenue"] += rev

            # Selected month data
            if dt.month == target_month:
                total_month_patients += 1
                total_month_revenue += rev

                day = dt.day
                if day <= 7:
                    w_idx = 0
                elif day <= 14:
                    w_idx = 1
                elif day <= 21:
                    w_idx = 2
                elif day <= 28:
                    w_idx = 3
                else:
                    w_idx = 4
                weekly_patients[w_idx] += 1
                weekly_revenue[w_idx] += rev

                if it.doctor_id in doc_stats:
                    doc_stats[it.doctor_id]["month_patients"] += 1
                    doc_stats[it.doctor_id]["month_revenue"] += rev

    # Calculate max indices
    dow_max_idx = dow_patients.index(max(dow_patients)) if any(dow_patients) else 0
    season_max_idx = season_patients.index(max(season_patients)) if any(season_patients) else 0
    week_max_idx = weekly_patients.index(max(weekly_patients)) if any(weekly_patients) else 0
    month_max_idx = monthly_patients.index(max(monthly_patients)) if any(monthly_patients) else 0

    avg_month_bill = (total_month_revenue / total_month_patients) if total_month_patients > 0 else 0.0
    avg_year_bill = (total_year_revenue / total_year_patients) if total_year_patients > 0 else 0.0

    # Doctor list sorted by patient count
    doctors_list = list(doc_stats.values())
    for d in doctors_list:
        d["share_percent"] = round((d["patients"] / total_year_patients * 100), 1) if total_year_patients > 0 else 0
        d["month_share_percent"] = round((d["month_patients"] / total_month_patients * 100), 1) if total_month_patients > 0 else 0

    doctors_list.sort(key=lambda x: x["patients"], reverse=True)

    # Seasonal percentages
    season_percentages = [
        round((p / total_year_patients * 100), 1) if total_year_patients > 0 else 0
        for p in season_patients
    ]

    # Clinical & Business Insights in Uzbek
    insights = []
    
    # 1. Season insight
    season_highest = season_names[season_max_idx].split()[0]
    season_pct = season_percentages[season_max_idx] if season_percentages else 0
    insights.append({
        "type": "season",
        "icon": "🍁",
        "title": f"Mavsumiy Kasalliklar Eng Ko'p: {season_highest} faslida",
        "desc": f"{season_highest} faslida jami bemorlarning {season_pct}% qismi ({season_patients[season_max_idx]} nafar) murojaat qilgan. Nevrologik va qon-tomir zo'riqishlari aynan shu faslda avj oladi."
    })

    # 2. Day of week insight
    busiest_day_name = dow_names[dow_max_idx]
    dow_pct = round((dow_patients[dow_max_idx] / total_year_patients * 100), 1) if total_year_patients > 0 else 0
    insights.append({
        "type": "day",
        "icon": "📅",
        "title": f"Haftaning Eng Gavjum Kuni: {busiest_day_name}",
        "desc": f"Bemorlar oqimining {dow_pct}% qismi ({dow_patients[dow_max_idx]} kishi) aynan {busiest_day_name} kuniga to'g'ri kelmoqda. Qabulxona va shifokorlar yuklamasi shu kuni maksimal darajada."
    })

    # 3. Weekly breakdown in selected month
    busiest_week_label = week_labels[week_max_idx]
    insights.append({
        "type": "week",
        "icon": "📊",
        "title": f"{month_names[target_month - 1]} oyida: {busiest_week_label} eng faol hafta",
        "desc": f"Tanlangan {month_names[target_month - 1]} oyida eng ko'p bemor {busiest_week_label}da ({weekly_patients[week_max_idx]} kishi) qabul qilingan va {int(weekly_revenue[week_max_idx]):,} so'm tushum bo'lgan."
    })

    # 4. Revenue & Monthly comparison
    busiest_month_name = month_names[month_max_idx]
    insights.append({
        "type": "revenue",
        "icon": "💰",
        "title": f"Eng Yuqori Daromad: {busiest_month_name} oyida",
        "desc": f"{target_year}-yilda eng yuqori daromad {busiest_month_name} oyida ({int(monthly_revenue[month_max_idx]):,} so'm, {monthly_patients[month_max_idx]} bemor) qayd etilgan."
    })

    # 5. Doctor leader
    if doctors_list:
        top_doc = doctors_list[0]
        insights.append({
            "type": "doctor",
            "icon": "👨‍⚕️",
            "title": f"Yetakchi Shifokor: {top_doc['name']}",
            "desc": f"{top_doc['name']} ({top_doc['room']}) {target_year}-yilda {top_doc['patients']} nafar bemor qabul qilgan ({top_doc['share_percent']}% ulush) va {int(top_doc['revenue']):,} so'm tushum keltirgan."
        })

    return {
        "success": True,
        "filter": {
            "year": target_year,
            "month": target_month,
            "month_name": month_names[target_month - 1],
            "available_years": sorted(list(available_years)),
            "months_list": [{"number": i + 1, "name": name} for i, name in enumerate(month_names)]
        },
        "kpis": {
            "total_year_patients": total_year_patients,
            "total_year_revenue": total_year_revenue,
            "month_patients": total_month_patients,
            "month_revenue": total_month_revenue,
            "avg_month_bill": round(avg_month_bill, 0),
            "avg_year_bill": round(avg_year_bill, 0),
            "busiest_day": busiest_day_name,
            "busiest_season": season_highest,
            "busiest_week": busiest_week_label
        },
        "monthly": {
            "labels": month_names,
            "patients": monthly_patients,
            "revenue": monthly_revenue
        },
        "weekly": {
            "month_name": month_names[target_month - 1],
            "labels": week_labels,
            "patients": weekly_patients,
            "revenue": weekly_revenue
        },
        "day_of_week": {
            "labels": dow_names,
            "patients": dow_patients,
            "revenue": dow_revenue
        },
        "seasonal": {
            "labels": season_names,
            "patients": season_patients,
            "revenue": season_revenue,
            "percentages": season_percentages
        },
        "doctors": doctors_list,
        "sources": {
            "labels": ["Qabulxona (Jonli)", "Veb-sayt Onlayn", "Telegram Bot"],
            "counts": [sources_count["reception"], sources_count["web"], sources_count["telegram"]]
        },
        "insights": insights
    }


# 8. Analitika & Grafik Hisobotlar (BI Dashboard API)
@router.get("/analytics")
async def get_analytics(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Oylar kesimida daromadlar solishtirmasi, tanlangan oy haftalari dinamikasi,
    hafta kunlari kesimida bemorlar oqimi, fasllar bo'yicha kasallik tarqalishi
    va shifokorlar samaradorligi hisoboti.
    """
    now = datetime.now()
    target_year = year if year else now.year
    target_month = month if (month and 1 <= month <= 12) else now.month

    # Get all non-cancelled queue items
    stmt = select(QueueItem).where(QueueItem.status != "cancelled")
    res = await db.execute(stmt)
    all_items = res.scalars().all()

    # Get doctors
    doc_res = await db.execute(select(Doctor))
    doctors = {d.id: d for d in doc_res.scalars().all()}

    month_names = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"]
    dow_names = ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"]
    week_labels = ["1-Hafta (1-7)", "2-Hafta (8-14)", "3-Hafta (15-21)", "4-Hafta (22-28)", "5-Hafta (29-31)"]
    season_names = ["Bahor (Mart-May)", "Yoz (Iyun-Avg)", "Kuz (Sent-Noy)", "Qish (Dek-Fev)"]

    monthly_patients = [0] * 12
    monthly_revenue = [0.0] * 12

    weekly_patients = [0] * 5
    weekly_revenue = [0.0] * 5

    dow_patients = [0] * 7
    dow_revenue = [0.0] * 7

    season_patients = [0] * 4
    season_revenue = [0.0] * 4

    sources_count = {"reception": 0, "web": 0, "telegram": 0}

    doc_stats = {
        d_id: {
            "id": d_id,
            "name": d.full_name,
            "room": d.room_number,
            "specialty": d.specialty,
            "patients": 0,
            "revenue": 0.0,
            "month_patients": 0,
            "month_revenue": 0.0
        }
        for d_id, d in doctors.items()
    }

    available_years = set([now.year])
    total_year_patients = 0
    total_year_revenue = 0.0
    total_month_patients = 0
    total_month_revenue = 0.0

    for it in all_items:
        # Determine datetime
        dt = it.created_at
        if not dt and it.booking_date:
            dt = datetime.combine(it.booking_date, datetime.min.time())
        if not dt:
            continue

        available_years.add(dt.year)

        amt = float(it.payment_amount or 0.0)
        is_paid = (it.payment_status == "paid" or amt > 0)
        rev = amt if is_paid else 0.0

        # Target year analysis
        if dt.year == target_year:
            dow = dt.weekday()
            dow_patients[dow] += 1
            dow_revenue[dow] += rev

            total_year_patients += 1
            total_year_revenue += rev

            # Month index (0-11)
            m_idx = dt.month - 1
            monthly_patients[m_idx] += 1
            monthly_revenue[m_idx] += rev

            # Season index: Bahor=3,4,5 (0); Yoz=6,7,8 (1); Kuz=9,10,11 (2); Qish=12,1,2 (3)
            if dt.month in [3, 4, 5]:
                s_idx = 0
            elif dt.month in [6, 7, 8]:
                s_idx = 1
            elif dt.month in [9, 10, 11]:
                s_idx = 2
            else:
                s_idx = 3
            season_patients[s_idx] += 1
            season_revenue[s_idx] += rev

            # Sources
            src = it.source or "reception"
            if src in sources_count:
                sources_count[src] += 1
            else:
                sources_count["reception"] += 1

            # Doctor stats for year
            if it.doctor_id in doc_stats:
                doc_stats[it.doctor_id]["patients"] += 1
                doc_stats[it.doctor_id]["revenue"] += rev

            # Selected month data
            if dt.month == target_month:
                total_month_patients += 1
                total_month_revenue += rev

                day = dt.day
                if day <= 7:
                    w_idx = 0
                elif day <= 14:
                    w_idx = 1
                elif day <= 21:
                    w_idx = 2
                elif day <= 28:
                    w_idx = 3
                else:
                    w_idx = 4
                weekly_patients[w_idx] += 1
                weekly_revenue[w_idx] += rev

                if it.doctor_id in doc_stats:
                    doc_stats[it.doctor_id]["month_patients"] += 1
                    doc_stats[it.doctor_id]["month_revenue"] += rev

    # Calculate max indices
    dow_max_idx = dow_patients.index(max(dow_patients)) if any(dow_patients) else 0
    season_max_idx = season_patients.index(max(season_patients)) if any(season_patients) else 0
    week_max_idx = weekly_patients.index(max(weekly_patients)) if any(weekly_patients) else 0
    month_max_idx = monthly_patients.index(max(monthly_patients)) if any(monthly_patients) else 0

    avg_month_bill = (total_month_revenue / total_month_patients) if total_month_patients > 0 else 0.0
    avg_year_bill = (total_year_revenue / total_year_patients) if total_year_patients > 0 else 0.0

    # Doctor list sorted by patient count
    doctors_list = list(doc_stats.values())
    for d in doctors_list:
        d["share_percent"] = round((d["patients"] / total_year_patients * 100), 1) if total_year_patients > 0 else 0
        d["month_share_percent"] = round((d["month_patients"] / total_month_patients * 100), 1) if total_month_patients > 0 else 0

    doctors_list.sort(key=lambda x: x["patients"], reverse=True)

    # Seasonal percentages
    season_percentages = [
        round((p / total_year_patients * 100), 1) if total_year_patients > 0 else 0
        for p in season_patients
    ]

    # Clinical & Business Insights in Uzbek
    insights = []
    
    # 1. Season insight
    season_highest = season_names[season_max_idx].split()[0]
    season_pct = season_percentages[season_max_idx] if season_percentages else 0
    insights.append({
        "type": "season",
        "icon": "🍁",
        "title": f"Mavsumiy Kasalliklar Eng Ko'p: {season_highest} faslida",
        "desc": f"{season_highest} faslida jami bemorlarning {season_pct}% qismi ({season_patients[season_max_idx]} nafar) murojaat qilgan. Nevrologik va qon-tomir zo'riqishlari aynan shu faslda avj oladi."
    })

    # 2. Day of week insight
    busiest_day_name = dow_names[dow_max_idx]
    dow_pct = round((dow_patients[dow_max_idx] / total_year_patients * 100), 1) if total_year_patients > 0 else 0
    insights.append({
        "type": "day",
        "icon": "📅",
        "title": f"Haftaning Eng Gavjum Kuni: {busiest_day_name}",
        "desc": f"Bemorlar oqimining {dow_pct}% qismi ({dow_patients[dow_max_idx]} kishi) aynan {busiest_day_name} kuniga to'g'ri kelmoqda. Qabulxona va shifokorlar yuklamasi shu kuni maksimal darajada."
    })

    # 3. Weekly breakdown in selected month
    busiest_week_label = week_labels[week_max_idx]
    insights.append({
        "type": "week",
        "icon": "📊",
        "title": f"{month_names[target_month - 1]} oyida: {busiest_week_label} eng faol hafta",
        "desc": f"Tanlangan {month_names[target_month - 1]} oyida eng ko'p bemor {busiest_week_label}da ({weekly_patients[week_max_idx]} kishi) qabul qilingan va {int(weekly_revenue[week_max_idx]):,} so'm tushum bo'lgan."
    })

    # 4. Revenue & Monthly comparison
    busiest_month_name = month_names[month_max_idx]
    insights.append({
        "type": "revenue",
        "icon": "💰",
        "title": f"Eng Yuqori Daromad: {busiest_month_name} oyida",
        "desc": f"{target_year}-yilda eng yuqori daromad {busiest_month_name} oyida ({int(monthly_revenue[month_max_idx]):,} so'm, {monthly_patients[month_max_idx]} bemor) qayd etilgan."
    })

    # 5. Doctor leader
    if doctors_list:
        top_doc = doctors_list[0]
        insights.append({
            "type": "doctor",
            "icon": "👨‍⚕️",
            "title": f"Yetakchi Shifokor: {top_doc['name']}",
            "desc": f"{top_doc['name']} ({top_doc['room']}) {target_year}-yilda {top_doc['patients']} nafar bemor qabul qilgan ({top_doc['share_percent']}% ulush) va {int(top_doc['revenue']):,} so'm tushum keltirgan."
        })

    return {
        "success": True,
        "filter": {
            "year": target_year,
            "month": target_month,
            "month_name": month_names[target_month - 1],
            "available_years": sorted(list(available_years)),
            "months_list": [{"number": i + 1, "name": name} for i, name in enumerate(month_names)]
        },
        "kpis": {
            "total_year_patients": total_year_patients,
            "total_year_revenue": total_year_revenue,
            "month_patients": total_month_patients,
            "month_revenue": total_month_revenue,
            "avg_month_bill": round(avg_month_bill, 0),
            "avg_year_bill": round(avg_year_bill, 0),
            "busiest_day": busiest_day_name,
            "busiest_season": season_highest,
            "busiest_week": busiest_week_label
        },
        "monthly": {
            "labels": month_names,
            "patients": monthly_patients,
            "revenue": monthly_revenue
        },
        "weekly": {
            "month_name": month_names[target_month - 1],
            "labels": week_labels,
            "patients": weekly_patients,
            "revenue": weekly_revenue
        },
        "day_of_week": {
            "labels": dow_names,
            "patients": dow_patients,
            "revenue": dow_revenue
        },
        "seasonal": {
            "labels": season_names,
            "patients": season_patients,
            "revenue": season_revenue,
            "percentages": season_percentages
        },
        "doctors": doctors_list,
        "sources": {
            "labels": ["Qabulxona (Jonli)", "Veb-sayt Onlayn", "Telegram Bot"],
            "counts": [sources_count["reception"], sources_count["web"], sources_count["telegram"]]
        },
        "insights": insights
    }
