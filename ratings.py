import time
import math
from pathlib import Path
import pandas as pd
from concurrent.futures import ProcessPoolExecutor
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from datetime import datetime
from filelock import FileLock
from selenium.common.exceptions import WebDriverException

# ---------------- CONFIG ----------------
SAVE_INTERVAL = 10 * 60 

# ---------------- PATHS ----------------
BASE_PATH = Path().resolve()
MASTER_FILE = BASE_PATH / 'usernames_status.csv'
CHUNKS_DIR = BASE_PATH / 'chunks'
DATA_DIR = BASE_PATH / 'data'
CHUNKS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

PROFILES_CSV = DATA_DIR / 'profiles.csv'
FAVS_CSV = DATA_DIR / 'favs.csv'
RATINGS_CSV = DATA_DIR / 'ratings.csv'
FAILED_CSV = DATA_DIR / 'failed.csv'

# ---------------- DRIVER ----------------
def create_driver():
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-popup-blocking")
    chrome_options.add_argument("--disable-renderer-backgrounding")
    chrome_options.add_argument("--disable-background-timer-throttling")
    chrome_options.add_argument("--disable-backgrounding-occluded-windows")
    chrome_options.page_load_strategy = 'eager'
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    return driver

def handle_verification(driver, username):
    while True:
        try:
            title = driver.title.strip()
            if title == "Human Verification":
                print(f"[{datetime.now()}] : [{username}] Captcha detected. Waiting...")
                time.sleep(5)
                continue
            break
        except:
            time.sleep(2)

# ---------------- SCRAPER FUNCTIONS ----------------
def get_user_profile(driver, username):
    url = f"https://myanimelist.net/profile/{username}"
    driver.get(url)
    handle_verification(driver, username)
    if "404 Not Found" in driver.title:
        return "404"
    data = {'username': username, 'gender': None, 'birthday': None, 'location': None, 'joined': None}
    try:
        profile_div = driver.find_element(By.CSS_SELECTOR, 'div.user-profile')
        user_status_ul = profile_div.find_element(By.CSS_SELECTOR, "ul.user-status.border-top.pb8.mb4")
        lis = user_status_ul.find_elements(By.TAG_NAME, 'li')
        for li in lis[1:]:
            key = li.find_element(By.CSS_SELECTOR, 'span.user-status-title').text.strip().lower().replace(" ", "_")
            val = li.find_element(By.CSS_SELECTOR, 'span.user-status-data').text.strip()
            if key in data:
                data[key] = val
    except:
        pass
    return data

def extract_fav_ids(driver, selector, split_index):
    try:
        container = driver.find_element(By.CSS_SELECTOR, selector)
        links = container.find_elements(By.CLASS_NAME, 'title')
        return [a.find_element(By.TAG_NAME, 'a').get_attribute('href').split('/')[split_index] for a in links]
    except:
        return []

def get_user_favs(driver, username):
    url = f"https://myanimelist.net/profile/{username}/favorites"
    driver.get(url)
    handle_verification(driver, username)
    if "404 Not Found" in driver.title:
        return "404"
    favs = []
    try:
        element = driver.find_element(By.CSS_SELECTOR, 'div.pt4').text.strip()
        if "No favorites were found." in element:
            return favs
    except:
        pass
    
    types = {
        'anime': 'div.boxlist-container.anime.mb16',
        'character': 'div.boxlist-container.character.mb16',
        'people': 'div.boxlist-container.person.mb16',
        'company': 'div.boxlist-container.company.mb16'
    }
    for fav_type, selector in types.items():
        ids = extract_fav_ids(driver, selector, 4 if fav_type != 'company' else 5)
        for id_ in ids:
            favs.append({'username': username, 'fav_type': fav_type, 'id': id_})
    return favs

def get_user_ratings(driver, username):
    status_map = {
        'currently_watching': 1,
        'completed': 2,
        'on_hold': 3,
        'dropped': 4,
        'plan_to_watch': 6
    }
    ratings = []
    for status_name, status_num in status_map.items():
        url = f"https://myanimelist.net/animelist/{username}?status={status_num}"
        driver.get(url)
        handle_verification(driver, username)
        if "404 Not Found" in driver.title:
            return "404"
        try:
            text = driver.find_element(By.CSS_SELECTOR, "div.badresult").text.strip()
            if "Access to this list has been restricted by the owner." in text:
                return ratings
        except:
            pass
        prev = 0
        while True:
            try:
                loading_space = driver.find_element(By.CLASS_NAME, "loading-space")
                driver.execute_script("arguments[0].scrollIntoView(true);", loading_space)
                time.sleep(1.25)
                soup = BeautifulSoup(driver.page_source, 'lxml')
                new = len(soup.select("tr.list-table-data"))
                if new == prev: break
                prev = new
            except:
                break
        soup = BeautifulSoup(driver.page_source, 'lxml')
        for tr in soup.select("tr.list-table-data"):
            link = tr.select_one("a.link.sort")
            score = tr.select_one("span.score-label")
            if not link or not score:
                continue
            anime_id = link['href'].split('/')[-2]
            ratings.append({
                'username': username,
                'anime_id': anime_id,
                'status': status_name,
                'rating': score.text.strip()
            })
    return ratings

