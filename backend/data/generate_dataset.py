"""
generate_dataset.py - Generates 200-row synthetic email training dataset.
Run once: python data/generate_dataset.py
Columns: subject, body, category, priority, sentiment, reply_intent
"""
import csv, random, os
random.seed(42)

TEMPLATES = {
    "Work": [
        ("Project {project} deadline update",
         "Hi team, the deadline for {project} is approaching fast. We need to finalize deliverables by end of week. "
         "Please ensure all tasks are documented. Let me know if you need support. Thanks.",
         "Urgent", "Neutral", "Follow-up"),
        ("Meeting reschedule request",
         "Hi, I need to reschedule our meeting planned for tomorrow due to a conflict. "
         "Can we move it to Thursday at 3 PM? Please confirm your availability. Apologies for the inconvenience.",
         "Urgent", "Neutral", "Confirmation"),
        ("Q{q} report ready for review",
         "Hello, the Q{q} financial report is ready on the shared drive. Please review before Friday's board meeting "
         "and share feedback by Thursday EOD. The report covers revenue, expenses, and growth metrics.",
         "Not Urgent", "Positive", "Follow-up"),
        ("New HR policy update",
         "Dear all, we are updating our remote work policy effective next month. Employees may work from home 3 days/week. "
         "Please read the attached policy document and acknowledge receipt by replying to this email.",
         "Not Urgent", "Neutral", "Confirmation"),
        ("Urgent: Server downtime scheduled",
         "URGENT: Our primary server will undergo maintenance Saturday 2 AM to 6 AM. All services will be unavailable. "
         "Please plan accordingly and inform your teams. Backup systems will be active. Contact IT for concerns.",
         "Urgent", "Neutral", "Confirmation"),
        ("Performance review reminder",
         "Annual performance reviews are due next Friday. Please complete your self-assessment form and submit to HR by Thursday. "
         "Your manager will schedule a 1-on-1 to discuss goals and achievements.",
         "Not Urgent", "Neutral", "Follow-up"),
        ("Budget approval needed for {project}",
         "Hi, we need your approval on the budget proposal for {project}. Estimated cost is $45,000 covering infrastructure, "
         "staffing, and tools. Please review and respond by Monday to stay on schedule.",
         "Urgent", "Neutral", "Request for more details"),
        ("Team outing planning next month",
         "Hi everyone! We are planning a team outing next month. Please fill out the quick poll to share your preference. "
         "This will be a great opportunity to bond outside of work. Looking forward to a fun day!",
         "Not Urgent", "Positive", "Confirmation"),
    ],
    "Personal": [
        ("Weekend plans?",
         "Hey! Are you free this weekend? A few of us are planning a hike on Saturday morning. "
         "Let me know if you want to join! We can carpool from the usual spot. Bring snacks!",
         "Not Urgent", "Positive", "Confirmation"),
        ("Happy Birthday!",
         "Wishing you a very happy birthday! Hope you have an amazing day filled with joy. "
         "We should celebrate soon — dinner on me! Let me know when you're free. Many happy years ahead!",
         "Not Urgent", "Positive", "Thank you response"),
        ("Family reunion next month",
         "Hi! The family reunion is scheduled for next month at Grandma's house. "
         "Please confirm your attendance and let us know if you need help with travel arrangements.",
         "Not Urgent", "Positive", "Confirmation"),
        ("Moving to a new apartment",
         "Hey, I'm moving to a new apartment next weekend and could use some help with the heavy lifting. "
         "I'll order pizza for everyone who helps! Let me know if you can make it.",
         "Not Urgent", "Positive", "Follow-up"),
        ("Book recommendation",
         "Hi! I just finished Atomic Habits by James Clear and thought you'd love it. "
         "It completely changed how I think about building habits. Let me know if you want to borrow my copy.",
         "Not Urgent", "Positive", "Thank you response"),
        ("Can you help me with something?",
         "Hey, I was hoping you could review my resume. I'm applying for a few positions and would love a second opinion. "
         "It won't take long — maybe 20 minutes. Let me know when you have time. Thanks!",
         "Not Urgent", "Neutral", "Request for more details"),
        ("Catching up soon?",
         "It's been ages since we caught up! I'm visiting the city next week and would love to grab coffee. "
         "Let me know what works for you. Really looking forward to seeing you!",
         "Not Urgent", "Positive", "Confirmation"),
        ("Sorry I missed your call",
         "Hi, I'm sorry I missed your call — I was in a meeting. "
         "Please call back this evening or send me a message. Hope everything is okay!",
         "Not Urgent", "Neutral", "Apology"),
    ],
    "Promotional": [
        ("50% OFF Flash Sale ends tonight!",
         "Don't miss our biggest sale! Get 50% off all products for the next 24 hours. "
         "Use code SAVE50 at checkout. Limited stock available. Offer expires at midnight!",
         "Not Urgent", "Positive", "Follow-up"),
        ("Exclusive Member Offer: Free Shipping This Week",
         "As a valued member, you get FREE shipping on all orders this week — no minimum purchase. "
         "Browse our latest collection and enjoy hassle-free delivery. Offer valid until Sunday!",
         "Not Urgent", "Positive", "Thank you response"),
        ("New arrivals just dropped!",
         "Our latest collection is here! Check out the newest styles in our summer lineup. "
         "From casual wear to formal attire, we have something for everyone. Early access for premium members.",
         "Not Urgent", "Positive", "Follow-up"),
        ("Your cart is waiting — Complete your purchase",
         "You left items in your cart! Complete your purchase today and get 10% off with code CART10. "
         "Your items are selling fast — we can't guarantee availability. Offer valid 48 hours.",
         "Not Urgent", "Neutral", "Follow-up"),
        ("Refer a friend and earn $20",
         "Share our service with friends and earn $20 for every referral who signs up. "
         "Your friend gets a welcome discount too! Start referring now using your unique link in the app.",
         "Not Urgent", "Positive", "Thank you response"),
        ("Upgrade to Premium — First month free",
         "Unlock all premium features free for your first month! Ad-free experience, priority support, exclusive content. "
         "No credit card required. Cancel anytime. Upgrade now!",
         "Not Urgent", "Positive", "Follow-up"),
        ("Holiday gift guide is live!",
         "Not sure what to gift? Our holiday gift guide has perfect gifts for everyone on your list. "
         "Free wrapping on orders above $50. Shop early to avoid delays!",
         "Not Urgent", "Positive", "Follow-up"),
        ("Survey: Tell us what you think and win!",
         "Complete a quick 2-minute survey and enter a draw to win a $100 gift card. "
         "Your insights help us serve you better. Click the link to start. Thank you for your time!",
         "Not Urgent", "Positive", "Thank you response"),
    ],
    "Spam": [
        ("You have won $1,000,000! Claim now",
         "Congratulations! You have been selected as our lucky winner of ONE MILLION DOLLARS. "
         "Click the link to claim your prize and provide your bank details. Act now before it expires!",
         "Urgent", "Positive", "Rejection"),
        ("Urgent: Verify your account or it will be deleted",
         "Your account is at risk of permanent deletion due to suspicious activity. "
         "Click here immediately to verify your identity. Failure to act within 24 hours results in suspension.",
         "Urgent", "Negative", "Rejection"),
        ("Make $5000 per week working from home",
         "Are you tired of your 9-to-5? Join thousands earning $5000+ per week from home. "
         "No skills or experience needed. Sign up today for our free starter kit. Limited spots!",
         "Not Urgent", "Positive", "Rejection"),
        ("Your package could not be delivered",
         "We tried to deliver your package but failed. Click below to reschedule and confirm your address. "
         "A small fee of $2.99 is required to process redelivery. Act within 48 hours.",
         "Urgent", "Neutral", "Rejection"),
        ("Hot singles in your area want to meet you",
         "Meet amazing singles near you! Thousands are waiting to connect. "
         "Join free for 7 days — no subscription required. Find your perfect match now.",
         "Not Urgent", "Positive", "Rejection"),
        ("Your PayPal account has been limited",
         "We detected unusual activity in your PayPal account. Your account has been limited. "
         "Verify your information immediately to restore full access using the link below.",
         "Urgent", "Negative", "Rejection"),
        ("Secret investment tips from billionaires",
         "The rich don't want you to know this! Our experts uncovered investment strategies used by billionaires. "
         "Get access to our private newsletter for $9.99/month. Cancel anytime. Join 50,000 subscribers!",
         "Not Urgent", "Positive", "Rejection"),
        ("Free iPhone 15 giveaway — You are selected!",
         "You have been randomly selected to receive a FREE iPhone 15! Complete a short survey and pay shipping. "
         "Only 3 units left. Claim yours before midnight or lose this offer forever!",
         "Urgent", "Positive", "Rejection"),
    ],
    "Support": [
        ("Issue with my order #{order}",
         "Hello, I placed order #{order} last week and it has still not arrived. "
         "The tracking page shows it has been stuck at the warehouse for 3 days. Please investigate and update me.",
         "Urgent", "Negative", "Apology"),
        ("Cannot log into my account",
         "Hi, I have been unable to log into my account for 2 days. I reset my password but still get errors. "
         "I tried different browsers and cleared cache. Please help me resolve this issue urgently.",
         "Urgent", "Negative", "Request for more details"),
        ("Request for refund on order #{order}",
         "I would like a full refund for order #{order}. The product was damaged and not as described. "
         "Photos of the damage are attached. Please process the refund to my original payment method.",
         "Urgent", "Negative", "Apology"),
        ("How do I upgrade my subscription?",
         "Hi, I am on the basic plan and would like to upgrade to premium. "
         "Could you explain the steps and whether my billing cycle will be affected? Will I lose any existing data?",
         "Not Urgent", "Neutral", "Request for more details"),
        ("Billing discrepancy on my account",
         "Dear support, I noticed an unexpected charge of $45.99 on my account — my plan should cost $19.99. "
         "Please investigate this discrepancy and issue a refund if this was charged in error.",
         "Urgent", "Negative", "Request for more details"),
        ("Feature request: Dark mode support",
         "Hello! I love using your app. I wanted to suggest adding a dark mode option to the interface. "
         "Many users find it easier on the eyes at night. Looking forward to seeing this in a future update!",
         "Not Urgent", "Positive", "Thank you response"),
        ("App crashes when uploading files",
         "Hi, I experience a consistent crash when uploading files larger than 10 MB on both Android and iOS. "
         "I am on version 3.2.1. This is critical for my workflow. Please fix this in the next update.",
         "Urgent", "Negative", "Apology"),
        ("Thank you for the great service!",
         "I wanted to thank your support team for resolving my issue so quickly. "
         "The agent was extremely helpful and professional. I will definitely recommend you to friends and colleagues.",
         "Not Urgent", "Positive", "Thank you response"),
    ],
}

PROJECTS = ["Alpha", "Beta", "Phoenix", "Orion", "Titan"]
QUARTERS = ["1", "2", "3", "4"]
ORDERS = ["ORD-1023", "ORD-4591", "ORD-7812", "ORD-2234", "ORD-9901"]


def fill(text):
    text = text.replace("{project}", random.choice(PROJECTS))
    text = text.replace("{q}", random.choice(QUARTERS))
    text = text.replace("{order}", random.choice(ORDERS))
    return text


def generate_dataset(num_rows=200):
    rows = []
    cats = list(TEMPLATES.keys())
    per_cat = num_rows // len(cats)
    for cat in cats:
        templates = TEMPLATES[cat]
        for i in range(per_cat):
            s, b, pr, se, ri = templates[i % len(templates)]
            rows.append({
                "subject": fill(s), "body": fill(b),
                "category": cat, "priority": pr,
                "sentiment": se, "reply_intent": ri,
            })
    random.shuffle(rows)
    return rows


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "emails.csv")
    rows = generate_dataset(200)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["subject","body","category","priority","sentiment","reply_intent"])
        w.writeheader()
        w.writerows(rows)
    print(f"[OK] Saved {len(rows)} rows to {out}")
