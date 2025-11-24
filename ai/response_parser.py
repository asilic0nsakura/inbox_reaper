import json

def parse_llm_response(response):
    try:
        content = response["choices"][0]["message"]["content"]
        print("🧠 Raw model content:\n", content)

        # Strip markdown fences
        if content.startswith("```json"):
            content = content.replace("```json", "").replace("```", "").strip()

        rules = json.loads(content)

        # Ensure we always work with a list
        if isinstance(rules, dict):
            rules = [rules]

        # Normalize criteria values
        for rule in rules:
            criteria = rule.get("criteria", {})
            for key, value in criteria.items():
                if value == "undefined":
                    print(f"⚠️  Warning: {key} had 'undefined' as value — skipping.")
                    criteria[key] = []
                elif not isinstance(value, list):
                    criteria[key] = [value]
            rule["criteria"] = criteria

        return rules

    except Exception as e:
        print(f"❌ Error parsing AI response: {e}")
        return []

