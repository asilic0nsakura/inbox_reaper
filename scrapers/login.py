import os

from playwright.sync_api import sync_playwright

SESSION_PATH = "proton_state.json"

def login_to_proton():
    p = sync_playwright().start()
    browser = p.chromium.launch(headless=False)

    try:
        if os.path.exists(SESSION_PATH):
            print("🔁 Loading existing session...")
            context = browser.new_context(storage_state=SESSION_PATH)
            page = context.new_page()
            page.goto("https://mail.proton.me/u/0/inbox")
        else:
            print("🔐 No session found. Launching manual login...")
            context = browser.new_context()
            page = context.new_page()
            page.goto("https://mail.proton.me/login")

            input("⏸ Manually log in, solve CAPTCHA/2FA, then press Enter once inbox is fully visible...")
            context.storage_state(path=SESSION_PATH)
            print("✅ Session saved to proton_state.json")

        return browser, page

    except Exception as e:
        print(f"❌ Login failed: {e}")
        browser.close()
        raise

