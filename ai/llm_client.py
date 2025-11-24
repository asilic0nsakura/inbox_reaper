import os
import requests
from dotenv import load_dotenv

load_dotenv()

LLM_API_URL = os.getenv("LLM_API_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")

def send_emails_to_llm(emails, folders):
    prompt = build_prompt(emails, folders)

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LLM_API_KEY}" if LLM_API_KEY else ""
    }

    response = requests.post(
        LLM_API_URL,
        headers=headers,
        json={
            "model": LLM_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an inbox triage assistant. Your job is to classify emails into cleanup actions."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
    )

    return response.json()

def build_prompt(emails, folders):
    sample_texts = []
    for email in emails[:50]:  # limit for token space
        sample_texts.append(
            f"From: {email['sender']}\nSubject: {email['subject']}\nSnippet: {email['snippet']}"
        )

    joined_emails = "\n\n".join(sample_texts)
    joined_folders = ", ".join(folders)

    return f"""
You are an inbox triage assistant. Classify emails into actionable categories like 'delete', 'archive', or 'move'.
Available folders to move to: {joined_folders}

Provide JSON with fields: action, folder (if move), and criteria (sender_contains, subject_contains, snippet_contains), plus a count of how many emails match.

Sample emails:
{joined_emails}

Respond with ONLY valid JSON — no markdown or explanation.
"""

