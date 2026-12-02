import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

code = """
import sqlite3
for path in ['/var/www/cerebro/cerebro_med.db', '/root/cerebro_med.db']:
    print('=== Checking:', path)
    try:
        con = sqlite3.connect(path)
        cur = con.cursor()
        cur.execute('SELECT id, daily_number, ticket_code, patient_name, source, status, created_at, booking_date FROM queues ORDER BY id DESC LIMIT 10')
        rows = cur.fetchall()
        for r in rows:
            print(r)
    except Exception as e:
        print('Error:', e)
"""
sftp = ssh.open_sftp()
with sftp.file('/tmp/check_all_db.py', 'w') as f:
    f.write(code)
sftp.close()

stdin, stdout, stderr = ssh.exec_command('/var/www/cerebro/venv/bin/python /tmp/check_all_db.py')
print(stdout.read().decode())
print(stderr.read().decode())
ssh.close()

