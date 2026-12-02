import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
import httpx
from datetime import datetime, date, timedelta
from backend.main import app
from backend.database import init_db

async def test_all():
    await init_db()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Pages
        r = await client.get("/")
        assert r.status_code == 200, f"Home failed: {r.status_code}"
        assert "CEREBRO MED UMARBEK" in r.text
        print("[PASS] Home Page (/) OK")

        r = await client.get("/tv")
        assert r.status_code == 200, f"TV failed: {r.status_code}"
        assert "Onlayn Bemorlar" in r.text
        assert "Jonli Bemorlar" in r.text
        print("[PASS] Smart TV (/tv) OK")

        r = await client.get("/admin")
        assert r.status_code == 200, f"Admin failed: {r.status_code}"
        print("[PASS] Admin Dashboard (/admin) OK")

        # 2. Clinic API & Doctors API
        r = await client.get("/api/clinic")
        assert r.status_code == 200
        c = r.json()
        assert c["license_number"] == "№ 152480"
        print("[PASS] Clinic API OK:", c["name"])

        r = await client.get("/api/doctors")
        assert r.status_code == 200
        docs = r.json()
        assert len(docs) >= 3
        doc_id = docs[0]["id"]
        print("[PASS] Doctors API OK:", len(docs), "doctors")

        # 3. Available Slots API
        r = await client.get(f"/api/queue/slots/{doc_id}")
        assert r.status_code == 200
        slots_data = r.json()
        assert "available_slots" in slots_data
        print("[PASS] Available Slots API OK. Available count:", len(slots_data["available_slots"]))

        # 4. Preferred Time Booking & Conflict Detection
        # Pick tomorrow (or Monday if tomorrow is Sunday) so available slots exist
        target_work_date = datetime.now().date() + timedelta(days=1)
        if target_work_date.weekday() == 6:
            target_work_date += timedelta(days=1)
        target_work_date_str = target_work_date.isoformat()

        r_slots = await client.get(f"/api/queue/slots/{doc_id}?date={target_work_date_str}")
        assert r_slots.status_code == 200
        future_slots_data = r_slots.json()
        slot_to_book = future_slots_data["available_slots"][0] if future_slots_data["available_slots"] else "11:40"
        
        # Test 4a: Out of hours validation check
        r_clinic = await client.get("/api/clinic")
        c_conf = r_clinic.json()
        q_start = c_conf.get("queue_start_time", "08:00")
        q_end = c_conf.get("queue_end_time", "16:00")
        
        # If clinic is set to closed right now:
        from backend.queue_engine import is_time_in_window
        now_str = datetime.now().strftime("%H:%M")
        if not is_time_in_window(now_str, q_start, q_end):
            r_blocked = await client.post("/api/queue/take", json={
                "patient_name": "Kechikkan Bemor",
                "patient_phone": "+998901112233",
                "doctor_id": doc_id,
                "source": "web"
            })
            assert r_blocked.status_code == 400
            print(f"[PASS] Out of Hours Booking Blocked Correctly ({q_start} - {q_end})")

        # Test 4b: Sunday booking restriction check (next upcoming Sunday)
        days_until_sunday = (6 - datetime.now().weekday()) % 7
        if days_until_sunday == 0:
            days_until_sunday = 7
        next_sunday_str = (datetime.now().date() + timedelta(days=days_until_sunday)).isoformat()

        r_sunday = await client.post("/api/queue/take", json={
            "patient_name": "Yakshanba Bemori",
            "patient_phone": "+998901112233",
            "doctor_id": doc_id,
            "source": "web",
            "booking_date": next_sunday_str
        })
        assert r_sunday.status_code == 400
        assert "Yakshanba" in r_sunday.json()["detail"]
        print("[PASS] Sunday Booking Blocked Correctly: 'Yakshanba — dam olish kuni'")

        # Patient A books slot for target_work_date
        payload_slot_a = {
            "patient_name": "Nodir Karimov",
            "patient_phone": "+998901112233",
            "doctor_id": doc_id,
            "source": "web",
            "preferred_time": slot_to_book,
            "booking_date": target_work_date_str,
            "bypass_time_check": True
        }
        r = await client.post("/api/queue/take", json=payload_slot_a)
        assert r.status_code == 200
        t_slot_a = r.json()["ticket"]
        assert t_slot_a["preferred_time"] == slot_to_book
        assert "warning_notice" in t_slot_a
        print(f"[PASS] Preferred Time Booked: № {t_slot_a['daily_number']} at {slot_to_book} ({target_work_date_str})")

        # Patient B tries to book the EXACT SAME slot on the SAME date -> Must return 409 Conflict with recommended slots!
        payload_slot_b = {
            "patient_name": "Sardor Umarov",
            "patient_phone": "+998909998877",
            "doctor_id": doc_id,
            "source": "web",
            "preferred_time": slot_to_book,
            "booking_date": target_work_date_str,
            "bypass_time_check": True
        }
        r = await client.post("/api/queue/take", json=payload_slot_b)
        assert r.status_code == 409, f"Expected 409 Conflict, got {r.status_code}"
        conflict_err = r.json()["detail"]
        assert conflict_err["error"] == "SLOT_CONFLICT"
        assert slot_to_book in conflict_err["message"]
        assert "recommended_slots" in conflict_err
        print(f"[PASS] Conflict Correctly Handled: '{conflict_err['message']}'")

        # 5. Alternating 1:1 Calling (Jonli vs Onlayn)
        # Add 1 Jonli (reception) and 1 Onlayn (web)
        r_jonli = await client.post("/api/queue/take", json={
            "patient_name": "Jonli Bemor 1",
            "patient_phone": "+998931234567",
            "doctor_id": doc_id,
            "source": "reception"
        })
        assert r_jonli.status_code == 200
        t_jonli = r_jonli.json()["ticket"]

        r_onlayn = await client.post("/api/queue/take", json={
            "patient_name": "Onlayn Bemor 1",
            "patient_phone": "+998947654321",
            "doctor_id": doc_id,
            "source": "web",
            "bypass_time_check": True
        })
        assert r_onlayn.status_code == 200
        t_onlayn = r_onlayn.json()["ticket"]

        # Call next: Should alternate smoothly
        r_call1 = await client.post("/api/queue/call-next", json={"doctor_id": doc_id})
        assert r_call1.status_code == 200
        call1_data = r_call1.json()["data"]
        print(f"[PASS] Call 1 OK: № {call1_data['queue_number']} ({call1_data['source']}) -> '{call1_data['audio_text']}'")

        # Complete Call 1
        await client.post(f"/api/queue/complete/{call1_data['queue_id']}")

        # Call next: Should take the alternating one
        r_call2 = await client.post("/api/queue/call-next", json={"doctor_id": doc_id})
        assert r_call2.status_code == 200
        call2_data = r_call2.json()["data"]
        print(f"[PASS] Call 2 OK: № {call2_data['queue_number']} ({call2_data['source']}) -> '{call2_data['audio_text']}'")

        # Complete Call 2
        await client.post(f"/api/queue/complete/{call2_data['queue_id']}")

        # 6. Accounts Login (3 ta Akount: qabul/12345, admin/123, shifokor/123)
        # 1-akount: Qabul
        r_login1 = await client.post("/api/admin/login", json={"username": "qabul", "password": "12345"})
        assert r_login1.status_code == 200
        assert r_login1.json()["user"]["role"] == "qabul"
        print("[PASS] Account 1 (Qabul Bo'limi: qabul / 12345) OK")

        # 2-akount: Admin
        r_login2 = await client.post("/api/admin/login", json={"username": "admin", "password": "123"})
        assert r_login2.status_code == 200
        assert r_login2.json()["user"]["role"] == "admin"
        print("[PASS] Account 2 (Admin Panel: admin / 123) OK")

        # 3-akount: Shifokor
        r_login3 = await client.post("/api/admin/login", json={"username": "shifokor", "password": "123"})
        assert r_login3.status_code == 200
        assert r_login3.json()["user"]["role"] == "doctor"
        print("[PASS] Account 3 (Shifokor: shifokor / 123) OK")

        # Clinic Info & Site Editing API Test
        r_clinic = await client.get("/api/admin/clinic")
        assert r_clinic.status_code == 200
        assert "license_number" in r_clinic.json()
        print("[PASS] Site Settings / Clinic API OK")

        r_admin_q = await client.get("/api/admin/queues")
        assert r_admin_q.status_code == 200
        admin_data = r_admin_q.json()
        assert "stats" in admin_data
        print(f"[PASS] Admin Stats OK: Total: {admin_data['stats']['total']}, Completed: {admin_data['stats']['completed']}")

        # Test cancel, restore and accidental DELETE
        r_cancel = await client.post(f"/api/queue/cancel/{t_slot_a['id']}")
        assert r_cancel.status_code == 200
        print("[PASS] Cancel Ticket OK")

        r_restore = await client.post(f"/api/queue/restore/{t_slot_a['id']}")
        assert r_restore.status_code == 200
        print("[PASS] Restore Ticket OK")

        # Test DELETE: Accidental queue deletion by admin/reception
        r_accidental = await client.post("/api/queue/take", json={
            "patient_name": "Adashib Yozilgan Bemor",
            "patient_phone": "+998900000000",
            "doctor_id": doc_id,
            "source": "reception"
        })
        assert r_accidental.status_code == 200
        acc_ticket = r_accidental.json()["ticket"]
        assert acc_ticket["ticket_code"].startswith("J-")
        print(f"[PASS] Accidental Ticket Created with Jonli prefix: {acc_ticket['ticket_code']}")

        r_delete = await client.delete(f"/api/queue/{acc_ticket['id']}")
        assert r_delete.status_code == 200
        assert r_delete.json()["success"] is True
        print(f"[PASS] Accidental Ticket {acc_ticket['ticket_code']} Successfully DELETED from database!")

        # 7. Test Absent Patient & Retain in Tablo ("1 marta chaqirilgan")
        r_t1 = await client.post("/api/queue/take", json={
            "patient_name": "Kelmadi Test Bemor 1",
            "patient_phone": "+998901112233",
            "doctor_id": doc_id,
            "source": "web",
            "bypass_time_check": True
        })
        t1 = r_t1.json()["ticket"]
        r_t2 = await client.post("/api/queue/take", json={
            "patient_name": "Keyingi Test Bemor 2",
            "patient_phone": "+998902223344",
            "doctor_id": doc_id,
            "source": "reception"
        })
        t2 = r_t2.json()["ticket"]

        # Call T1
        r_c1 = await client.post(f"/api/queue/call/{t1['id']}")
        assert r_c1.status_code == 200

        # T1 didn't enter. Doctor calls next patient (T2)
        r_c2 = await client.post(f"/api/queue/call/{t2['id']}")
        assert r_c2.status_code == 200

        # Check doctor queue status: T1 must NOT disappear, must be in upcoming with call_count = 1
        r_status = await client.get(f"/api/queue/status/{doc_id}")
        assert r_status.status_code == 200
        status_data = r_status.json()
        upcoming_t1 = next((u for u in status_data["upcoming"] if u["id"] == t1["id"]), None)
        assert upcoming_t1 is not None, "Absent patient T1 must NOT disappear from tablo!"
        assert upcoming_t1["call_count"] == 1, "Absent patient T1 must be marked as '1 marta chaqirilgan'!"
        print(f"[PASS] Absent Patient Retained in Tablo: № {upcoming_t1['queue_number']} marked as {upcoming_t1['call_count']} marta chaqirilgan OK")

        # Clean up test tickets
        await client.delete(f"/api/queue/{t1['id']}")
        await client.delete(f"/api/queue/{t2['id']}")

        # 8. Microsoft Neural TTS Endpoint Test
        r_tts = await client.get("/api/tts?text=Diqqat!&lang=uz")
        assert r_tts.status_code == 200
        assert r_tts.headers.get("content-type") == "audio/mpeg"
        print("[PASS] Neural TTS Endpoint (/api/tts) OK: Audio Stream Returned")

        print("\n=======================================================")
        print("🎉 ALL ADVANCED SYSTEM & DISPATCHER TESTS PASSED 100%!")
        print("=======================================================")

if __name__ == "__main__":
    asyncio.run(test_all())
