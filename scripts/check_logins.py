import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

stdin, stdout, stderr = ssh.exec_command('journalctl -u cerebro --since "30 minutes ago" --no-pager')
logs = stdout.read().decode().splitlines()
print(f"Total log lines: {len(logs)}")
for l in logs:
    if "admin" in l.lower() or "login" in l.lower():
        print(l)

ssh.close()

