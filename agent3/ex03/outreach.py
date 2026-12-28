"""Generate original and revised outreach drafts for each profile."""
from html import escape
import os
import re
import sys

import json
import urllib.request
import urllib.error


# ============================================================
# Configuration
# ============================================================

GROQ_URL   = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
TEMPERATURE    = 0.1   # Low enough for consistent tone, enough for natural writing
MAX_TOKENS     = 1500   # Emails must be short: 5 to 8 lines

SCRIPT_DIR              = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE        = os.path.join(SCRIPT_DIR, "index.html")
HTML_EMAILS_PLACEHOLDER = "<!-- CLIENT_EMAILS -->"
CLIENTS_FILE            = os.path.join(SCRIPT_DIR, "clients.txt")


# ============================================================
# HTML template
# ============================================================

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Outreach Emails</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Sales Outreach</p>
            <h1 class="publication-name">Prospect Emails</h1>
            <p class="publication-tagline">Original and revised drafts</p>
        </div>
    </header>

    <main class="container">
        <div class="emails-list">
            <!-- CLIENT_EMAILS -->
        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 3x0 &mdash; Feed the Machine &mdash; Discovery Piscine AI</p>
    </footer>

    <script>
        const list = document.querySelector(".emails-list");
        if (list && list.children.length === 0) {
            list.innerHTML = '<p class="empty-state">Run outreach.py to see outreach emails here.</p>';
        }
    </script>
</body>
</html>
"""


# ============================================================
# Load .env
# ============================================================

def load_env() -> None:
    """Load key=value pairs from .env into os.environ."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    candidates = [
        os.path.join(script_dir, ".env"),
        os.path.join(parent_dir, ".env"),
    ]

    filepath = None
    for candidate in candidates:
        if os.path.exists(candidate):
            filepath = candidate
            break

    if filepath is None:
        print()
        print("  [ERROR] .env file not found.")
        print()
        print("  Create a file named '.env' in one of these folders:")
        print(f"    - {script_dir}/")
        print(f"    - {parent_dir}/")
        print()
        print("  Add this line inside it:")
        print()
        print("         GROQ_API_KEY=your_key_here")
        print()
        print("  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                print(f"  [WARNING] .env line {line_number} is not valid. Skipping.")
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# Validate API key
# ============================================================

def get_api_key() -> str:
    """Read and validate the Groq API key."""
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key or key == "your_key_here":
        print()
        print("  [ERROR] GROQ_API_KEY is missing or still set to the placeholder.")
        print("  Open .env and set your real key.")
        print("  Get a free key at: https://console.groq.com")
        print("  Need help? Ask a member of the organisation.")
        print()
        sys.exit(1)
    return key


# ============================================================
# Groq API call
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """
    Send a system prompt and a user prompt to the AI via Groq.
    Returns the response as a plain string.

    Temperature is intentionally low here (0.4).
    Sales emails need a consistent, professional tone.
    Creativity is less important than reliability.
    """
    api_key = get_api_key()

    payload = json.dumps({
        "model":    GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user",   "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens":  MAX_TOKENS,
    }).encode("utf-8")

    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type":  "application/json",
            "User-Agent":    "python-urllib/3",
        },
    )

    print()
    print("  Sending your prompt to the AI...")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data    = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        status = e.code
        body   = e.read().decode("utf-8")

        if status == 401:
            print()
            print("  [ERROR] Authentication failed (HTTP 401).")
            print("  Your API key is invalid or has been revoked.")
            print("  Go to https://console.groq.com and check your key.")
            print()
        elif status == 429:
            print()
            print("  [ERROR] Too many requests too quickly (HTTP 429).")
            print("  Wait 60 seconds and try again.")
            print()
        else:
            print()
            print(f"  [ERROR] Unexpected API response (HTTP {status}).")
            print(f"  Details: {body}")
            print()
            print("  If this keeps happening, ask a member of the organisation for help.")
            print()
        sys.exit(1)
    except OSError:
        print()
        print("  [ERROR] Could not connect to api.groq.com.")
        print("  Check your internet connection and try again.")
        print()
        sys.exit(1)

    print("  Response received.")
    print()

    return content


# ============================================================
# Read client profiles from file
# ============================================================

