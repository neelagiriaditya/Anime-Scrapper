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

url = "http://api.jikan.moe/v4/anime/{id}/statistics"

for idx, mal_id in enumerate(all_anime_ids):
    res = session.get(url.format(id=mal_id), timeout=15)
    if res.status_code == 429:
        print("Rate limit exceeded")
        time.sleep(5)
        continue
    data = res.json().get('data', {})
    scores = data.get("scores", {})
    score_stats = {}
    
    for k in range(1, 11):
        score_stats[f"score_{k}_votes"] = None
        score_stats[f"score_{k}_percentage"] = None
    
    for entry in scores:
        k = entry.get("score", 0)
        if 1 <= k <= 10:
            score_stats[f"score_{k}_votes"] = entry.get("votes", None)
            score_stats[f"score_{k}_percentage"] = entry.get("percentage", None)
    print(scores)

    dic = {
        'mal_id': mal_id, 
        'watching': data.get('watching', None), 
        'completed': data.get('completed', None), 
        'on_hold': data.get('on_hold', None), 
        'dropped': data.get('dropped', None), 
        'plan_to_watch': data.get('plan_to_watch', None),
        'total' : data.get('total', None),
        **score_stats
    }
    data_dic.append(dic)
    print(f"Processed {idx + 1}/{len(all_anime_ids)}: {dic['title']} (ID: {mal_id})")

pd.DataFrame(data=data_dic).to_csv("anime_stats.csv", index=False)