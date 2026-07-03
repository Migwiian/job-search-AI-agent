import datetime
import hashlib
import sqlite3

DB = "jobs.db"


def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS seen_jobs
                 (id TEXT PRIMARY KEY,
                  title TEXT,
                  company TEXT,
                  link TEXT,
                  description TEXT,
                  first_seen TIMESTAMP,
                  last_seen TIMESTAMP,
                  repost_count INTEGER DEFAULT 0,
                  match_score INTEGER,
                  reason TEXT,
                  notified INTEGER DEFAULT 0)""")
    conn.commit()
    conn.close()


def job_id(job):
    if job.get("link"):
        return hashlib.md5(job["link"].encode()).hexdigest()
    raw = (job.get("title", "") + job.get("company", "")).encode()
    return hashlib.md5(raw).hexdigest()


def is_new(job):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, repost_count FROM seen_jobs WHERE id=?", (job_id(job),))
    row = c.fetchone()
    conn.close()
    if row is None:
        return True, 0
    else:
        return False, row[1]  # existing repost_count


def save_new_job(job, score=None, reason=None):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    now = datetime.datetime.now()
    c.execute(
        """INSERT OR REPLACE INTO seen_jobs
                 (id, title, company, link, description, first_seen, last_seen, repost_count, match_score, reason)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            job_id(job),
            job.get("title", ""),
            job.get("company", ""),
            job.get("link", ""),
            job.get("description", ""),
            now,
            now,
            0,
            score,
            reason,
        ),
    )
    conn.commit()
    conn.close()


def mark_repost(job):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    now = datetime.datetime.now()
    c.execute(
        """UPDATE seen_jobs
                 SET last_seen = ?,
                     repost_count = repost_count + 1
                 WHERE id = ?""",
        (now, job_id(job)),
    )
    conn.commit()
    conn.close()


def get_top_new_jobs(limit=10, threshold=60):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        """SELECT id, title, company, link, match_score, reason
                 FROM seen_jobs
                 WHERE match_score >= ? AND notified = 0
                 ORDER BY match_score DESC LIMIT ?""",
        (threshold, limit),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def get_todays_reposts():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    today = datetime.date.today().isoformat()
    c.execute(
        """SELECT id, title, company, link, match_score, reason, repost_count
                 FROM seen_jobs
                 WHERE date(last_seen) = ? AND repost_count > 0
                 ORDER BY match_score DESC""",
        (today,),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def mark_notified(job_ids):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.executemany(
        "UPDATE seen_jobs SET notified=1 WHERE id=?", [(jid,) for jid in job_ids]
    )
    conn.commit()
    conn.close()
