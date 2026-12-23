"""Rule-based Bangla/English support brain. Demo/sample business data only."""
import re

# DEMO/SAMPLE business facts — replace with real, owner-approved data before production.
DEMO = {
    "shop": "DemoShop (Demo)",
    "delivery_dhaka": "৳60, 1–2 days (demo/sample)",
    "delivery_outside": "৳120, 3–5 days (demo/sample)",
    "return_days": "7 days (demo/sample policy)",
    "course": "AI Masterclass Bangladesh — 7-day online live practical training (demo info, verify current batch)",
}

INTENTS = [
    ("handoff", ["human", "agent", "person", "মানুষ", "এজেন্ট", "কথা বলতে চাই", "manush", "support e dao", "real person"]),
    ("delivery", ["delivery", "shipping", "ডেলিভারি", "পৌঁছাবে", "কবে পাবো", "kobe pabo", "delivery charge", "ডেলিভারি চার্জ"]),
    ("price", ["price", "cost", "দাম", "কত টাকা", "koto taka", "dam koto", "fee", "ফি"]),
    ("order_status", ["order status", "track", "অর্ডার কোথায়", "order kothay", "আমার অর্ডার", "amar order"]),
    ("returns", ["return", "refund", "রিটার্ন", "ফেরত", "টাকা ফেরত", "taka ferot"]),
    ("course", ["course", "class", "কোর্স", "ক্লাস", "training", "শিখতে চাই", "shikhte chai", "masterclass"]),
    ("greeting", ["hello", "hi", "assalamu", "আসসালামু", "হ্যালো", "salam"]),
]

BANGLA_RE = re.compile(r"[\u0980-\u09FF]")

def detect_language(text: str, requested: str | None = None) -> str:
    if requested in ("bn", "en"):
        return requested
    if BANGLA_RE.search(text):
        return "bn"
    banglish = ["koto", "kobe", "amar", "chai", "kothay", "taka", "dam", "pabo", "shikhte", "ferot", "manush"]
    low = text.lower()
    # Word boundaries: substring matching made "dam" fire inside "damage".
    if any(re.search(rf"\b{re.escape(w)}\b", low) for w in banglish):
        return "bn"
    return "en"

def _key_matches(key: str, low: str, text: str) -> bool:
    if key.isascii():
        # Word boundaries: substring matching made "hi" fire inside "this",
        # so any question containing "this" was classified as a greeting.
        return re.search(rf"\b{re.escape(key)}\b", low) is not None
    return key in text

def classify(text: str) -> str:
    """Longest matched keyword wins, so a specific phrase ("order kothay")
    beats a generic one ("kobe pabo") instead of list order deciding.
    Ties keep the INTENTS list order (handoff first)."""
    low = text.lower()
    best_intent, best_len = "unknown", 0
    for intent, keys in INTENTS:
        for key in keys:
            if len(key) > best_len and _key_matches(key, low, text):
                best_intent, best_len = intent, len(key)
    return best_intent

REPLIES = {
    "greeting": {
        "bn": "আসসালামু আলাইকুম! আমি DemoShop-এর AI সহকারী (ডেমো)। ডেলিভারি, দাম, অর্ডার বা কোর্স সম্পর্কে জিজ্ঞাসা করুন।",
        "en": "Hello! I am the DemoShop AI assistant (demo). Ask me about delivery, prices, orders, or courses.",
    },
    "delivery": {
        "bn": f"ডেলিভারি তথ্য (ডেমো/স্যাম্পল): ঢাকার ভিতরে {DEMO['delivery_dhaka']}; ঢাকার বাইরে {DEMO['delivery_outside']}।",
        "en": f"Delivery info (demo/sample): inside Dhaka {DEMO['delivery_dhaka']}; outside Dhaka {DEMO['delivery_outside']}.",
    },
    "price": {
        "bn": "দাম পণ্য অনুযায়ী আলাদা হয়। কোন পণ্যের দাম জানতে চান বলুন — ডেমো সিস্টেমে আসল দাম দেওয়া হয় না, দোকান থেকে নিশ্চিত করুন।",
        "en": "Prices vary by product. Tell me which product you mean — this demo does not quote real prices; please confirm with the shop.",
    },
    "order_status": {
        "bn": "অর্ডার ট্র্যাক করতে আপনার অর্ডার নম্বর ও মোবাইলের শেষ ৪ ডিজিট লাগবে। ডেমোতে আসল অর্ডার দেখা যায় না — মানুষের সহায়তার জন্য 'মানুষ' বলুন।",
        "en": "To track an order I need the order number and last 4 digits of your phone. This demo cannot look up real orders — say 'human' for a person.",
    },
    "returns": {
        "bn": f"রিটার্ন নীতি (ডেমো/স্যাম্পল): পণ্য পাওয়ার {DEMO['return_days']} এর মধ্যে, অব্যবহৃত অবস্থায় রিটার্ন করা যায়।",
        "en": f"Return policy (demo/sample): returns within {DEMO['return_days']} of delivery, unused condition.",
    },
    "course": {
        "bn": f"কোর্স তথ্য (ডেমো): {DEMO['course']}। ভর্তির আগে বর্তমান ব্যাচের তথ্য নিশ্চিত করুন।",
        "en": f"Course info (demo): {DEMO['course']}. Please confirm current batch details before enrolling.",
    },
    "handoff": {
        "bn": "ঠিক আছে, আপনাকে মানুষের সাপোর্টে পাঠাচ্ছি। অনুগ্রহ করে আপনার নাম ও মোবাইল নম্বর লিখুন, টিম যোগাযোগ করবে। (ডেমো — আসল টিকিট তৈরি হয়নি)",
        "en": "Okay, connecting you to human support. Please leave your name and mobile number and the team will contact you. (Demo — no real ticket created)",
    },
    "unknown": {
        "bn": "দুঃখিত, ঠিক বুঝতে পারিনি। ডেলিভারি, দাম, অর্ডার, রিটার্ন বা কোর্স নিয়ে জিজ্ঞাসা করতে পারেন, অথবা 'মানুষ' বললে সাপোর্টে পাঠাবো।",
        "en": "Sorry, I did not quite understand. You can ask about delivery, prices, orders, returns, or courses — or say 'human' for support.",
    },
}

def reply(message: str, requested_language: str | None = None) -> dict:
    lang = detect_language(message, requested_language)
    intent = classify(message)
    return {
        "reply": REPLIES[intent][lang],
        "language": lang,
        "intent": intent,
        "tts_lang": "bn-BD" if lang == "bn" else "en-US",
        "needs_human": intent == "handoff",
        "demo": True,
    }
