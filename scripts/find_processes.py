import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

stdin, stdout, stderr = ssh.exec_command('find / -name "*cerebro*.db" 2>/dev/null')
print("DB files:")
print(stdout.read().decode())

stdin, stdout, stderr = ssh.exec_command('ps aux | grep uvicorn')
print("Processes:")
print(stdout.read().decode())

ssh.close()

