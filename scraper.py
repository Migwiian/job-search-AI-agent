import random
import re
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


# -------------------------------------------------------------------
# 1. FUZU
# -------------------------------------------------------------------
def scrape_fuzu(
    keywords="data research analysis project programme monitoring evaluation records knowledge",
):
    """
    Fuzu search page. Adjust the URL as needed.
    """
    url = f"https://www.fuzu.com/jobs?keyword={keywords}&location=kenya&sort=newest"
    jobs = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=60000)
        # Wait for job cards to load
        page.wait_for_selector("div.job-card", timeout=30000)
        # Scroll to load more if needed (Fuzu lazy-loads)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(2)
        html = page.content()
        browser.close()

    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("div.job-card")
    for card in cards:
        title_elem = card.select_one("h2, .job-title, a.job-link")
        if not title_elem:
            continue
        title = title_elem.get_text(strip=True)
        link_elem = card.select_one("a[href]")
        link = link_elem["href"] if link_elem else ""
        if link and not link.startswith("http"):
            link = "https://www.fuzu.com" + link
        company_elem = card.select_one(".company-name, .employer")
        company = company_elem.get_text(strip=True) if company_elem else "Unknown"
        desc_elem = card.select_one(".job-description, .snippet")
        description = desc_elem.get_text(strip=True) if desc_elem else ""
        # Fuzu often shows "Posted: X days ago"
        date_elem = card.select_one(".posted-date, .time")
        date_posted = date_elem.get_text(strip=True) if date_elem else "unknown"
        jobs.append(
            {
                "title": title,
                "company": company,
                "link": link,
                "description": description,
                "date_posted": date_posted,
                "source": "fuzu",
            }
        )
    return jobs


# -------------------------------------------------------------------
# 2. BRIGHTER MONDAY
# -------------------------------------------------------------------
def scrape_brightermonday(keywords="data research analysis project"):
    url = f"https://www.brightermonday.co.ke/jobs?q={keywords}&sort=date"
    jobs = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=60000)
        page.wait_for_selector(
            "div.job-card, div.listing-card, div.job-listing", timeout=30000
        )
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(2)
        html = page.content()
        browser.close()

    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("div.job-card, div.listing-card")
    for card in cards:
        title_elem = card.select_one("h2, h3, a.job-title")
        if not title_elem:
            continue
        title = title_elem.get_text(strip=True)
        link_elem = card.select_one("a[href]")
        link = link_elem["href"] if link_elem else ""
        if link and not link.startswith("http"):
            link = "https://www.brightermonday.co.ke" + link
        company_elem = card.select_one(".company, .employer-name")
        company = company_elem.get_text(strip=True) if company_elem else "Unknown"
        desc_elem = card.select_one(".job-description, .summary")
        description = desc_elem.get_text(strip=True) if desc_elem else ""
        date_elem = card.select_one(".date-posted, .posting-date")
        date_posted = date_elem.get_text(strip=True) if date_elem else "unknown"
        jobs.append(
            {
                "title": title,
                "company": company,
                "link": link,
                "description": description,
                "date_posted": date_posted,
                "source": "brightermonday",
            }
        )
    return jobs


# -------------------------------------------------------------------
# 3. JOBMAG KENYA
# -------------------------------------------------------------------
def scrape_jobmag():
    url = "https://www.jobmag.co.ke/jobs?sort=date"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        resp = requests.get(url, headers=headers, timeout=30)
        soup = BeautifulSoup(resp.text, "html.parser")
    except Exception as e:
        print(f"Jobmag fetch error: {e}")
        return []

    jobs = []
    # Typical structure: <div class="job-listing"> containing title, company, link, description
    cards = soup.select("div.job-listing, div.job-item, article.job")
    for card in cards:
        title_elem = card.select_one("h2, h3, a.title")
        if not title_elem:
            continue
        title = title_elem.get_text(strip=True)
        link_elem = card.select_one("a[href]")
        link = link_elem["href"] if link_elem else ""
        if link and not link.startswith("http"):
            link = "https://www.jobmag.co.ke" + link
        company_elem = card.select_one(".company, .employer")
        company = company_elem.get_text(strip=True) if company_elem else "Unknown"
        desc_elem = card.select_one(".description, .snippet")
        description = desc_elem.get_text(strip=True) if desc_elem else ""
        date_elem = card.select_one(".date, .posted")
        date_posted = date_elem.get_text(strip=True) if date_elem else "unknown"
        jobs.append(
            {
                "title": title,
                "company": company,
                "link": link,
                "description": description,
                "date_posted": date_posted,
                "source": "jobmag",
            }
        )
    return jobs