def load_clients(filepath: str = CLIENTS_FILE) -> list:
    """
    Read client profiles from a text file.
    Profiles are separated by '---' on its own line.
    Returns a list of profile strings.
    """
    if not os.path.exists(filepath):
        print()
        print(f"  [ERROR] '{filepath}' not found.")
        print(f"  Make sure '{filepath}' is in the same folder as outreach.py.")
        print("  If you need help, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    raw_chunks = re.split(r'^---$', content, flags=re.MULTILINE)
    clients = []
    for chunk in raw_chunks:
        clean_lines = [l for l in chunk.split('\n') if not l.strip().startswith('#')]
        clean = '\n'.join(clean_lines).strip()
        if clean:
            clients.append(clean)

    if not clients:
        print(f"  [ERROR] No client profiles found in '{filepath}'.")
        sys.exit(1)

    return clients


# ============================================================
# Generate index.html
# ============================================================

def generate_html(emails: list, html_file: str = HTML_OUTPUT_FILE) -> None:
    """
    Generate index.html from the embedded template with injected emails.
    The file is regenerated from scratch on each run.
    """
    html_emails = []
    for number, version, email in emails:
        lines = "".join(f"<p>{escape(line)}</p>" for line in email.splitlines() if line.strip())
        html_emails.append(
            f'<div class="email-card">'
            f'<div class="email-number">Client {number} — {escape(version)}</div>'
            f'{lines}</div>'
        )

    html = HTML_TEMPLATE.replace(HTML_EMAILS_PLACEHOLDER, "\n".join(html_emails))
    with open(html_file, "w", encoding="utf-8") as output:
        output.write(html)
    print(f"{len(emails)} emails written to {html_file}")


SYSTEM_PROMPT = """
You are a professional sales representative at a software company.
Write concise, natural, and personalized outreach emails.

Strictly follow these rules:
- Use only facts explicitly stated in the provided client profile.
- Never invent client information, product features, benefits, or outcomes.
- Never assume previous conversations, purchasing intentions, or responsibilities.
- Never introduce locations, deadlines, or challenges not explicitly provided.
- Treat unknown fields as unavailable information.
- Never mention missing data, incomplete profiles, or CRM records.
- Address the contact by name when available.
- Use a neutral greeting when the contact is unknown.
- Reference at least two specific profile details when available.
- Adapt your wording and approach to each client's individual situation.
- Write exactly five non-empty lines, including the greeting.
- End with a clear call to action.
- Do not include a subject, signature, placeholders, or blank lines.
- Return only the email in plain text.
- Never use "You mentioned", "You told us", or "As we discussed".
- Never infer intentions or motivations from past actions.
- Never interpret historical evaluations as evidence of current purchasing interest.
"""

UNCERTAINTY_ADDITION = """
The client's information may be outdated.
Naturally acknowledge this possibility by asking whether their stated
challenges, priorities, or responsibilities are still relevant.
Avoid presenting potentially outdated information as confirmed current facts.
Never assume the contact was previously a decision-maker.

If no client information is available, ask about their current priorities
and who would be the appropriate person to contact.

Express uncertainty through natural conversational questions.
Do not include apologies, disclaimers, or references to outdated records.
"""

USER_PROMPT_TEMPLATE = """
Here is the client profile:

{client_profile}

Write a personalized outreach email based exclusively on this profile.

For profiles with sufficient information:
- Reference at least two explicitly provided details.
- Focus on the client's specific challenges and objectives.
- Adapt the opening and call to action to their situation.
- Do not propose product capabilities or potential benefits.

For profiles with insufficient information:
- Start with a neutral greeting.
- Briefly introduce yourself as a software sales representative.
- Ask open-ended questions about their needs and priorities.
- Ask for the appropriate contact without assuming their responsibilities.

Make every email feel individually written.
Verify that every factual statement is supported by the profile.
Follow the five-line format and end with a clear call to action.
"""


if __name__ == "__main__":
    load_env()
    clients = load_clients()
    emails = []
    for number, profile in enumerate(clients, start=1):
        user_prompt = USER_PROMPT_TEMPLATE.format(client_profile=profile)
        for version, prompt in [
            ("Original", SYSTEM_PROMPT),
            ("Updated", SYSTEM_PROMPT + UNCERTAINTY_ADDITION),
        ]:
            result = call_ai(prompt, user_prompt)
            if not result:
                sys.exit(f"No email returned for client {number} ({version}).")
            emails.append((number, version, result))
    generate_html(emails)
