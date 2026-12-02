import asyncio
from datetime import datetime, timedelta, date
from backend.database import AsyncSessionLocal, init_db
from backend.models import QueueItem
from backend.queue_engine import QueueEngine

async def run_test():
    await init_db()
    async with AsyncSessionLocal() as session:
        # Create a test item with yesterday's date
        yesterday = date.today() - timedelta(days=1)
        old_item = QueueItem(
            patient_name="Test Expired Patient",
            patient_phone="+998901112233",
            doctor_id=1,
            ticket_code="J-999",
            daily_number="J-999",
            status="waiting",
            source="reception",
            booking_date=yesterday,
            created_at=datetime.combine(yesterday, datetime.min.time())
        )
        session.add(old_item)
        await session.commit()
        await session.refresh(old_item)
        old_id = old_item.id
        print(f"[TEST] Created expired item with ID {old_id} for date {yesterday}")

        # Run midnight reset
        res = await QueueEngine.clean_expired_daily_queues(session)
        print(f"[TEST] clean_expired_daily_queues result: {res}")
        assert res["success"] is True
        assert res["cleaned_count"] >= 1

        # Check item is deleted
        check_item = await session.get(QueueItem, old_id)
        assert check_item is None, "Expired item was not deleted!"
        print("[PASS] Expired item successfully deleted by midnight reset logic!")

        # Verify new number generation for today
        next_num, ticket_code = await QueueEngine.get_next_daily_number(session, "reception")
        print(f"[TEST] Next daily ticket number: {next_num}, code: {ticket_code}")
        assert ticket_code.startswith("J-"), f"Unexpected ticket prefix: {ticket_code}"
        print("[PASS] Daily ticket number generation is intact and starts correctly!")

if __name__ == "__main__":
    asyncio.run(run_test())
