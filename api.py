from curl_cffi import requests

def call_api(cookies: dict, headers: dict, query: str, url: str = 'https://www.carousell.sg/ds/filter/cf/4.0/search/'):
    # i'm not sure what ccid and isCertifiedSpotlightEnabled does but it shouldn't matter
    filters = {
        'bestMatchEnabled': True,
        'canChangeKeyword': True,
        'ccid': '5732',
        'count': 48,
        'countryCode': 'SG',
        'countryId': '1880251',
        'filters': [],
        'includeBpEducationBanner': True,
        'includeListingDescription': False,
        'includePopularLocations': False,
        'includeSuggestions': True,
        'isCertifiedSpotlightEnabled': True,
        'locale': 'en',
        'prefill': {
            'prefill_sort_by': '3',
        },
        'query': query,
    }
    
    response = requests.post(
            url = url,
            cookies = cookies, 
            headers = headers,
            json = filters,
            impersonate = "firefox"
        )
    
    return response.json()