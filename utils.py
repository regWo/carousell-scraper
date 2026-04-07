from http.cookies import SimpleCookie
import json
import tqdm
import time
import re

def format_header(creds: dict) -> tuple[dict, dict]:
    headers = {"User-Agent": creds['headers']['user-agent'],
                "Content-Type": "application/json",
                "csrf-token": creds['headers']['csrf-token'],
                "Connection": "keep-alive",
                "Accept-Encoding": "gzip, deflate, br",
                "Accept": "*/*"
                }
    
    cookie_raw: list = creds['headers']['cookie']
    cookie_formatter = SimpleCookie()
    cookie_formatter.load(cookie_raw)
    cookies = {k: v.value for k, v in cookie_formatter.items()}

    return cookies, headers

def save_json(data: dict, name: str = "results"):
    with open(f"{name}.json", "w", encoding = "utf-8") as f:
        json.dump(data, f, indent = 4, ensure_ascii = False)

def filter_new_listings(data: dict, timestamp: int) -> list | None:
    results = data.get('data', {}).get('results', [])

    matches = []
    for item in results:
        card = item.get('listingCard')
        if not card:
            continue
        
        above_fold = card.get('aboveFold', [])
        
        for component in above_fold:
            timestamp_content = component.get('timestampContent')

            if timestamp_content:
                seconds_low = timestamp_content.get('seconds', {}).get('low')
                
                if seconds_low and seconds_low > timestamp:
                    matches.append(card)
                    break

    if matches == []: matches = None
    
    return matches

def format_price(price_raw: str) -> float:
    """price_raw will be something like 'S$180'"""
    if price_raw.lower() == "free":
        return 0.0
    
    price_clean = price_raw.replace(',', '')
    match = re.search(r'(\d+\.?\d*)', price_clean)
    
    if match:
        return float(match.group(1))
    
    return 0.0