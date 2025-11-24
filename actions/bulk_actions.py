from collections import defaultdict

def matches_criteria(text, criteria):
    for val in criteria.values():
        if isinstance(val, str):
            if val.lower() not in text.lower():
                return False
        elif isinstance(val, list):
            if not any(v.lower() in text.lower() for v in val):
                return False
    return True

def perform_actions(page, rules, dry_run=False):
    items = page.query_selector_all("div[data-testid^='message-item:']")

    # Grouped action summary
    action_summary = defaultdict(lambda: {"count": 0, "rules": 0})
    for rule in rules:
        count = rule.get("count", 0)
        if count:
            action_summary[rule["action"].upper()]["count"] += count
            action_summary[rule["action"].upper()]["rules"] += 1

    print("\n📦 Action Summary (Planned):")
    for action, summary in action_summary.items():
        icon = {"MOVE": "📂", "ARCHIVE": "📦", "DELETE": "🗑️"}.get(action, "🔧")
        print(f"{icon} {action}: {summary['count']} emails across {summary['rules']} rules")

    for rule in rules:
        action = rule.get("action")
        folder = rule.get("folder")
        criteria = rule.get("criteria", {})
        matched = []

        for item in items:
            try:
                # Extract sender
                sender_el = item.query_selector("span[data-testid='message-column:sender-address']")
                sender = sender_el.get_attribute("title").lower() if sender_el else ""

                # Extract subject
                subject_testid = item.get_attribute("data-testid") or ""
                subject = subject_testid.split(":", 1)[-1].strip().lower() if ":" in subject_testid else ""

                # Match rule criteria
                match = True
                for field, values in criteria.items():
                    if not isinstance(values, list):
                        values = [values]  # Coerce string → list

                    text = ""
                    if field == "sender_contains":
                        text = sender
                    elif field == "subject_contains":
                        text = subject
                    elif field == "snippet_contains":
                        text = subject  # fallback to subject again

                    if not any(kw.lower() in text for kw in values):
                        match = False
                        break

                if match:
                    matched.append(item)

            except Exception as e:
                print(f"⚠️ Error checking message match: {e}")
                continue

        print(f"\n📌 Rule: {action.upper()} {len(matched)} emails matched.")

        if dry_run:
            for m in matched:
                print("📝 [DRY RUN] Matched one email")
            continue

        for item in matched:
            try:
                checkbox = item.query_selector("input[type='checkbox']")
                if checkbox:
                    checkbox.click()
            except Exception as e:
                print(f"❌ Error selecting email: {e}")

        # Trigger the action
        try:
            if matched:
                if action == "delete":
                    delete_btn = page.query_selector('button[data-testid="toolbar:movetotrash"]')
                    delete_btn.click() if delete_btn else print("❌ Delete button not found")

                elif action == "archive":
                    archive_btn = page.query_selector('button[data-testid="toolbar:movetoarchive"]')
                    archive_btn.click() if archive_btn else print("❌ Archive button not found")

                elif action == "move" and folder:
                    more_btn = page.query_selector("button[data-testid='toolbar:more']")
                    if more_btn:
                        more_btn.click()
                        page.wait_for_selector("div[role='menu']")
                        # Dynamically build the folder testid
                        folder_testid = f"folder-dropdown:folder-{folder}"
                        target = page.query_selector(f"[data-testid='{folder_testid}']")
                        if target:
                            target.click()
                            apply_btn = page.query_selector("button[data-testid='move-dropdown:apply']")
                            if apply_btn:
                                apply_btn.click()
                            else:
                                print(f"⚠️ Couldn't find Apply button for move")
                        else:
                            print(f"⚠️ Couldn't find target folder: {folder}")

                page.wait_for_timeout(1000)

        except Exception as e:
            print(f"❌ Error performing action '{action}': {e}")

