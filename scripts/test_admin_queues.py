import httpx

r = httpx.get('http://45.130.148.47/api/admin/queues', timeout=10)
print('status:', r.status_code)
data = r.json()
print('stats:', data.get('stats'))
print('total queues:', len(data.get('queues', [])))
for q in data.get('queues', []):
    print(f"ID: {q['id']}, Code: {q['ticket_code']}, Patient: {q['patient_name']}, Status: {q['status']}, Doctor: {q['doctor_name']}")

