import asyncio
import random
from datetime import datetime, date, timedelta
from backend.database import AsyncSessionLocal, init_db
from backend.models import QueueItem, Doctor
from sqlalchemy import select, func

NAMES_FIRST = ["Zafar", "Dilshod", "Alisher", "Nodir", "Jasur", "Otabek", "Sanjar", "Bobur", "Sherzod", "Akmal",
               "Malika", "Zilola", "Shahnoza", "Gulnora", "Nigora", "Madina", "Dilnoza", "Feruza", "Mohira", "Umida"]
NAMES_LAST = ["G'ulomov", "Karimov", "Rahimov", "Aliyev", "Tursunov", "Qodirov", "Rustamov", "Ismoilov", "Normatov", "Jalolov",
              "Yoqubov", "Bekmurodov", "Xolmatov", "Saydullayev", "Vohidov", "Ergashev", "Kenjayev", "Yusupov", "Mirzayev", "Sodiqov"]

DIAGNOSIS_TYPES = [
    ("Bosh miya qon aylanishi", 250000.0, 1),
    ("Migren va surunkali bosh og'rig'i", 150000.0, 1),
    ("EEG tahlili va diagnostika", 180000.0, 2),
    ("MRT tekshiruvi konsultatsiyasi", 200000.0, 2),
    ("Umurtqa va insult reabilitatsiyasi", 200000.0, 3),
    ("Neyroprotektor fizioterapiya", 120000.0, 3),
]

async def seed_historical():
    await init_db()
    async with AsyncSessionLocal() as session:
        # Check if historical data exists (before November 2026)
        stmt_check = select(func.count(QueueItem.id)).where(QueueItem.created_at < datetime(2026, 11, 1))
        res = await session.execute(stmt_check)
        existing_count = res.scalar() or 0
        if existing_count > 30:
            print(f"[INFO] Historical data already exists ({existing_count} records). Skipping.")
            return

        print(f"[SEED] Generating realistic historical data for 2026 across all seasons...")
        
        # We will generate records from Jan 5, 2026 to Oct 31, 2026
        # Season distributions:
        # Autumn (Sept, Oct) -> highest incidence (peak)
        # Spring (March, April, May) -> high incidence
        # Summer (June, July, August) -> moderate
        # Winter (Jan, Feb) -> moderate-high
        # Days of week: Monday and Friday peak
        
        start_date = date(2026, 1, 5)
        end_date = date(2026, 10, 31)
        cur = start_date

        total_added = 0
        while cur <= end_date:
            # Skip Sundays (dam olish kuni)
            if cur.weekday() == 6:
                cur += timedelta(days=1)
                continue

            # Day of week weight: Monday (0) is busiest, Friday (4) is busy, Saturday (5) lighter
            month = cur.month
            # Seasonal factor
            if month in [9, 10]:  # Kuz peak
                season_mult = 1.4
            elif month in [3, 4, 5]: # Bahor
                season_mult = 1.2
            elif month in [1, 2]: # Qish
                season_mult = 1.0
            else: # Yoz
                season_mult = 0.85

            day_weight = 1.3 if cur.weekday() in [0, 4] else (0.7 if cur.weekday() == 5 else 1.0)
            
            # Number of patients on this day: 1 to 4 patients typically
            daily_patients_count = int(round(random.uniform(1, 3) * season_mult * day_weight))
            daily_patients_count = max(1, min(5, daily_patients_count))

            for i in range(1, daily_patients_count + 1):
                p_name = f"{random.choice(NAMES_FIRST)} {random.choice(NAMES_LAST)}"
                diag, price, doc_id = random.choice(DIAGNOSIS_TYPES)
                src = random.choices(["reception", "web", "telegram"], weights=[0.55, 0.35, 0.10])[0]
                prefix = "J" if src == "reception" else "O"
                ticket_code = f"{prefix}-{i}"
                
                hour = random.randint(8, 15)
                minute = random.choice([0, 15, 20, 30, 40, 45])
                created_dt = datetime(cur.year, cur.month, cur.day, hour, minute)
                finished_dt = created_dt + timedelta(minutes=random.randint(10, 25))

                item = QueueItem(
                    daily_number=i,
                    ticket_code=ticket_code,
                    patient_name=p_name,
                    patient_phone=f"+99890{random.randint(1000000, 9999999)}",
                    doctor_id=doc_id,
                    source=src,
                    status="completed",
                    payment_amount=price,
                    payment_status="paid",
                    booking_date=cur,
                    created_at=created_dt,
                    called_at=created_dt + timedelta(minutes=5),
                    started_at=created_dt + timedelta(minutes=6),
                    finished_at=finished_dt
                )
                session.add(item)
                total_added += 1

            cur += timedelta(days=1)

        await session.commit()
        print(f"[SUCCESS] Successfully seeded {total_added} realistic historical records for 2026!")

if __name__ == "__main__":
    asyncio.run(seed_historical())

