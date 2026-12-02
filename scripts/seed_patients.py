import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from datetime import datetime, date
from sqlalchemy import select, func
from backend.database import AsyncSessionLocal
from backend.models import QueueItem, Doctor

async def seed():
    async with AsyncSessionLocal() as session:
        # Get max daily number
        res_max = await session.execute(select(func.max(QueueItem.daily_number)))
        start_num = (res_max.scalar() or 50) + 1
        today = date.today()
        now = datetime.now()

        # Get active doctors
        doc_res = await session.execute(select(Doctor).where(Doctor.status == 'active').order_by(Doctor.id.asc()))
        docs = doc_res.scalars().all()
        doc1_id = docs[0].id if docs else 1

        # 10 Online Patients (source='web')
        online_patients = [
            ("Bobur Mirzayev", "+998901234567", 100000.0, "paid", "17:00"),
            ("Nilufar Qodirova", "+998912345678", 100000.0, "paid", "17:15"),
            ("Jasur Rahimov", "+998933456789", 0.0, "unpaid", None),
            ("Shahnoza Karimova", "+998944567890", 100000.0, "paid", None),
            ("Otabek Rustamov", "+998975678901", 100000.0, "paid", "17:30"),
            ("Malika Ismoilova", "+998996789012", 0.0, "unpaid", None),
            ("Farrux Toshpolatov", "+998907890123", 100000.0, "paid", None),
            ("Dilnoza Shukurova", "+998918901234", 100000.0, "paid", None),
            ("Sherzod Normatov", "+998939012345", 0.0, "unpaid", None),
            ("Mohira Jalolova", "+998940123456", 100000.0, "paid", None)
        ]

        # 10 Live Patients (source='reception')
        live_patients = [
            ("Abdulla Qodirov", "", 100000.0, "paid"),
            ("Gulchehra Yoqubova", "", 100000.0, "paid"),
            ("Elyor Bekmurodov", "", 0.0, "unpaid"),
            ("Zuhra Xolmatova", "", 100000.0, "paid"),
            ("Mansur Saydullayev", "", 100000.0, "paid"),
            ("Feruza Normurodova", "", 100000.0, "paid"),
            ("Alisher Vohidov", "", 0.0, "unpaid"),
            ("Zebo Ergasheva", "", 100000.0, "paid"),
            ("Rustam Jorayev", "", 100000.0, "paid"),
            ("Fotima Kenjayeva", "", 100000.0, "paid")
        ]

        curr_num = start_num
        new_items = []

        # Add 10 online patients
        for idx, (name, phone, amt, status, pref) in enumerate(online_patients, start=1):
            next_num, ticket_code = await QueueEngine.get_next_daily_number(session, source="web")
            item = QueueItem(
                daily_number=next_num,
                ticket_code=ticket_code,
                patient_name=name,
                patient_phone=phone,
                doctor_id=doc1_id,
                source="web",
                status="waiting",
                booking_date=today,
                preferred_time=pref,
                is_scheduled=bool(pref),
                payment_amount=amt,
                payment_status=status,
                created_at=now
            )
            session.add(item)
            await session.commit()
            new_items.append(item)

        # Add 10 live patients
        for name, phone, amt, status in live_patients:
            next_num, ticket_code = await QueueEngine.get_next_daily_number(session, source="reception")
            item = QueueItem(
                daily_number=next_num,
                ticket_code=ticket_code,
                patient_name=name,
                patient_phone=phone,
                doctor_id=doc1_id,
                source="reception",
                status="waiting",
                booking_date=today,
                preferred_time=None,
                is_scheduled=False,
                payment_amount=amt,
                payment_status=status,
                created_at=now
            )
            session.add(item)
            await session.commit()
            new_items.append(item)

        print(f"SUCCESS: Added {len(new_items)} patients ({len(online_patients)} online, {len(live_patients)} live).")

if __name__ == "__main__":
    asyncio.run(seed())
