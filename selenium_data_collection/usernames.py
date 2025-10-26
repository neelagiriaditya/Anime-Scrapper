from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# import time

chrome_options = Options()
chrome_options.add_argument("--start-maximized")
chrome_options.page_load_strategy = 'eager'
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

url = "https://myanimelist.net/users.php"

driver.get(url)

usernames_list = []

while True:
    try:
        wait = WebDriverWait(driver, 60)
        usernames = wait.until(EC.presence_of_all_elements_located((By.XPATH, '//a[starts-with(@href, "/profile/")]')))
        for username in usernames:
            if username.text:
                usernames_list.append(username.text)
        driver.refresh()
    except KeyboardInterrupt:
        break
    except Exception as e:
        print(e)
        break
usernames_list  = list(set(usernames_list))

with open("usernames.txt", 'a') as f:
    f.writelines(user + '\n' for user in usernames_list)
            
driver.quit()