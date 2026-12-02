import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
import httpx
from datetime import datetime, timedelta
from backend.main import app
from backend.database import init_db

async def run():
    await init_db()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        print("=== TEST 1: Clinic hours set to 08:00 - 00:00 ===")
        r = await client.put("/api/admin/clinic", json={
            "name": "CEREBRO MED",
            "license_number": "№ 152480",
            "reestr_number": "L-29082043",
            "stir": "310833334",
            "phone_primary": "+998 75 560 03 03",
            "address": "Test address",
            "issuing_authority": "SSV",
            "queue_start_time": "08:00",
            "queue_end_time": "00:00",
            "sunday_closed": True
        })
        assert r.status_code == 200

        r = await client.get("/api/queue/slots/1")
        assert r.status_code == 200
        data = r.json()
        print("all_slots count:", len(data["all_slots"]))
        print("First 3 slots:", data["all_slots"][:3])
        print("Last 3 slots:", data["all_slots"][-3:])
        print("available_slots count:", len(data["available_slots"]))
        assert len(data["all_slots"]) == 48, f"Expected 48 slots, got {len(data['all_slots'])}"
        assert len(data["available_slots"]) > 0, "Expected available slots"

        # Web queue taking should succeed without bypass flag
        r = await client.post("/api/queue/take", json={
            "patient_name": "Kechki Bemor",
            "patient_phone": "+998901234567",
            "doctor_id": 1,
            "source": "web"
        })
        print("Queue take (web, 08:00-00:00):", r.status_code, r.json().get("ticket", {}).get("queue_number"))
        assert r.status_code == 200

        print("\n=== TEST 2: Clinic hours updated to 08:00 - 16:00 ===")
        r = await client.put("/api/admin/clinic", json={
            "name": "CEREBRO MED",
            "license_number": "№ 152480",
            "reestr_number": "L-29082043",
            "stir": "310833334",
            "phone_primary": "+998 75 560 03 03",
            "address": "Test address",
            "issuing_authority": "SSV",
            "queue_start_time": "08:00",
            "queue_end_time": "16:00",
            "sunday_closed": True
        })
        assert r.status_code == 200

        r = await client.get("/api/queue/slots/1")
        assert r.status_code == 200
        data = r.json()
        print("all_slots count for 08:00-16:00:", len(data["all_slots"]))
        assert len(data["all_slots"]) == 25, f"Expected 25 slots, got {len(data['all_slots'])}"

        # Current time is ~16:08, so after 16:00 it should be closed
        now_h = datetime.now().hour
        if now_h >= 16:
            r = await client.post("/api/queue/take", json={
                "patient_name": "Yopiq Payti Bemori",
                "patient_phone": "+998901234567",
                "doctor_id": 1,
                "source": "web"
            })
            print("Queue take (after 16:00):", r.status_code, r.json())
            assert r.status_code == 400
            assert "yopiq" in r.json()["detail"]

        print("\n=== TEST 3: Future date booking ===")
        # Pick tomorrow (or Monday if tomorrow is Sunday)
        tomorrow = datetime.now().date() + timedelta(days=1)
        if tomorrow.weekday() == 6:
            tomorrow += timedelta(days=1)
        tomorrow_str = tomorrow.isoformat()

        r = await client.get(f"/api/queue/slots/1?date={tomorrow_str}")
        assert r.status_code == 200
        data_tom = r.json()
        print(f"Slots for future date {tomorrow_str}:", len(data_tom["available_slots"]))
        assert len(data_tom["available_slots"]) == len(data_tom["all_slots"])

        print("\nALL DYNAMIC HOURS TESTS PASSED!")

if __name__ == "__main__":
    asyncio.run(run())
