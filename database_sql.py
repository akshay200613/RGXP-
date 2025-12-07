import sqlite3
from datetime import datetime

DB_NAME = "tasks.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    today_str = datetime.now().strftime("%Y-%m-%d")

    # Tasks table
    c.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ai_description TEXT,
        task_text TEXT,
        status TEXT DEFAULT 'pending',
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Rewards table (only one row) - Added last_active_date
    c.execute("""
    CREATE TABLE IF NOT EXISTS rewards (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        points INTEGER DEFAULT 0,
        last_active_date TEXT
    )
    """)

    # Points History table
    c.execute("""
    CREATE TABLE IF NOT EXISTS points_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        points INTEGER
    )
    """)

    # Ensure rewards row exists
    # Migration check: Check if last_active_date column exists
    c.execute("PRAGMA table_info(rewards)")
    columns = [info[1] for info in c.fetchall()]
    
    if "last_active_date" not in columns:
        print("Migrating database: Adding last_active_date column...")
        c.execute("ALTER TABLE rewards ADD COLUMN last_active_date TEXT")
        # Initialize the new column for existing row
        c.execute("UPDATE rewards SET last_active_date = ? WHERE id = 1", (today_str,))

    # Ensure rewards row exists (Now safe to use last_active_date)
    c.execute("INSERT OR IGNORE INTO rewards (id, points, last_active_date) VALUES (1, 0, ?)", (today_str,))

    # Memory table
    c.execute("""
    CREATE TABLE IF NOT EXISTS memory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        summary TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

def check_and_reset_daily_points():
    """
    Checks if the day has changed. If so, archives points and resets to 0.
    Returns True if reset happened, False otherwise.
    """
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    c.execute("SELECT points, last_active_date FROM rewards WHERE id = 1")
    row = c.fetchone()
    
    if not row:
        conn.close()
        return False
        
    current_points, last_date = row
    
    # If last_date is None (legacy) or different from today
    if last_date != today_str:
        # Archive yesterday's points (if > 0)
        if current_points > 0:
            # Use last_date if available, else yesterday (approx) or just record it
            record_date = last_date if last_date else "Unknown"
            c.execute("INSERT INTO points_history (date, points) VALUES (?, ?)", (record_date, current_points))
        
        # Reset
        c.execute("UPDATE rewards SET points = 0, last_active_date = ? WHERE id = 1", (today_str,))
        conn.commit()
        conn.close()
        return True
        
    conn.close()
    return False

def add_task(ai_description, task_text):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "INSERT INTO tasks (ai_description, task_text) VALUES (?, ?)",
        (ai_description, task_text)
    )

    task_id = c.lastrowid
    conn.commit()
    conn.close()
    return task_id

def update_task_status(task_id, status):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE tasks SET status=? WHERE id=?", (status, task_id))
    conn.commit()
    conn.close()

def get_last_task():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, ai_description, task_text, status, timestamp FROM tasks ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    return row

def modify_points(delta):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE rewards SET points = points + ? WHERE id = 1", (delta,))
    conn.commit()

    c.execute("SELECT points FROM rewards WHERE id = 1")
    pts = c.fetchone()[0]
    conn.close()
    return pts

def get_points():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT points FROM rewards WHERE id = 1")
    pts = c.fetchone()[0]
    conn.close()
    return pts

def save_memory(summary):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO memory (summary) VALUES (?)", (summary,))
    conn.commit()
    conn.close()

def get_recent_memories(limit=5):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT summary FROM memory ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return [r[0] for r in rows]

# Initialize DB automatically
init_db()
