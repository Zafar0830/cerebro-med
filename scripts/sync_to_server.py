import paramiko
import os

SERVER_IP = "45.130.148.47"
SERVER_USER = "root"
SERVER_PASS = "@WSX1qaz"
REMOTE_BASE = "/var/www/cerebro"

def sync_dir(sftp, local_dir, remote_dir):
    try:
        sftp.mkdir(remote_dir)
    except Exception:
        pass
    for item in os.listdir(local_dir):
        l_path = os.path.join(local_dir, item)
        r_path = f"{remote_dir}/{item}".replace("\\", "/")
        if os.path.isdir(l_path):
            if item in ["__pycache__", ".git", "venv", ".idea", ".vscode"]:
                continue
            sync_dir(sftp, l_path, r_path)
        else:
            print(f"Uploading {l_path} -> {r_path}")
            sftp.put(l_path, r_path)

def main():
    print(f"Connecting to {SERVER_IP} via SFTP...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(SERVER_IP, port=22, username=SERVER_USER, password=SERVER_PASS, timeout=30)
    sftp = ssh.open_sftp()

    # Sync templates
    sync_dir(sftp, "templates", f"{REMOTE_BASE}/templates")
    # Sync static
    sync_dir(sftp, "static", f"{REMOTE_BASE}/static")
    # Sync backend
    sync_dir(sftp, "backend", f"{REMOTE_BASE}/backend")
    # Sync tests
    sync_dir(sftp, "tests", f"{REMOTE_BASE}/tests")
    # Sync scripts
    sync_dir(sftp, "scripts", f"{REMOTE_BASE}/scripts")

    sftp.close()
    print("Files synced! Checking database schema on VPS...")
    migration_cmd = """cd /var/www/cerebro && /var/www/cerebro/venv/bin/python -c "
import sqlite3
conn = sqlite3.connect('cerebro_med.db')
c = conn.cursor()
c.execute('PRAGMA table_info(queues)')
cols = [col[1] for col in c.fetchall()]
if 'call_count' not in cols:
    c.execute('ALTER TABLE queues ADD COLUMN call_count INTEGER DEFAULT 0')
    conn.commit()
    print('VPS: Added call_count column to queues table')
else:
    print('VPS: call_count column already exists')
"
"""
    stdin, stdout, stderr = ssh.exec_command(migration_cmd)
    print(stdout.read().decode())
    err = stderr.read().decode()
    if err:
        print("[DB MIGRATION STDERR]", err)

    print("Running seed_historical_analytics on VPS...")
    stdin, stdout, stderr = ssh.exec_command("cd /var/www/cerebro && /var/www/cerebro/venv/bin/python -m scripts.seed_historical_analytics")
    print(stdout.read().decode())
    err = stderr.read().decode()
    if err:
        print("[SEED STDERR]", err)

    print("Restarting cerebro service...")
    stdin, stdout, stderr = ssh.exec_command("systemctl restart cerebro && systemctl status cerebro --no-pager")
    print(stdout.read().decode())
    err = stderr.read().decode()
    if err:
        print("[STDERR]", err)
    ssh.close()
    print("Done!")

if __name__ == "__main__":
    main()

