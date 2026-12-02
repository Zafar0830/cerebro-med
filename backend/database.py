from datetime import date
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select
from backend.config import settings
from backend.models import Base, ClinicInfo, Doctor, Service

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    future=True
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        from sqlalchemy import text
        try:
            await conn.execute(text("ALTER TABLE queues ADD COLUMN payment_amount FLOAT DEFAULT 0.0;"))
        except Exception:
            pass
        try:
            await conn.execute(text("ALTER TABLE queues ADD COLUMN payment_status VARCHAR(20) DEFAULT 'unpaid';"))
        except Exception:
            pass
        try:
            await conn.execute(text("ALTER TABLE queues ADD COLUMN ticket_code VARCHAR(20) DEFAULT '';"))
        except Exception:
            pass

    async with AsyncSessionLocal() as session:
        # 1. Seed Clinic Info
        res = await session.execute(select(ClinicInfo))
        clinic = res.scalars().first()
        if not clinic:
            clinic = ClinicInfo(
                name="CEREBRO MED UMARBEK XK",
                license_number="№ 152480",
                reestr_number="L-29082043",
                stir="310833334",
                license_date_start=date(2023, 10, 30),
                license_date_end=date(2028, 10, 30),
                issuing_authority="O‘zbekiston Respublikasi Sog‘liqni saqlash vazirligi",
                address="Qashqadaryo viloyati, Yakkabog‘ tumani, Jaychi MFY, Amir Temur ko‘chasi, 15-uy",
                phone_primary="+998 75 560 03 03"
            )
            session.add(clinic)

        # 2. Seed Doctors
        doc_res = await session.execute(select(Doctor))
        doctors = doc_res.scalars().all()
        if not doctors:
            default_doctors = [
                Doctor(
                    full_name="Dr. Umarbek G'ulomov",
                    specialty="Bosh shifokor - Nevrolog",
                    room_number="1-xona",
                    avg_consultation_minutes=10.0,
                    status="active"
                ),
                Doctor(
                    full_name="Dr. Nilufar Karimova",
                    specialty="MRT / EEG Diagnostika mutaxassisi",
                    room_number="2-xona",
                    avg_consultation_minutes=12.0,
                    status="active"
                ),
                Doctor(
                    full_name="Dr. Jasur Rahmonov",
                    specialty="Fizioterapevt - Reabilitolog",
                    room_number="3-xona",
                    avg_consultation_minutes=15.0,
                    status="active"
                )
            ]
            session.add_all(default_doctors)

        # 3. Seed Services
        svc_res = await session.execute(select(Service))
        services = svc_res.scalars().all()
        if not services:
            default_services = [
                Service(
                    category="Nevrologiya va Qon-tomir tizimi",
                    name="Bosh miya qon aylanishi va insult reabilitatsiyasi",
                    description="Bosh miya qon aylanishi yetishmovchiligi, insultdan keyingi erta reabilitatsiya, migren, surunkali bosh og'riqlari va uyqu buzilishlarini davolash.",
                    price=250000.0,
                    image_url="https://images.unsplash.com/photo-1559757175-5700dde675bc?auto=format&fit=crop&w=800&q=80"
                ),
                Service(
                    category="Apparat Diagnostikasi",
                    name="Bosh miya EEG (Elektroensefalografiya) tekshiruvi",
                    description="Bosh miya bioelektrik faolligini yuqori aniqlikdagi ko'p kanalli EEG apparatida chuqur tahlil qilish, epileptiform o'choqlarni aniqlash.",
                    price=180000.0,
                    image_url="https://images.unsplash.com/photo-1516549655169-df83a0774514?auto=format&fit=crop&w=800&q=80"
                ),
                Service(
                    category="Apparat Diagnostikasi",
                    name="Dopplerografiya va Exokardiografiya",
                    description="Bosh miya va bo'yin magistral tomirlarining rangli dupleks skanerlashi va yurak exokardiografik tahlili.",
                    price=160000.0,
                    image_url="https://images.unsplash.com/photo-1579684385127-1ef15d508118?auto=format&fit=crop&w=800&q=80"
                ),
                Service(
                    category="Muolaja va Intensiv Terapiya",
                    name="Statsionar tomir muolajalari va blokadalar",
                    description="Zamonaviy kunduzgi statsionarda neyroprotektor infuzion terapiya, paravertebral va terapevtik blokadalar, fizioterapevtik komplekslar.",
                    price=200000.0,
                    image_url="https://images.unsplash.com/photo-1622253692010-333f2da6031d?auto=format&fit=crop&w=800&q=80"
                )
            ]
            session.add_all(default_services)

        await session.commit()

