import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

stdin, stdout, stderr = ssh.exec_command("curl -s http://127.0.0.1:8000/ | grep -C 2 'showcase-card'")
print("=== INDEX.HTML SHOWCASE CHECK ===")
print(stdout.read().decode())

ssh.close()

