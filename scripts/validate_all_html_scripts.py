import re
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)
sftp = ssh.open_sftp()

files = ["admin.html", "doctor.html", "tv.html", "index.html"]
all_ok = True

for fname in files:
    with open(f"templates/{fname}", encoding="utf-8") as f:
        text = f.read()
    scripts = re.findall(r'<script>(.*?)</script>', text, re.DOTALL)
    for idx, s in enumerate(scripts):
        remote_path = f"/tmp/{fname}_{idx}.js"
        with sftp.file(remote_path, "w") as rf:
            rf.write(s)
        stdin, stdout, stderr = ssh.exec_command(f"node -c {remote_path}")
        err = stderr.read().decode().strip()
        if err:
            print(f"[ERROR in {fname} script {idx}]:\n{err}\n")
            all_ok = False
        else:
            print(f"[OK] templates/{fname} script {idx}")

sftp.close()
ssh.close()

if all_ok:
    print("\n🎉 ALL HTML SCRIPTS ARE 100% SYNTAX ERROR FREE!")

