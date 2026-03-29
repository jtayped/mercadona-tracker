import time
import schedule
import logging
import argparse
from src.db import init_db
from src.scraper import scrape_daily_catalog

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def job():
    logging.info("Starting scheduled scraper job...")
    scrape_daily_catalog(test_mode=False)
    logging.info("Scraper job finished successfully!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-run", action="store_true", help="Run the Scraper immediately in Test Mode without daemonizing.")
    args = parser.parse_args()
    
    # Ensure Tables / Hypertables exist
    init_db()
    
    if args.test_run:
        logging.info("Executing TEST RUN iteration...")
        scrape_daily_catalog(test_mode=True)
        logging.info("Test run completed. Exiting.")
        exit(0)

    # Schedule the job every day at 02:00
    schedule.every().day.at("02:00").do(job)
    
    logging.info("Daemon started. Waiting for 02:00 AM to begin scraping routine...")
    while True:
        schedule.run_pending()
        time.sleep(60)
