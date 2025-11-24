from playwright.sync_api import TimeoutError as PlaywrightTimeout
import time

def scrape_inbox(page):
    print("📥 Scraping inbox...")
    page.wait_for_selector("div.item-container-wrapper", timeout=50000)
    page.wait_for_selector("span[data-testid='message-column:sender-address']", timeout=10000)
    items = page.query_selector_all("div[data-testid^='message-item:']")

    emails = []
    for item in items:
        try:
            subject_testid = item.get_attribute("data-testid") or ""
            subject = subject_testid.split(":", 1)[-1].strip() if ":" in subject_testid else ""

            sender_span = item.query_selector("span[data-testid='message-column:sender-address']")
            sender = sender_span.get_attribute("title") if sender_span else ""

            emails.append({
                "sender": sender if sender else "Unknown",
                "subject": subject if subject else "No Subject",
                "snippet": subject  # fallback for snippet
            })

        except Exception as e:
            print(f"⚠️  Skipped 1 item: {e}")
            continue

    print(f"✅ Scraped {len(emails)} emails.")
    return emails


def scrape_folders(page):
    print("📁 Scraping available folders...")
    folders = []

    try:
        folder_elements = page.query_selector_all("a.navigation-link div.text-ellipsis")

        for el in folder_elements:
            name = el.inner_text().strip()
            if name and name.lower() not in ["folder", ""]:  # skip label text like "Folder"
                folders.append(name)

    except Exception as e:
        print(f"❌ Folder scrape failed: {e}")

    print(f"📂 Found folders: {folders}")
    return folders

