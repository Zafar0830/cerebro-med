import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

cmd = """python3 -c '
import sqlite3
conn = sqlite3.connect("/var/www/cerebro/cerebro_med.db")
c = conn.cursor()
c.execute("SELECT id, daily_number, ticket_code, patient_name, source, status, booking_date, doctor_id, created_at FROM queues ORDER BY id DESC LIMIT 15")
rows = c.fetchall()
for r in rows:
    print(r)
'"""

stdin, stdout, stderr = ssh.exec_command(cmd)
print(stdout.read().decode())
err = stderr.read().decode()
if err:
    print("[STDERR]", err)
ssh.close()

