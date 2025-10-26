import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime, date
from pathlib import Path
import pandas as pd
from concurrent.futures import ProcessPoolExecutor, as_completed


chrome_options = Options()
chrome_options.add_argument("--start-maximized")
chrome_options.page_load_strategy = 'eager'
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

BASE_PATH = Path().resolve()
USERNAME_URL = BASE_PATH / 'usernames_status.csv'

df = pd.read_csv(USERNAME_URL)

def get_user_profile(username):
    profile_url = "https://myanimelist.net/profile/{username}"
    driver.get(url= profile_url.format(username = username))
    
    while driver.title.strip() == "Human Verification":
        print(f"[{username}] Captcha detected. Waiting for you to solve manually...")
        time.sleep(5)
    
    if "404 Not Found" in driver.title:
        print(f"[{username}] not found")
        return "404"
    
    user_profile_div = driver.find_element(By.XPATH, '//div[@class="user-profile"]')

    try:
        user_img = user_profile_div.find_element(By.XPATH, ".//div[@class='user-image mb8']//img").get_attribute('src')
    except:
        user_img = None

    try:
        user_status_ul = user_profile_div.find_element(By.XPATH, ".//ul[@class='user-status border-top pb8 mb4']")
        user_status_li = user_status_ul.find_elements(By.TAG_NAME, 'li')
    except:
        pass
        
    user_status_data = {
        'gender' : None,
        'birthday' : None,
        'location' : None,
        'joined' : None,
    }
    
    for li in user_status_li[1:]:
        status_title = li.find_element(By.CSS_SELECTOR, 'span.user-status-title.di-ib.fl-l.fw-b').text.strip().lower().replace(" ", '_')
        status_data = li.find_element(By.CSS_SELECTOR, 'span.user-status-data.di-ib.fl-r').text.strip()    
        
        user_status_data[status_title] = status_data

    return user_status_data

def get_user_favs(username):
    user_fav_url = "https://myanimelist.net/profile/{username}/favorites"
    driver.get(url= user_fav_url.format(username = username))
    while True:
        try:
            title = driver.title.strip()
            if title == "Human Verification":
                print(f"[{username}] Captcha detected. Waiting for you to solve...")
                while driver.title.strip() == "Human Verification":
                    time.sleep(5)
                continue
            else:
                break
        except:
            pass
    try:
        title = driver.title.strip()
        if title == "404 Not Found - MyAnimeList.net":
            print(f"[{username}] not found")
            return "404"
    except:
        pass
    
    try:
        anime_div = driver.find_element(By.CSS_SELECTOR, 'div.boxlist-container.anime.mb16')
        anime_mal_ids = anime_div.find_elements(By.CLASS_NAME, 'title')
        anime_mal_ids = [anime_mal_id.find_element(By.TAG_NAME, 'a').get_attribute('href').split('/')[4] for anime_mal_id in anime_mal_ids]
    except:
        anime_mal_ids = []
    
    try:
        character_div = driver.find_element(By.CSS_SELECTOR, 'div.boxlist-container.character.mb16')
        character_mal_ids = character_div.find_elements(By.CLASS_NAME, 'title')
        character_mal_ids = [character_mal_id.find_element(By.TAG_NAME, 'a').get_attribute('href').split('/')[4] for character_mal_id in character_mal_ids]
    except:
        character_mal_ids = []
    
    try:
        people_div = driver.find_element(By.CSS_SELECTOR, 'div.boxlist-container.person.mb16')
        people_mal_ids = people_div.find_elements(By.CLASS_NAME, 'title')
        people_mal_ids = [people_mal_id.find_element(By.TAG_NAME, 'a').get_attribute('href').split('/')[4] for people_mal_id in people_mal_ids]
    except:
        people_mal_ids = []
    
    try:
        company_div = driver.find_element(By.CSS_SELECTOR, 'div.boxlist-container.company.mb16')
        company_mal_ids = company_div.find_elements(By.CLASS_NAME, 'title')
        company_mal_ids = [company_mal_id.find_element(By.TAG_NAME, 'a').get_attribute('href').split('/')[5] for company_mal_id in company_mal_ids]
    except:
        company_mal_ids = []
    
    user_favs = {
        'anime_mal_ids' : anime_mal_ids,
        'character_mal_ids' : character_mal_ids,
        'people_mal_ids' : people_mal_ids,
        'company_mal_ids' : company_mal_ids
    }
    
    return user_favs

def get_user_rating(username):
    
    all_anime = {}
    
    ratings_url = "https://myanimelist.net/animelist/{username}?status={status}"
    
    status = {
        'currently_watching' : 1,
        'completed' : 2,
        'on_hold' : 3,
        'dropped' : 4,
        'plan_to_watch' : 6
    }
    
    for status_name, status_number in status.items():
        driver.get(ratings_url.format(username = username, status = status_number))
        
        while True:
            try:
                title = driver.title.strip()
                if title == "Human Verification":
                    print(f"[{username}] Captcha detected. Waiting for you to solve...")
                    while driver.title.strip() == "Human Verification":
                        time.sleep(5)
                    continue
                else:
                    break
            except:
                pass
        try:
            title = driver.title.strip()
            if title == "404 Not Found - MyAnimeList.net":
                print(f"[{username}] not found")
                return "404"
        except:
            pass    
            
        prev_trs = len(driver.find_elements(By.XPATH, "//tr[@class='list-table-data']"))
        while True:
            loading_space = driver.find_element(By.CLASS_NAME, "loading-space")
            driver.execute_script("arguments[0].scrollIntoView(true);", loading_space)
            time.sleep(2)
            new_trs =  len(driver.find_elements(By.XPATH, "//tr[@class='list-table-data']"))
            if new_trs == prev_trs:
                break
            prev_trs = new_trs

        trs = driver.find_elements(By.XPATH, "//tr[@class='list-table-data']")
        anime_list = []
        for tr in trs:
            anime_mal_id = tr.find_element(By.CSS_SELECTOR, 'a.link.sort').get_attribute('href').strip().split('/')[-2]
            score_given = tr.find_element(By.CSS_SELECTOR, 'span.score-label').text.strip()
            anime_list.append({
                "anime_id": anime_mal_id,
                "score": score_given
            })
        all_anime[status_name] = anime_list
    return all_anime
        
for idx, row in df.iterrows():
    username = row['username']
    if row['completed'] == 1:
        print(f"✅ Skipping {username} (already done)")
        continue

    profile = get_user_profile(username)
    favs = get_user_favs(username)
    all_anime = get_user_rating(username)
    
    if (profile == '404'):
        row['completed'] = -1    
    
    
    df.to_csv(USERNAME_URL, index=False)
    print("💾 Progress saved.")
    
    
driver.quit()