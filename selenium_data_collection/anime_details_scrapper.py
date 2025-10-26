from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import time

chrome_options = Options()
chrome_options.add_argument("--start-maximized")
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)


# url = "https://myanimelist.net/anime/52991/Sousou_no_Frieren"
# url = "https://myanimelist.net/anime/2928/hack__GU_Returner"
url = "https://myanimelist.net/anime/34190/1-ri_Botchi_no_Ookami_to_7-hiki_no_Ko_Yagi"
# url = "https://myanimelist.net/anime/5114/Fullmetal_Alchemist__Brotherhood"

driver.get(url)

accpt_button = driver.find_element(By.XPATH, "//button[@id='accept-btn']")
accpt_button.click()

img_link = driver.find_element(By.CSS_SELECTOR, "img.lazyload, img.lazyloaded").get_attribute("src")

synopsis = driver.find_element(By.XPATH, "//p[@itemprop='description']").text

background = driver.find_element(By.XPATH, "//td[@class='pb24']").text

try:
    index_of_background = background.index("Edit\nBackground")
    background = background[index_of_background:]
    background = background.replace("Edit\nBackground", "")
    background = background.strip()
except ValueError:
    background = None

def get_title(label):
    try:
        element = driver.find_element(By.XPATH, f"//div[@class='spaceit_pad'][span[text()='{label}']]")
        return element.text.replace(label, "").strip()
    except:
        return None

try:
    more_titles_btn = driver.find_element(By.CLASS_NAME, "viewOpEdMore.js-anime-toggle-alternative-title-button")
    more_titles_btn.click()
except:
    pass

title_name = driver.find_element(By.XPATH, "//h1[@class='title-name h1_bold_none']").text
japanese_title = get_title("Japanese:")
english_title = get_title("English:")

score = driver.find_element(By.XPATH, "//div[@class='spaceit_pad po-r js-statistics-info di-ib'][span[text()='Score:']]").text
score = score.split()[1] if "N/A1" not in score else None
score = score[0:len(score)-1] if score else None

rank = driver.find_element(By.XPATH, "//div[@class='spaceit_pad po-r js-statistics-info di-ib'][span[text()='Ranked:']]").text
rank = rank.split()[1][1:] if "N/A2" not in rank else None
rank = rank[0:len(rank)-1] if rank else None

popularity = get_title("Popularity:")
popularity = popularity[1:] if popularity != "N/A" else None

members = get_title("Members:")
members = members.replace(",", "") if members != "N/A" else None

favorites = get_title("Favorites:")
favorites = favorites.replace(",", "") if favorites != "N/A" else None

type = get_title("Type:")
episodes = get_title("Episodes:")
status = get_title("Status:")
aired = get_title("Aired:")
if aired:
    try:
        index_to_aired = aired.index(" to")
    except:
        index_to_aired = len(aired)
        
aired_from = aired[0:index_to_aired] if aired else None
aired_to = aired[index_to_aired+3:] if aired and "to" in aired else None
aired_from = aired_from.strip()
aired_to = aired_to.strip()
premired = get_title("Premiered:")
broadcast = get_title("Broadcast:")
rating = get_title("Rating:")
duration = get_title("Duration:")
producer = get_title("Producers:")
if "None found, add some" in producer:
    producer = None
licensor = get_title("Licensors:")
if "None found, add some" in licensor:
    licensor = None
studios = get_title("Studios:")
source = get_title("Source:")
genres = get_title("Genres:")
demographic = get_title("Demographic:")

print("Title:", title_name)
print("Image: ", img_link)
print("Japanese title:" , japanese_title)
print("English title:" , english_title)
print("Synopsis: \n" ,  synopsis)
print("\nBackground: \n" , background)
print("Score:", score)
print("Rank:", rank)
print("Popularity:", popularity)
print("Members:", members)          
print("Favorites:", favorites)
print("Type:", type)
print("Episodes:", episodes)
print("Status:", status)
print("Aired from:", aired_from)
print("Aired to:", aired_to)
print("Premiered:", premired)
print("Broadcast:", broadcast)
print("Rating:", rating)
print("Duration:", duration)
print("Producer:", producer)
print("Licensor:", licensor)
print("Studios:", studios)
print("Source:", source)
print("Genres:", genres)
print("Demographics:", demographic)

driver.quit()
