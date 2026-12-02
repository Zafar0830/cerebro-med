import paramiko
import json

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

stdin, stdout, stderr = ssh.exec_command('curl -s http://127.0.0.1:8000/api/queue/status/2')
data = json.loads(stdout.read().decode())
print('DOC 2 doctor_id:', data.get('doctor_id'))
print('DOC 2 doctor_name:', data.get('doctor_name'))
print('DOC 2 total_waiting:', data.get('total_waiting'))
for u in data.get('upcoming', []):
    print(f"  Queue: {u['queue_number']} {u['patient_name']} ({u.get('room_number')} - {u.get('doctor_name')})")

ssh.close()
