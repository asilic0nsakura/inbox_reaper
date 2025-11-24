import os
import sys
import json
import datetime

from dotenv import load_dotenv
from scrapers.login import login_to_proton
from scrapers.inbox import scrape_inbox, scrape_folders
from ai.llm_client import send_emails_to_llm
from ai.response_parser import parse_llm_response
from actions.bulk_actions import perform_actions

load_dotenv()
DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"

def main():
    # Reset session if requested
    if "--reset-session" in sys.argv and os.path.exists("proton_state.json"):
        os.remove("proton_state.json")
        print("🧼 Cleared saved login session.")

    print("🔐 Loading existing session..." if os.path.exists("proton_state.json") else "🔐 Starting new session...")
    browser, page = login_to_proton()

    # Scrape inbox and folders
    emails = scrape_inbox(page) or []
    folders = scrape_folders(page) or []

    # Save raw scraped emails
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    with open(f"output/raw_emails_{timestamp}.json", "w") as f:
        json.dump(emails, f, indent=2)

    # Call LLM with triage prompt
    response = send_emails_to_llm(emails, folders)
    with open(f"output/raw_response_{timestamp}.json", "w") as f:
        json.dump(response, f, indent=2)

    rules = parse_llm_response(response)
    with open(f"output/actions_plan_{timestamp}.json", "w") as f:
        json.dump(rules, f, indent=2)

    # Print summary
    print("\n🧹 Suggested Cleanup Plan:")
    for r in rules:
        print(f"🔸 {r['action'].upper()} {r['count']} emails matching {r['criteria']}")

    if input("\nProceed with these actions? (y/n): ").lower() == "y":
        perform_actions(page, rules, dry_run=DRY_RUN)
    else:
        print("❎ Dry run only. No changes made.")

    browser.close()

if __name__ == "__main__":
    main()

