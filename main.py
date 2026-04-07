import auth
import utils
import api
import datetime as dt
import json
import time
import random
from pydantic import BaseModel

QUERIES = ["wii u games", "3ds games"]
prev_scr_time = None
scrape_count = 0

class ListingCard(BaseModel):
    id: str
    time: int
    title: str
    price: float
    desc: str
    condition: str
    thumbnail: str

    @classmethod
    def get_listing_info(info, json_data: dict):
        id = json_data.get("id", "0")

        timestamp = 0
        for item in json_data.get('aboveFold', []):
            if item.get('component') == 'time_created':
                timestamp = int(item.get('timestampContent', {}).get('seconds', {}).get('low', 0))

        title = json_data.get("title", "No Title")
        price = utils.format_price(json_data.get("price"))

        paragraphs = [
            item.get('stringContent', '') 
            for item in json_data.get('belowFold', []) 
            if item.get('component') == 'paragraph'
        ]

        desc = paragraphs[0] if len(paragraphs) > 0 else ""
        condition = paragraphs[1] if len(paragraphs) > 1 else ""

        thumbnail = next(iter(json_data.get('photoUrls', [])), "")

        return info(
            id = id,
            time = timestamp,
            title = title,
            price = price,
            desc = desc,
            condition = condition,
            thumbnail = thumbnail
        )
    
    def __str__(self):
        return f'''
ID: {self.id}
Time: {self.time}
Title: {self.title}
Price: {self.price}
Description: {self.desc}
Condition: {self.condition}
Thumbnail: {self.thumbnail}
'''
    
last_scraped = 0

def main():
    while True:
        creds = auth.get_stored_credentials()
        if not creds:
            print("No credentials.")
            break

        cookies, headers = utils.format_header(creds)

        '''
        game plan
        send 4 (or however many api calls)
        sleep for random time
        '''
        ts_loop_start = int(dt.datetime.now().timestamp())
        for query in QUERIES:
            try:
                if scrape_count == 0:
                    '''
                    very lazy programming here
                    the idea is that if its the first loop of the scraping cycle
                    skip all searches
                    just do a search yourself...
                    '''
                    last_scraped = ts_loop_start
                    break
                
                # this won't run if its the 1st loop of the cycle
                data: json = api.call_api(cookies, headers, query)
                matches = utils.filter_new_listings(data, last_scraped)
                for match in matches:
                    listing_card: ListingCard = ListingCard.get_listing_info(match)

                time.sleep(random.uniform(1, 5))
            except Exception as e:
                print("An error has occurred")
                print(e)
    

        scrape_count += 1
        last_scraped = ts_loop_start
        extra_wait = random.choices([0, 30, 60], weights=[90, 9, 1])[0]
        sleep_time = random.uniform(300, 360) + extra_wait
        time.sleep(sleep_time)

if __name__ == '__main__':
    main()