import requests
import pandas as pd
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

url = "https://api.jikan.moe/v4/people"

session = create_session()

has_next_page = True
page = 1

person_alternate_names = []
person_details = []

while has_next_page:
    
    params = {
        'page' : page
    }
    
    res = session.get(url=url, params=params).json()
    has_next_page = res.get('pagination').get('has_next_page')
    
    data_array = res.get('data')
    
    for data in data_array:
        person_dic = {
            'person_mal_id' : data.get('mal_id'),
            'url' : data.get('url'),
            'website_url' : data.get('website_url'),
            'image_url' : data.get('images').get('jpg').get('image_url'),
            'name' : data.get('name'),
            'given_name' : data.get('given_name'),
            'family_name' : data.get('family_name'),
            'birthday' : data.get('birthday'),
            'favorites' : data.get('favorites'),
            'about' : data.get('about')
        }
        
        alternate_names = data.get('alternate_names') or []
        
        for alt_name in alternate_names:
            alternate_names_dic = {
                'person_mal_id' : data.get('mal_id'),
                'alt_name' : alt_name
            }
            person_alternate_names.append(alternate_names_dic)
        
        person_details.append(person_dic)

        print(f"{datetime.now()} : Scrapped person = {person_dic['name']} (ID : {person_dic['person_mal_id']})")
    
    
    if has_next_page:
        page += 1
    else:
        break
    
pd.DataFrame(data=person_details).to_csv('person_details.csv', index=False)
pd.DataFrame(data=person_alternate_names).to_csv('person_alternate_names.csv', index=False)