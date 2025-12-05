import re

def parse_user_intent(query: str) -> dict:
    """
    Simulates the AI Brain analyzing natural language commands.
    In a production version, this would call an LLM (OpenAI/Local LLM).
    For MVP, we use intelligent rule-based parsing.
    """
    query_lower = query.lower()
    
    intent = {
        "original_query": query,
        "action": "unknown",
        "targets": [],
        "keywords": [],
        "limit": 10
    }

    # 1. Determine Action
    if any(word in query_lower for word in ["cari", "temukan", "list", "daftar", "search", "find"]):
        intent["action"] = "search"
    elif any(word in query_lower for word in ["pantau", "monitor", "track", "ikuti"]):
        intent["action"] = "monitor"
    
    # 2. Extract Targets (Simple Domain Detection)
    known_domains = {
        "tokopedia": "tokopedia.com",
        "shopee": "shopee.co.id",
        "bukalapak": "bukalapak.com",
        "linkedin": "linkedin.com",
        "instagram": "instagram.com",
        "berita": "news.google.com",
        "superindo": "superindo.co.id"
    }
    
    for key, domain in known_domains.items():
        if key in query_lower:
            intent["targets"].append(domain)
            
    # 3. Extract Core Keywords (Removing stop words)
    stop_words = ["cari", "kan", "di", "dan", "yang", "harga", "daftar", "untuk", "saya", "tolong"]
    words = query.split()
    cleaned_words = [w for w in words if w.lower() not in stop_words and w.lower() not in known_domains]
    intent["keywords"] = " ".join(cleaned_words)

    # Default target if none found but action is search
    if intent["action"] == "search" and not intent["targets"]:
        intent["targets"] = ["google_search"]

    return intent
