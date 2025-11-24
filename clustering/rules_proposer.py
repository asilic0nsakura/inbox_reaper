def propose_rules(clusters):
    rules = []

    for cluster in clusters:
        category = cluster['category']
        count = cluster['count']

        if category == "newsletters":
            rules.append({
                "action": "delete",
                "criteria": {"snippet_contains": "unsubscribe"},
                "count": count
            })
        elif category == "receipts":
            rules.append({
                "action": "archive",
                "criteria": {"subject_contains": "receipt"},
                "label": "Receipts",
                "count": count
            })
        elif category == "verifications":
            rules.append({
                "action": "archive",
                "criteria": {"subject_contains": "verify"},
                "label": "Verifications",
                "count": count
            })
        elif category == "social":
            rules.append({
                "action": "move",
                "criteria": {"sender_contains": "linkedin"},
                "target_folder": "Social",
                "count": count
            })
        elif category == "auto-senders":
            rules.append({
                "action": "archive",
                "criteria": {"sender_contains": "no-reply"},
                "label": "Automated",
                "count": count
            })

    return rules

