"""
Generates 50 synthetic emails into a .mbox file.
Run once: python data/generate_emails.py
"""
import mailbox
from email.message import EmailMessage
from datetime import datetime, timedelta
import random

SENDERS = [
    "boss@company.com",
    "mom@gmail.com",
    "landlord@apt.com",
    "amazon@amazon.com",
    "professor@uni.edu",
    "bank@chase.com",
]

TEMPLATES = [
    ("boss@company.com", "Q3 budget review",
     "Hi, please review the Q3 budget by Friday. We're 15% over on cloud "
     "spend, mostly GCP. Need to discuss cost optimization at our next 1:1."),
    ("landlord@apt.com", "Rent increase notice",
     "Your rent will increase from $2400 to $2550 starting next month. "
     "Please sign the new lease by the 15th."),
    ("amazon@amazon.com", "Order shipped",
     "Your order of mechanical keyboard ($129.99) has shipped. "
     "Tracking number 1Z999AA10123456784."),
    ("professor@uni.edu", "Final exam date",
     "The final exam for CS6200 is December 12th at 2pm in room 204. "
     "Bring your laptop and student ID."),
    ("bank@chase.com", "November statement available",
     "Your November statement is ready. Balance: $1,247.83. "
     "Payment due December 5th."),
    ("mom@gmail.com", "Family dinner Sunday",
     "Don't forget Sunday dinner at 6pm. Bring the dessert you promised."),
    ("boss@company.com", "Performance review scheduled",
     "Your annual review is scheduled for next Tuesday at 3pm."),
    ("amazon@amazon.com", "Package delivered",
     "Your package was delivered to the front door at 2:34pm."),
]


def main():
    mbox = mailbox.mbox("data/emails.mbox")
    mbox.clear()

    for i in range(50):
        sender, subject, body = random.choice(TEMPLATES)
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = sender
        msg["To"] = "you@example.com"
        msg["Date"] = (
            datetime.now() - timedelta(days=random.randint(0, 90))
        ).strftime("%a, %d %b %Y %H:%M:%S +0000")
        msg.set_content(body + f"\n\n[Email reference #{i}]")
        mbox.add(msg)

    mbox.flush()
    print(f"Generated 50 emails in data/emails.mbox")

if __name__ == "__main__":
    main()