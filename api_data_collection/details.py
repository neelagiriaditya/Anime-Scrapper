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

with open("all_anime_ids.txt", "r") as f:
    all_anime_ids = [line.strip() for line in f.readlines()]
print(f"Total anime IDs to process: {len(all_anime_ids)}")

session = create_session()

data_dic = []

url = "https://api.jikan.moe/v4/anime/{id}/full"

for idx, mal_id in enumerate(all_anime_ids):
    res = session.get(url.format(id=mal_id), timeout=15)
    if res.status_code == 429:
        print("Rate limit exceeded")
        time.sleep(5)
        continue
    data = res.json().get('data', {})
    if not data:
        print(f"No data found for ID: {mal_id}")
        continue
    dic = {
        'mal_id': data.get('mal_id'),
        'title': data.get('title'),
        'title_japanese': data.get('title_japanese'),
        'url': data.get('url'),
        'image_url': data.get('images', {}).get('jpg', {}).get('image_url'),
        'type': data.get('type'),
        'status': data.get('status'),
        'score': data.get('score'),
        'scored_by': data.get('scored_by'),
        'start_date': data.get('aired', {}).get('from'),
        'end_date': data.get('aired', {}).get('to'),
        'synopsis': data.get('synopsis'),
        'rank': data.get('rank'),
        'popularity': data.get('popularity'),
        'members': data.get('members'),
        'favorites': data.get('favorites'),
        'genres': [genre.get('name') for genre in (data.get('genres') or [])],
        'studios': [studio.get('name') for studio in (data.get('studios') or [])],
        'themes': [theme.get('name') for theme in (data.get('themes') or [])],
        'demographics': [demo['name'] for demo in (data.get('demographics') or [])],
        'source': data.get('source', None),
        'rating': data.get('rating', None),
        'episodes': data.get('episodes', None),
        'season': data.get('season', None),
        'year': data.get('year', None),
        'producers' : [producer.get('name') for producer in (data.get('producers') or [])],
        'explicit_genres': [explicit.get('name') for explicit in (data.get('explicit_genres') or [])],
        'licensors' : [licensor.get('name') for licensor in (data.get('licensors') or [])],
        'streaming': [s.get('name') for s in (data.get('streaming') or [])]
    }
    data_dic.append(dic)
    print(f"{datetime.now()} : Processed {idx + 1}/{len(all_anime_ids)}: {dic['title']} (ID: {mal_id})")
    
pd.DataFrame(data=data_dic).to_csv("anime.csv", index=False)