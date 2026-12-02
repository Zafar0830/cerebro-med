import sqlite3

def migrate():
    con = sqlite3.connect('cerebro_med.db')
    cur = con.cursor()

    # 1. Add ticket_code column if missing
    try:
        cur.execute("ALTER TABLE queues ADD COLUMN ticket_code VARCHAR(20) DEFAULT ''")
        print("Added ticket_code column")
    except Exception as e:
        print("ticket_code column already exists or checked:", e)

    # 2. Resequence online queues (source != 'reception')
    cur.execute("SELECT id FROM queues WHERE source != 'reception' ORDER BY id ASC")
    online_rows = cur.fetchall()
    for idx, (qid,) in enumerate(online_rows, start=1):
        cur.execute("UPDATE queues SET daily_number = ?, ticket_code = ? WHERE id = ?", (idx, f"O-{idx}", qid))

    # 3. Resequence live reception queues (source == 'reception')
    cur.execute("SELECT id FROM queues WHERE source = 'reception' ORDER BY id ASC")
    live_rows = cur.fetchall()
    for idx, (qid,) in enumerate(live_rows, start=1):
        cur.execute("UPDATE queues SET daily_number = ?, ticket_code = ? WHERE id = ?", (idx, f"J-{idx}", qid))

    con.commit()
    print(f"SUCCESS: Migrated {len(online_rows)} online queues (O-1 to O-{len(online_rows)}) and {len(live_rows)} live queues (J-1 to J-{len(live_rows)})")
    con.close()

if __name__ == "__main__":
    migrate()

