import json
import datetime as dt
import auth
import api
import utils
import os
from pydantic import BaseModel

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

ts_20 = 1773977888
listings = []

creds = auth.get_stored_credentials()
cookies, headers = utils.format_header(creds)
data: json = api.call_api(cookies, headers, "wii u games")
matches = utils.filter_new_listings(data, ts_20)    
for match in matches:
    listings.append(ListingCard.get_listing_info(match))

for listing in listings:
    print(listing)
    print("\n\n")