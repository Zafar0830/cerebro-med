import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('45.130.148.47', username='root', password='@WSX1qaz', timeout=15)

nginx_conf = """server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name 45.130.148.47 _;

    client_max_body_size 50M;

    # Dedicated WebSocket route with 24-hour timeout (no drops)
    location /ws {
        proxy_pass http://127.0.0.1:8000/ws;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 86400s;
        proxy_send_timeout 86400s;
        proxy_connect_timeout 60s;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $http_connection;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
"""

sftp = ssh.open_sftp()
with sftp.open('/etc/nginx/sites-available/cerebro', 'w') as f:
    f.write(nginx_conf)
sftp.close()

stdin, stdout, stderr = ssh.exec_command("nginx -t && systemctl reload nginx")
print(stdout.read().decode())
err = stderr.read().decode()
if err:
    print("[STDERR]", err)

ssh.close()
print("Nginx updated successfully!")

