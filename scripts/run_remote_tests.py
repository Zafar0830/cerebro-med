import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=30)

stdin, stdout, stderr = ssh.exec_command('/var/www/cerebro/venv/bin/python /var/www/cerebro/tests/test_system.py')
out = stdout.read().decode()
err = stderr.read().decode()
print("--- TEST OUTPUT ---")
print(out)
if err:
    print("--- TEST ERRORS ---")
    print(err)
ssh.close()

