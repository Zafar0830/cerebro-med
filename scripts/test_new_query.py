import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

code = """
import sqlite3
from datetime import datetime, date

con = sqlite3.connect('/var/www/cerebro/cerebro_med.db')
cur = con.cursor()

today_str = datetime.now().strftime('%Y-%m-%d')
print('Today is:', today_str)

# Query with OR status in waiting, called, in_progress OR date today
cur.execute('''
    SELECT id, daily_number, ticket_code, patient_name, source, status, created_at, booking_date 
    FROM queues 
    WHERE created_at >= ? OR booking_date = ? OR status IN ('waiting', 'called', 'in_progress')
    ORDER BY created_at DESC
''', (today_str + ' 00:00:00', today_str))

rows = cur.fetchall()
print(f'Total matched: {len(rows)}')
for r in rows:
    print(r)
"""
sftp = ssh.open_sftp()
with sftp.file('/tmp/test_query.py', 'w') as f:
    f.write(code)
sftp.close()

stdin, stdout, stderr = ssh.exec_command('/var/www/cerebro/venv/bin/python /tmp/test_query.py')
print(stdout.read().decode())
print(stderr.read().decode())
ssh.close()

