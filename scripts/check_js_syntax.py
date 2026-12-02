import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

sftp = ssh.open_sftp()
sftp.put('scratch_script_0.js', '/tmp/admin_script.js')
sftp.close()

stdin, stdout, stderr = ssh.exec_command('which node || which nodejs')
print("Node binary:", stdout.read().decode())

stdin, stdout, stderr = ssh.exec_command('node -c /tmp/admin_script.js || nodejs -c /tmp/admin_script.js')
print("STDOUT:", stdout.read().decode())
print("STDERR:", stderr.read().decode())

ssh.close()

