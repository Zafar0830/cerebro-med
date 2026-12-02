import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

code = """
import sqlite3
con = sqlite3.connect('/var/www/cerebro/cerebro_med.db')
cur = con.cursor()
cur.execute('SELECT id, daily_number, ticket_code, patient_name, source, status, created_at, booking_date FROM queues WHERE id IN (51, 44)')
for r in cur.fetchall():
    print(r)
"""
sftp = ssh.open_sftp()
with sftp.file('/tmp/check_51_44.py', 'w') as f:
    f.write(code)
sftp.close()

stdin, stdout, stderr = ssh.exec_command('/var/www/cerebro/venv/bin/python /tmp/check_51_44.py')
print(stdout.read().decode())
ssh.close()

