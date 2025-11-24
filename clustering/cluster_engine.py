import re
from collections import defaultdict

def cluster_emails(emails):
    clusters = defaultdict(list)

    for email in emails:
        sender = email['sender'].lower()
        subject = email['subject'].lower()
        snippet = email['snippet'].lower()

        if "unsubscribe" in snippet or "newsletter" in subject:
            clusters["newsletters"].append(email)
        elif "receipt" in subject or "payment" in snippet:
            clusters["receipts"].append(email)
        elif re.search(r'verify|activation|confirm', subject):
            clusters["verifications"].append(email)
        elif re.search(r'linkedin|facebook|instagram|twitter', sender):
            clusters["social"].append(email)
        elif re.search(r'no-reply|noreply|automated', sender):
            clusters["auto-senders"].append(email)
        else:
            clusters["uncategorized"].append(email)

    result = []
    for category, items in clusters.items():
        result.append({
            "category": category,
            "count": len(items),
            "examples": items[:5]  # Just a preview
        })

    return result

