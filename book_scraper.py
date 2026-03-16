import requests
from bs4 import BeautifulSoup
import re
import json
import os

# Bas-URL för sidan vi ska skrapa
BASE_URL = "http://books.toscrape.com/"


def clean_price(price_str):
    # Tar bort alla tecken som inte är siffror eller punkt (t.ex. valutasymboler)
    cleaned_string = re.sub(r'[^\d\.]','',price_str)
    return float(cleaned_string)

def get_exchange_rate():
    # Hämtar aktuell växelkurs från GBP till SEK från en extern sida
    try:
        url = "https://www.valuta.se/valuta/gbp-till-sek"
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        # Letar upp input-fältet på sidan som innehåller själva växelkursen
        rate_element = soup.find("input", {"id": "pair-value"})
        if rate_element:
            # Byter ut kommatecken mot punkt så Python förstår att det är en float
            return float(rate_element.get("value").replace(',', '.'))

    except:
        # Om något går fel (t.ex nätverksfel) struntar vi i det och går vidare
        pass

    # Standardvärde ifall webbsidan är nere eller om hämtningen misslyckades
    return 13.5


def get_category_url(category_name):
    # Kontrollera om vi redan har sparat kategorierna i en fil, annars skrapar vi fram dem
   if not os.path.exists("categories.json"):
       response = requests.get(BASE_URL + "index.html")
       soup = BeautifulSoup(response.content, 'html.parser')
       categories = {}

       # Gå igenom sidomenyn och spara namnet på kategorin som nyckel, och länken som värde
       for link in soup.find("ul", class_="nav-list").find("ul").find_all("a"):
           categories[link.get_text(strip=True).lower()] = BASE_URL + link['href']

        # Spara kategorierna i JSON-filen för framtida bruk
       with open(f"categories.json", "w") as f:
           json.dump(categories, f)

    # Läs in kategorierna från filen
   with open(f"categories.json", "r") as f:
       categories = json.load(f)

# Returnera URL:en för den sökta kategorin (vi gör allt till små bokstäver för säkerhetes skull)
   return categories[category_name.lower()]


def fetch_books_from_web(category_url):
    # Skrapar böcker från den angivna URL:en
    response = requests.get(category_url)

    # Avbryt om sidan inte kan laddas (status code 200 = OK)
    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.content, 'html.parser')
    books_data = []

    # Hämta aktuell växelkurs
    rate = get_exchange_rate()

    # Hitta alla artiklar (böcker) på sidan
    articles = soup.find_all('article', class_='product_pod')

    # Loopa igenom varje bok och plocka ut datan
    for index, article in enumerate(articles):
        h3 = article.find('h3')
        title = h3.find('a')['title'] # Titeln ligger i a-taggens 'title'-attribut

        # Hämta priset, rensa det från symboler och räkna om det till SEK
        price_text = article.find('p', class_='price_color').text
        price_gbp = clean_price(price_text)
        price_sek = round(price_gbp * rate, 2)

        # Betyget ligger som det andra klassnamnet i p-taggen (t.ex. 'star-rating Three')
        rating = article.find('p', class_='star-rating')['class'][1]

        # Skapa ett unikt ID för boken baserat på dess plats på sidan
        book_id = f"book_{index}"

        # Spara all info i en dictionary
        books_data.append({
            "id": book_id,
            "title": title,
            "price_gbp": price_gbp,
            "price_sek": price_sek,
            "rating": rating,
        })

    return books_data




