import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)
sftp = ssh.open_sftp()

files = ["static/js/tv.js", "static/js/queue_widget.js", "static/js/i18n.js", "static/js/tilt.js", "static/js/brain3d.js"]
for fpath in files:
    rpath = f"/tmp/{fpath.replace('/', '_')}"
    sftp.put(fpath, rpath)
    stdin, stdout, stderr = ssh.exec_command(f"node -c {rpath}")
    err = stderr.read().decode().strip()
    if err:
        print(f"[ERROR in {fpath}]: {err}")
    else:
        print(f"[OK] {fpath}")

sftp.close()
ssh.close()
print("All static JS checked!")

