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

url = "http://api.jikan.moe/v4/anime/{id}/characters"

anime_ids = list(pd.read_csv('E:/Anime Scrapper/datasets/details.csv', usecols=['mal_id'])['mal_id'])

df = pd.read_csv('E:/Anime Scrapper/datasets/person_voice_works.csv')

person_works_voice_lang = []
idx = 1
for id in anime_ids:
    res = session.get(url=url.format(id = id)).json()
    data_objs = res.get('data') or []
    
    for data in data_objs:
        character = data.get('character') or {}
        voice_actors = data.get('voice_actors') or {}
        for voice_actor in voice_actors:
            dic = {
                "character_mal_id" : character.get('mal_id'),
                "person_mal_id" : (voice_actor.get('person') or {}).get('mal_id'),
                "anime_mal_id" : id,
                "language" : voice_actor.get('language')
            }
            person_works_voice_lang.append(dic)
    
    print(f"Scrapped {idx} / {len(anime_ids)}")
    idx += 1
            
df_work = pd.DataFrame(data=person_works_voice_lang)
df_work.drop_duplicates(subset=['character_mal_id', 'person_mal_id', 'anime_mal_id'], inplace=True)
df_final = df.merge(right=df_work, on=['character_mal_id', 'person_mal_id', 'anime_mal_id'], how="inner")

df_final.to_csv('person_voice_works.csv', index=False)