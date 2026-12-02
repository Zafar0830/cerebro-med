import asyncio
from datetime import datetime
from backend.database import AsyncSessionLocal, init_db
from backend.models import QueueItem, Doctor
from sqlalchemy import select

async def test_analytics():
    await init_db()
    async with AsyncSessionLocal() as session:
        now = datetime.now()
        target_year = now.year
        target_month = now.month

        res = await session.execute(select(QueueItem))
        all_items = res.scalars().all()

        doc_res = await session.execute(select(Doctor))
        doctors = {d.id: d for d in doc_res.scalars().all()}

        # 1. Monthly data
        month_names = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"]
        monthly_patients = [0] * 12
        monthly_revenue = [0.0] * 12

        # 2. Day of week data (0 = Monday, 6 = Sunday)
        dow_names = ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"]
        dow_patients = [0] * 7
        dow_revenue = [0.0] * 7

        # 3. Weekly data for target_month
        weekly_patients = [0] * 5
        weekly_revenue = [0.0] * 5
        week_labels = ["1-Hafta (1-7)", "2-Hafta (8-14)", "3-Hafta (15-21)", "4-Hafta (22-28)", "5-Hafta (29-31)"]

        # 4. Seasonal data
        # Bahor (3,4,5), Yoz (6,7,8), Kuz (9,10,11), Qish (12,1,2)
        season_names = ["Bahor (Mart-May)", "Yoz (Iyun-Avg)", "Kuz (Sent-Noy)", "Qish (Dek-Fev)"]
        season_patients = [0] * 4
        season_revenue = [0.0] * 4

        # 5. Doctor stats
        doc_stats = {d_id: {"name": d.full_name, "room": d.room_number, "spec": d.specialty, "patients": 0, "revenue": 0.0} for d_id, d in doctors.items()}

        year_items_count = 0
        year_revenue_total = 0.0

        for it in all_items:
            if it.status == "cancelled":
                continue
            
            dt = it.created_at or datetime.combine(it.booking_date, datetime.min.time()) if it.booking_date else None
            if not dt:
                continue

            amt = float(it.payment_amount or 0.0)
            is_paid = (it.payment_status == "paid" or amt > 0)
            rev = amt if is_paid else 0.0

            # Day of week
            dow = dt.weekday()
            dow_patients[dow] += 1
            dow_revenue[dow] += rev

            if dt.year == target_year:
                year_items_count += 1
                year_revenue_total += rev

                # Month
                m_idx = dt.month - 1
                monthly_patients[m_idx] += 1
                monthly_revenue[m_idx] += rev

                # Season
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

                # If selected month, calculate week
                if dt.month == target_month:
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

                # Doctor
                if it.doctor_id in doc_stats:
                    doc_stats[it.doctor_id]["patients"] += 1
                    doc_stats[it.doctor_id]["revenue"] += rev

        print("Total Year Patients:", year_items_count)
        print("Total Year Revenue:", year_revenue_total)
        print("Monthly Patients:", monthly_patients)
        print("Monthly Revenue:", monthly_revenue)
        print("DOW Patients:", dow_patients)
        print("Season Patients:", season_patients)
        print("Doctor Stats:", doc_stats)

if __name__ == "__main__":
    asyncio.run(test_analytics())

