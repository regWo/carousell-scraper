from camoufox.sync_api import Camoufox
import datetime as dt
import json
import os

FILENAME = "credentials.json"

def get_api_credentials() -> dict | None:
    with Camoufox(headless = True, humanize = True) as browser:
        page = browser.new_page()
        credentials = {}

        try:
            with page.expect_request(lambda res: "ds/session" in res.url and res.method == "POST", timeout=15000) as first_request:
                
                page.goto(r"https://www.carousell.sg/search/pen")
                
                page.mouse.wheel(0, 500)
                
                captured = first_request.value
                credentials['url'] = captured.url
                credentials['headers'] = captured.headers
                credentials['json'] = captured.post_data_json
                print("Captured search API.")

        except Exception as e:
            print(f"Failed to capture request: {e}")
            return None

        browser.close()
        return credentials
    
def save_credentials(creds: dict):
    with open(FILENAME, "w") as file:
        json.dump(creds, file, indent=4)

def get_stored_credentials() -> dict:
    if os.path.exists(FILENAME):
        # this just checks if the last time the creds were changed was less than 24h ago
        if int(dt.datetime.now().timestamp()) - int(os.path.getmtime(FILENAME)) <= 86400:
            with open(FILENAME, "r") as file:
                print("Loading credentials from file...")
                return json.load(file)
        
    print("Fetching new credentials...")
    creds = get_api_credentials()
    save_credentials(creds)
        
    return creds