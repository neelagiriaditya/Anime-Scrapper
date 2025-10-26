import requests
import pandas as pd
from datetime import datetime
from pathlib import Path

BASE_PATH = Path().resolve()

person_details_path = BASE_PATH / 'datasets' / 'person_details.csv'
df_person = pd.read_csv(person_details_path)
mal_ids = list(df_person['person_mal_id'])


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
anime_works = []
voice_works = []

for id in mal_ids:
    url = f'https://api.jikan.moe/v4/people/{id}/full'
    res = session.get(url=url).json()
    data = res.get('data') or {}
    anime_works_list = data.get('anime') or []
    for anime in anime_works_list:
        anime_dic = {
            'person_mal_id' : id,
            'position' : anime.get('position'),
            'anime_mal_id' : anime.get('anime').get('mal_id')
        }
        anime_works.append(anime_dic)
        
    voices_works_list = data.get('voices') or []
    for voice in voices_works_list:
        voice_dic = {
            'person_mal_id' : id,
            'role' : voice.get('role'),
            'anime_mal_id' : voice.get('anime').get('mal_id'),
            'character_mal_id' : voice.get('character').get('mal_id')
        }
        voice_works.append(voice_dic)
    person_name = data.get('name')
    print(f'Scrapped {person_name} (ID:{id})')
    
pd.DataFrame(data=anime_works).to_csv('person_anime_works.csv', index=False)
pd.DataFrame(data=voice_works).to_csv('person_voice_works.csv', index=False)