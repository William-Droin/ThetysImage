import smtplib
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

# =========================
# 1. YOUR EMAIL SETTINGS
# =========================

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

SENDER_EMAIL = "wdroin2@gmail.com"
SENDER_NAME = "Villa Téthys"

# For Gmail, use a Google App Password, not your normal Gmail password.
# For iCloud, use an app-specific password from Apple ID settings.
SENDER_PASSWORD = "giqq jefz oidx ruez"


# =========================
# 2. RECIPIENTS
# =========================

RECIPIENTS = [
    "wdroin@me.com",
    "dimitridroin@gmail.com",
    "q.gadret@gmail.com",
    "Carine.even@gmail.com",
    "emmamichaud97@gmail.com",
    "florencedroin@me.com"
]

# =========================
# 3. EMAIL CONTENT
# =========================

SUBJECT = "100 ans de la Villa Téthys"

PLAIN_TEXT_FALLBACK = """
Vous êtes convié aux 100 ans de la Villa Téthys.

Samedi 26 juin 2027
À partir de 19h
19 Avenue de la Plage, Le Moulleau

Merci de répondre via le formulaire :
https://forms.gle/QLp4stwKmvcPReMT6
"""

# Reads invitation.html from the same folder as this Python script
SCRIPT_FOLDER = Path(__file__).parent
HTML_FILE = SCRIPT_FOLDER / "mail.html"

HTML_BODY = HTML_FILE.read_text(encoding="utf-8")


# =========================
# 4. SEND EMAILS
# =========================

def send_email(to_email: str):
    msg = EmailMessage()

    msg["From"] = formataddr((SENDER_NAME, SENDER_EMAIL))
    msg["To"] = to_email
    msg["Subject"] = SUBJECT

    msg.set_content(PLAIN_TEXT_FALLBACK)
    msg.add_alternative(HTML_BODY, subtype="html")

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)

    print(f"Sent to {to_email}")


def main():
    if not HTML_FILE.exists():
        raise FileNotFoundError(f"Could not find HTML file: {HTML_FILE}")

    for recipient in RECIPIENTS:
        try:
            send_email(recipient)
        except Exception as e:
            print(f"Failed to send to {recipient}: {e}")


if __name__ == "__main__":
    main()


vllm bench serve \
  --backend openai-chat \
  --base-url http://127.0.0.1:18000 \
  --endpoint /v1/chat/completions \
  --model nvidia/MiniMax-M2.7-NVFP4 \
  --dataset-name random \
  --num-prompts 20 \
  --random-input-len 32240 \
  --random-output-len 2560 \
  --request-rate inf \
  --max-concurrency 12 \
  --percentile-metrics ttft,tpot,itl,e2el \
  --metric-percentiles 50,90,95,99 \
  --save-result \
  --result-dir ./bench_results

tail -n 200 /var/log/portal/vllm.log