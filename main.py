import asyncio
from datetime import datetime

import fetch_emails
import job_scores
import send_notifications
import scraper

import config
import dedup


def run():
    dedup.init_db()

    # 1. Scrape all Kenyan job sites
    print("Scraping job boards...")
    jobs = scraper.scrape_all_jobs()
    print(f"Scraped {len(jobs)} jobs.")

    # fetch email alerts (uncomment if you still want them)
    mail = fetch_emails.connect()
    email_jobs = fetch_emails.fetch_job_emails(mail)
    jobs.extend(email_jobs)
    mail.logout()

    new_jobs_scored = 0
    reposts_flagged = 0

    for job in jobs:
        new, repost_count = dedup.is_new(job)
        if new:
            print(f"Scoring new job: {job['title']} [{job.get('source', '')}]")
            score, reason = job_scores.score_job(job["description"])
            dedup.save_new_job(job, score, reason)
            print(f"  Score: {score}")
            new_jobs_scored += 1
        else:
            dedup.mark_repost(job)
            reposts_flagged += 1
            print(f"Repost detected: {job['title']} (already scored)")

    print(f"Scored {new_jobs_scored} new jobs.")
    print(f"Flagged {reposts_flagged} reposts.")

    # Morning digest
    now = datetime.now()
    if 6 <= now.hour < 9:
        top_new = dedup.get_top_new_jobs(
            limit=config.MAX_JOBS_TO_SEND, threshold=config.SCORE_THRESHOLD
        )
        todays_reposts = dedup.get_todays_reposts()
        if top_new or todays_reposts:
            asyncio.run(send_notifications.send_daily_digest(top_new, todays_reposts))
            dedup.mark_notified([job[0] for job in top_new])
        else:
            print("No top jobs or reposts to send.")
    else:
        print("Not morning — skipping digest.")


if __name__ == "__main__":
    run()
