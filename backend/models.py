from datetime import datetime, date
from typing import Optional
from sqlalchemy import Integer, String, Float, Text, Date, DateTime, ForeignKey, BigInteger
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class ClinicInfo(Base):
    __tablename__ = "clinics_info"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), default="CEREBRO MED UMARBEK XK")
    license_number: Mapped[str] = mapped_column(String(50), default="№ 152480")
    reestr_number: Mapped[str] = mapped_column(String(50), default="L-29082043")
    stir: Mapped[str] = mapped_column(String(20), default="310833334")
    license_date_start: Mapped[date] = mapped_column(Date, default=date(2023, 10, 30))
    license_date_end: Mapped[date] = mapped_column(Date, default=date(2028, 10, 30))
    issuing_authority: Mapped[str] = mapped_column(String(150), default="O‘zbekiston Respublikasi Sog‘liqni saqlash vazirligi")
    address: Mapped[str] = mapped_column(Text, default="Qashqadaryo viloyati, Yakkabog‘ tumani, Jaychi MFY, Amir Temur ko‘chasi, 15-uy")
    phone_primary: Mapped[str] = mapped_column(String(20), default="+998 75 560 03 03")
    
    queue_start_time: Mapped[str] = mapped_column(String(10), default="08:00")
    queue_end_time: Mapped[str] = mapped_column(String(10), default="16:00")
    sunday_closed: Mapped[bool] = mapped_column(default=True)

class Doctor(Base):
    __tablename__ = "doctors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    specialty: Mapped[str] = mapped_column(String(100), nullable=False)
    room_number: Mapped[str] = mapped_column(String(20), nullable=False)
    avg_consultation_minutes: Mapped[float] = mapped_column(Float, default=10.0)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active, break, offline

    queues: Mapped[list["QueueItem"]] = relationship("QueueItem", back_populates="doctor")

class QueueItem(Base):
    __tablename__ = "queues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    daily_number: Mapped[int] = mapped_column(Integer, nullable=False)
    ticket_code: Mapped[str] = mapped_column(String(20), default="", nullable=True)
    patient_name: Mapped[str] = mapped_column(String(100), nullable=False)
    patient_phone: Mapped[Optional[str]] = mapped_column(String(20), default="", nullable=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.id"), nullable=False)
    source: Mapped[str] = mapped_column(String(20), default="web")  # web, telegram, reception
    status: Mapped[str] = mapped_column(String(20), default="waiting")  # waiting, called, in_progress, completed, cancelled
    telegram_chat_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    
    payment_amount: Mapped[float] = mapped_column(Float, default=0.0)
    payment_status: Mapped[str] = mapped_column(String(20), default="unpaid")  # unpaid, paid, free
    call_count: Mapped[int] = mapped_column(Integer, default=0)

    booking_date: Mapped[Optional[date]] = mapped_column(Date, default=date.today)
    preferred_time: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)  # e.g. "11:30"
    is_scheduled: Mapped[bool] = mapped_column(default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    called_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    doctor: Mapped["Doctor"] = relationship("Doctor", back_populates="queues")

class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # Nevrologiya, Diagnostika, Muolaja
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    image_url: Mapped[str] = mapped_column(Text, nullable=False)