# -------------------------------------------------------------------
# 4. CORPORATE STAFFING
# -------------------------------------------------------------------
def scrape_corporate_staffing():
    url = "https://www.corporatestaffing.co.ke/careers/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        resp = requests.get(url, headers=headers, timeout=30)
        soup = BeautifulSoup(resp.text, "html.parser")
    except Exception as e:
        print(f"Corporate Staffing fetch error: {e}")
        return []

    jobs = []
    # Usually a list of job links inside <div class="job-listing"> or <article>
    cards = soup.select("article.job, div.job-listing, div.career-item")
    for card in cards:
        title_elem = card.select_one("h2, h3, a")
        if not title_elem:
            continue
        title = title_elem.get_text(strip=True)
        link_elem = card.select_one("a[href]")
        link = link_elem["href"] if link_elem else ""
        if link and not link.startswith("http"):
            link = "https://www.corporatestaffing.co.ke" + link
        # Corporate Staffing often lists just the job title and link; description might be on the detail page.
        # We'll take the surrounding text as minimal description, or leave it empty.
        description = card.get_text(strip=True)[:500]  # fallback
        date_posted = "unknown"  # rarely shown on listing
        jobs.append(
            {
                "title": title,
                "company": "Corporate Staffing",
                "link": link,
                "description": description,
                "date_posted": date_posted,
                "source": "corporatestaffing",
            }
        )
    return jobs


# -------------------------------------------------------------------
# 5. JOBWEB KENYA (static)
# -------------------------------------------------------------------
def scrape_jobweb():
    url = "https://www.jobwebkenya.com/jobs/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        resp = requests.get(url, headers=headers, timeout=30)
        soup = BeautifulSoup(resp.text, "html.parser")
    except Exception as e:
        print(f"Jobweb fetch error: {e}")
        return []

    jobs = []
    cards = soup.select("div.job-listing, div.job-item, article")
    for card in cards:
        title_elem = card.select_one("h2, h3, a.title")
        if not title_elem:
            continue
        title = title_elem.get_text(strip=True)
        link_elem = card.select_one("a[href]")
        link = link_elem["href"] if link_elem else ""
        if link and not link.startswith("http"):
            link = "https://www.jobwebkenya.com" + link
        company_elem = card.select_one(".company, .employer")
        company = company_elem.get_text(strip=True) if company_elem else "Unknown"
        desc_elem = card.select_one(".description, .excerpt")
        description = desc_elem.get_text(strip=True) if desc_elem else ""
        date_elem = card.select_one(".date, .posted")
        date_posted = date_elem.get_text(strip=True) if date_elem else "unknown"
        jobs.append(
            {
                "title": title,
                "company": company,
                "link": link,
                "description": description,
                "date_posted": date_posted,
                "source": "jobwebkenya",
            }
        )
    return jobs


# -------------------------------------------------------------------
# MASTER FUNCTION
# -------------------------------------------------------------------
def scrape_all_jobs():
    """
    Returns a list of job dicts from all Kenyan boards.
    """
    all_jobs = []
    print("Scraping Fuzu...")
    all_jobs.extend(scrape_fuzu())
    time.sleep(random.uniform(2, 5))
    print("Scraping Brighter Monday...")
    all_jobs.extend(scrape_brightermonday())
    time.sleep(random.uniform(2, 5))
    print("Scraping Jobmag...")
    all_jobs.extend(scrape_jobmag())
    time.sleep(random.uniform(1, 3))
    print("Scraping Corporate Staffing...")
    all_jobs.extend(scrape_corporate_staffing())
    time.sleep(random.uniform(1, 3))
    print("Scraping Jobweb Kenya...")
    all_jobs.extend(scrape_jobweb())
    return all_jobs


# For testing:
if __name__ == "__main__":
    jobs = scrape_all_jobs()
    print(f"Total jobs scraped: {len(jobs)}")
    for j in jobs[:5]:
        print(j["title"], "-", j["company"])