# ---------------- CHUNK WORKER ----------------
def scrape_chunk(chunk_path, chunk_id):
    print(f"[{datetime.now()}] : 🚀 Browser {chunk_id} processing {chunk_path.name}")
    df = pd.read_csv(chunk_path)
    driver = create_driver()
    last_save_time = time.time()

    try:
        for idx, row in df.iterrows():
            username = row['username']
            if row.get('completed', 0) in [1, -1]:
                continue

            try:
                profile = get_user_profile(driver, username)
                if profile == "404":
                    df.at[idx, 'completed'] = -1
                    append_csv(FAILED_CSV, [{'username': username, 'reason': '404'}])
                    continue
                append_csv(PROFILES_CSV, [profile])

                favs = get_user_favs(driver, username)
                if favs != "404":
                    append_csv(FAVS_CSV, favs)

                ratings = get_user_ratings(driver, username)
                if ratings != "404":
                    append_csv(RATINGS_CSV, ratings)

                df.at[idx, 'completed'] = 1
                print(f"[{datetime.now()}] : 💾 Browser {chunk_id}: Saved {username}")

                # Timed autosave
                if time.time() - last_save_time >= SAVE_INTERVAL:
                    df.to_csv(chunk_path, index=False)
                    print(f"[{datetime.now()}] : ⏱ Auto-saved progress for chunk {chunk_id}")
                    last_save_time = time.time()

            except WebDriverException as we:
                if "tab crashed" in str(we).lower():
                    print(f"[{datetime.now()}] : ⚠️ Browser tab crashed in chunk {chunk_id}, restarting driver.")
                    driver.quit()
                    driver = create_driver()
                    time.sleep(3)
                    continue
                raise we

            except Exception as e:
                print(f"[{datetime.now()}] : ❌ Error for {username}: {e}")
                df.at[idx, 'completed'] = -1
                append_csv(FAILED_CSV, [{'username': username, 'reason': str(e)}])
                df.to_csv(chunk_path, index=False)  # immediate save

    finally:
        # Always save even if killed/interrupted
        df.to_csv(chunk_path, index=False)
        try:
            driver.quit()
        except:
            pass
        print(f"[{datetime.now()}] : ✅ Browser {chunk_id} finished chunk safely.")



# ---------------- HELPER ----------------
def append_csv(path, data):
    if not data: return
    df = pd.DataFrame(data)
    lock = FileLock(str(path) + ".lock")
    with lock:
        df.to_csv(path, mode='a', header=not path.exists(), index=False)

def split_into_chunks(df, n=3):
    chunk_size = math.ceil(len(df)/n)
    chunks = []
    for i in range(0, len(df), chunk_size):
        chunk_file = CHUNKS_DIR / f"chunk_{i//chunk_size + 1}.csv"
        df.iloc[i:i+chunk_size].to_csv(chunk_file, index=False)
        chunks.append(chunk_file)
    return chunks

def merge_chunks():
    merged = []
    for file in CHUNKS_DIR.glob("chunk_*.csv"):
        merged.append(pd.read_csv(file))
    if merged:
        pd.concat(merged, ignore_index=True).to_csv(MASTER_FILE, index=False)

# ---------------- MAIN ----------------
if __name__ == "__main__":
    if not MASTER_FILE.exists():
        raise FileNotFoundError("usernames_status.csv not found.")

    df = pd.read_csv(MASTER_FILE)
    if 'completed' not in df.columns:
        df['completed'] = 0

    chunk_files = list(CHUNKS_DIR.glob("chunk_*.csv"))
    if not chunk_files:
        chunk_files = split_into_chunks(df, n=10)

    try:
        with ProcessPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(scrape_chunk, file, i+1) for i, file in enumerate(chunk_files)]
            for f in futures:
                f.result()

    except KeyboardInterrupt:
        print(f"\n[{datetime.now()}] : ⚠️ KeyboardInterrupt detected. Stopping all processes safely...")
        executor.shutdown(wait=False, cancel_futures=True)
        time.sleep(3)  # let file locks settle

    finally:
        merge_chunks()
        print(f"[{datetime.now()}] : 🏁 All chunks merged. Shutdown complete.")
