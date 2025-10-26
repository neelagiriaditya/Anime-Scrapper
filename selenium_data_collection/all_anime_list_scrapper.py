from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

chrome_options = Options()
chrome_options.add_argument("--start-maximized")
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)


url = "https://myanimelist.net/anime.php"

driver.get(url)

alphabets = "QWERTYUIOPASDFGHJKLZXCVBNM"
alphabets = sorted(alphabets)

character_list = ['.']

for c in alphabets:
    character_list.append(c)

all_anime_links = []

for character in character_list:
    show = 0
    while True:
        page_url = f"{url}?letter={character}&show={show}"
        driver.get(page_url)

        anime_elements = driver.find_elements(By.CSS_SELECTOR, ".hoverinfo_trigger.fw-b.fl-l")
        
        if len(anime_elements) == 0:
            element = driver.find_elements(By.XPATH, "//p[@class='message']")
            if len(element) == 0:
                time.sleep(30)
                continue   
            element = element[0].text.strip().lower()
            if "This page doesn't exist.".lower() in element:               
                break  
        
        for elem in anime_elements:
            all_anime_links.append(elem.get_attribute('href'))
        
        show += 50

print(f"Total anime links collected: {len(all_anime_links)}")

with open("all_anime_links.txt", "w") as f:
    for link in all_anime_links:
        f.write(link + "\n")

driver.quit()