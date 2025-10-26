from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

chrome_options = Options()
chrome_options.add_argument("--start-maximized")
chrome_options.page_load_strategy = 'eager'
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)


with open("usernames.txt", 'r') as f:
    usernames = [line.strip() for line in f.readlines()]
    print(f"Total links read from file: {len(usernames)}")

usernames = usernames[61131:]
for username in usernames:
    p = 1
    friends = []
    while True:
        driver.get(f"https://myanimelist.net/profile/{username}/friends?p={p}")
        
        try:
            title = driver.title.strip()
            if title == "Human Verification":
                print(f"[{username}] Captcha detected. Waiting for you to solve...")
                while driver.title.strip() == "Human Verification":
                    time.sleep(5)
                continue
        except:
            pass
        
        try:
            title = driver.title.strip()
            if title == "404 Not Found - MyAnimeList.net":
                print(f"[{username}] not found")
                break
        except:
            pass
            
        try:
            no_friend = driver.find_element(By.CSS_SELECTOR, 'div.spaceit')
            if no_friend.text.strip() == "No friends found :(":
                break
        except:
            pass
        
        try:
            userfriends = driver.find_elements(By.XPATH, "//div[@class='boxlist col-3']//div[@class='title']//a")
            friends.extend([user.text for user in userfriends])
        except:
            pass
        
        next_element = driver.find_element(By.XPATH, '//div[@class="mt4 mb8"]').text.strip()
        if "Next" in next_element:
            p += 1
        else:
            break
        
    print(f"Scraped {len(friends)} friends for {username}")
    with open("usernames_friends.txt", 'a') as f:
        for user in friends:
            f.write(user + '\n')
        
driver.quit()