# AI Job Scraping & Matching Agent

**Problem Statement**

Job searching is a time‑extensive activity that can easily turn full‑time. This isn’t feasible for most people. I set out to understand what makes it so time‑extensive, and the primary reason is that you have to apply for a job as soon as possible. The shorter the time between a job being posted and your application landing in the recruiter’s inbox, the higher your chances. Recruiters often receive thousands of applications for a single role, and high chances are they’ll only scan the first 50–100. If your résumé is the 700th, it may never even be read.

To solve that — and to reclaim the hours I was spending manually checking job boards — **I built an AI‑powered personal job agent that automatically monitors job openings, scores them against my exact skills and experience, and sends me a clean, curated list of the top 7–10 matches every morning via Teqwenlegram.**

---

## How It Works

1. **Job alert collection**  
   I subscribe to daily email alerts from Kenyan job boards (Brighter Monday, Fuzu, etc.) using a dedicated Gmail address. The agent reads these emails automatically.

2. **Intelligent matching**  
   Each new job description is sent to an AI model (Qwen) together with a detailed, structured profile of my skills, experience, and career interests. The AI returns a match score (0–100) and a short explanation — just like a personal career coach.

3. **Deduplication & storage**  
   All jobs are stored in a local SQLite database. If a job reappears (common with reposted ads), it’s automatically flagged. 

4. **Daily curated digest**  
   Every morning, the agent compiles the highest‑scoring, unnotified jobs and delivers them as a formatted Telegram message, complete with scores, reasons, and direct links to the original listings.

---

## Features

- 🧠 **Semantic matching** – understands transferable skills, not just keywords. A “Project Manager” role that heavily requires data analysis will still score highly for someone with a research and data engineering background.
- ⏱️ **Runs every 3 hours** – catches jobs shortly after they’re posted, maximising your application window.
- 🔁 **Detects duplicate ads** – never sees the same job twice.
- 📬 **Telegram digest** – a clean, actionable list delivered straight to your phone every morning.
- 💰 **Extremely low cost** – token usage costs fractions of a cent per day (≈$0.01 – $0.03).
- 🛠 **Fully automated** – runs on GitHub Actions for free, no server needed.

---

## Tech Stack

- **Language**: Python 3.10+
- **AI**: Qwen‑Plus
- **Email**: Gmail IMAP
- **Database**: SQLite
- **Notifications**: Telegram Bot API
- **Scheduling**: GitHub Actions (cron)
- **Libraries**: `openai`, `python‑dotenv`, `python‑telegram‑bot`, `beautifulsoup4`, `lxml`

---

## Project Structure
