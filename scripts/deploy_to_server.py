import paramiko
import os
import sys

SERVER_IP = "45.130.148.47"
SERVER_USER = "root"
SERVER_PASS = "@WSX1qaz"
REMOTE_DIR = "/var/www/cerebro"
LOCAL_ZIP = "cerebro_deploy.zip"

def deploy():
    print(f"Connecting to {SERVER_IP}...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(SERVER_IP, port=22, username=SERVER_USER, password=SERVER_PASS, timeout=30)

    def run(cmd):
        print(f">>> {cmd}")
        stdin, stdout, stderr = ssh.exec_command(cmd)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode().strip()
        err = stderr.read().decode().strip()
        if out:
            print(out)
        if err and exit_code != 0:
            print(f"[ERROR] {err}")
        return exit_code, out

    # 1. Create remote directory
    run(f"mkdir -p {REMOTE_DIR}")

    # 2. Upload zip archive via SFTP
    print(f"Uploading {LOCAL_ZIP} to {REMOTE_DIR}/{LOCAL_ZIP}...")
    sftp = ssh.open_sftp()
    sftp.put(LOCAL_ZIP, f"{REMOTE_DIR}/{LOCAL_ZIP}")
    sftp.close()
    print("Upload complete!")

    # 3. Unzip on server
    run(f"cd {REMOTE_DIR} && unzip -o {LOCAL_ZIP} && rm -f {LOCAL_ZIP}")

    # 4. Create virtualenv if not exists
    run(f"test -d {REMOTE_DIR}/venv || python3 -m venv {REMOTE_DIR}/venv")

    # 5. Install requirements in virtualenv
    print("Installing Python packages in virtual environment...")
    run(f"{REMOTE_DIR}/venv/bin/pip install --upgrade pip")
    run(f"{REMOTE_DIR}/venv/bin/pip install -r {REMOTE_DIR}/requirements.txt")

    # 6. Setup Systemd Service
    service_content = f"""[Unit]
Description=Cerebro Med Umarbek XK Queue Management System
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={REMOTE_DIR}
ExecStart={REMOTE_DIR}/venv/bin/uvicorn backend.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
"""
    print("Configuring systemd service...")
    run(f"cat << 'EOF' > /etc/systemd/system/cerebro.service\n{service_content}\nEOF")
    run("systemctl daemon-reload")
    run("systemctl enable cerebro")
    run("systemctl restart cerebro")

    # 7. Setup Nginx Configuration
    nginx_conf = """server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name 45.130.148.47 _;

    client_max_body_size 50M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
"""
    print("Configuring Nginx reverse proxy...")
    run(f"cat << 'EOF' > /etc/nginx/sites-available/cerebro\n{nginx_conf}\nEOF")
    run("ln -sf /etc/nginx/sites-available/cerebro /etc/nginx/sites-enabled/cerebro")
    run("nginx -t && systemctl reload nginx")

    # 8. Firewall rules
    print("Opening firewall ports...")
    run("ufw allow 80/tcp")
    run("ufw allow 8000/tcp")

    # 9. Verify Service & Ports
    print("Verifying services...")
    run("systemctl status cerebro --no-pager | head -n 15")
    run("ss -tuln | grep -E ':(80|8000) '")
    run("curl -s -I http://127.0.0.1:8000 | head -n 5")
    run("curl -s -I http://127.0.0.1 | head -n 5")

    ssh.close()
    print("\n🎉 DEPLOYMENT FINISHED SUCCESSFULLY!")

if __name__ == "__main__":
    deploy()

