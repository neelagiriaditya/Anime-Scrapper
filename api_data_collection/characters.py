import requests
import pandas as pd
import time
from datetime import datetime

def create_session():
    session = requests.Session()
    retry_start = requests.adapters.Retry(
        total=10,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=['GET']
    )
    adapter = requests.adapters.HTTPAdapter(max_retries= retry_start)
    session.mount("http://", adapter=adapter)
    session.mount("https://", adapter=adapter)
    return session

session = create_session()

url = "https://api.jikan.moe/v4/characters"

params = {
    'order_by' : "mal_id",
    'sort' : "desc",
    'page' : 1
}

has_next_page = True

character_nicknames = []
character_data = []

while has_next_page:
    res = session.get(url= url, params=params).json()
    data_objs = res.get('data') or []
    
    for data in data_objs:
        imgs = data.get('images') or {}
        jpg = imgs.get('jpg') or {}
        dic = {
            "character_mal_id" : data.get('mal_id'),
            "url" : data.get('url'),
            "name" : data.get('name'),
            "name_kanji" : data.get('name_kanji'),
            "image" : jpg.get('image_url'),
            'favorites' : data.get('favorites'),
            'about' : data.get('about')
        }
        
        character_data.append(dic)
        
        nicknames = data.get('nicknames') or []
        
        for nickname in nicknames:
            nickname_data = {
                'character_mal_id' : dic['character_mal_id'],
                'nickname' : nickname
            }
            character_nicknames.append(nickname_data)
    
    print("Scrapped page:", params['page'])
    pagination = res.get('pagination') or {}
    has_next_page = pagination.get('has_next_page')
    params['page'] += 1
    
pd.DataFrame(data=character_data).to_csv('characters.csv', index=False)
pd.DataFrame(data=character_nicknames).to_csv('character_nicknames.csv', index=False)