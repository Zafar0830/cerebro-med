import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

code = """
import sqlite3
con = sqlite3.connect('/var/www/cerebro/cerebro_med.db')
cur = con.cursor()
cols = [c[1] for c in cur.execute("PRAGMA table_info(queues)").fetchall()]
cur.execute("SELECT * FROM queues WHERE ticket_code IN ('J-10', 'J-7')")
for r in cur.fetchall():
    d = dict(zip(cols, r))
    print(d)
"""
sftp = ssh.open_sftp()
with sftp.file('/tmp/check_anvar.py', 'w') as f:
    f.write(code)
sftp.close()

stdin, stdout, stderr = ssh.exec_command('/var/www/cerebro/venv/bin/python /tmp/check_anvar.py')
print('OUT:', stdout.read().decode())
print('ERR:', stderr.read().decode())
ssh.close()
