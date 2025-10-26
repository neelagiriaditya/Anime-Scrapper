import requests
import pandas as pd
import time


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

records = []

url = "http://api.jikan.moe/v4/anime/{id}/recommendations"



for idx, mal_id in enumerate(all_anime_ids):
    res = session.get(url.format(id=mal_id), timeout=15)
    if res.status_code == 429:
        print("Rate limit exceeded")
        time.sleep(5)
        continue
    data = res.json().get('data', [])
    for d in data:
        rec_id = d.get("entry", {}).get("mal_id")
        if rec_id:
            records.append({
                "mal_id": mal_id,
                "recommendation_mal_id": rec_id
            })
    
    print(f"Processed {idx + 1}/{len(all_anime_ids)}")
        
pd.DataFrame(data=records).to_csv("anime_recommendations.csv", index=False)