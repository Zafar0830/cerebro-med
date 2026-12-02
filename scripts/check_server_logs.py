import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

stdin, stdout, stderr = ssh.exec_command('tail -n 30 /var/log/nginx/access.log')
print("=== NGINX ACCESS LOG ===")
print(stdout.read().decode())

stdin, stdout, stderr = ssh.exec_command('tail -n 30 /var/log/nginx/error.log')
print("=== NGINX ERROR LOG ===")
print(stdout.read().decode())

stdin, stdout, stderr = ssh.exec_command('journalctl -u cerebro -n 30 --no-pager')
print("=== CEREBRO SERVICE LOG ===")
print(stdout.read().decode())

ssh.close()

