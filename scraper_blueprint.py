from flask import Blueprint, jsonify, request
import json
import os
from datetime import datetime
from book_scraper import fetch_books_from_web, get_category_url

# Skapar vår Blueprint så att vi kan organisera våra routes utanför huvudfilen
scraper_bp = Blueprint('scraper', __name__)

@scraper_bp.route('/api/v1/books/<category>', methods=['GET'])

# GET: Hämtar böcker i en specifik kategori
def get_books(category):
    # Skapa ett filnamn med dagens datum (t.ex. action_231025.json)
    today = datetime.now().strftime('%y%m%d')
    filename = f"{category}_{today}.json"

    # Om filen för idag redan finns, hämta datan lokalt för att spara tid och förfrågningar
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            return jsonify(json.load(f))

    # Annars: Leta upp URL:en för den efterfrågade kategorin
    target_url = get_category_url(category)
    if not target_url:
        return jsonify({'error': f"Category {category} hittades inte."}), 404

    # Skrapa böckerna från nätet
    books_data = fetch_books_from_web(target_url)

    # Spara resultatet till en ny JSON-fil
    with open(filename, 'w') as f:
        json.dump(books_data, f, indent=4)

    return jsonify({"message": "Ny scraping klar!", "books": books_data})

#DELETE: Tar bort en specifik bok via dess ID
@scraper_bp.route('/api/v1/books/<category>/<book_id>', methods=['DELETE'])
def delete_book(category, book_id):
    today = datetime.now().strftime('%y%m%d')
    filename = f"{category}_{today}.json"

    # Kontrollera att det finns sparad data att ta bort ifrån
    if not os.path.exists(filename):
        return jsonify({'error': "Ingen data finns. Gör en GET först."}), 404

    # Läs in den befintliga datan
    with open(filename, 'r') as f:
        books = json.load(f)

    # Skapa en helt ny lista som bara innehåller de böcker vars ID INTE matchar det vi vill ta bort
    new_books = [book for book in books if book['id'] != book_id]

    # Om båda listorna är lika långa hittade vi aldrig boken vi skulle ta bort
    if len(books) == len(new_books):
        return jsonify({"error": "Boken hittades inte"}), 404

    # Spara den uppdaterade listan över böcker till filen
    with open(filename, 'w') as f:
        json.dump(new_books, f, indent=4)

    return jsonify({"message": f"Bok {book_id} borttagen", "count": len(new_books)})

# POST: lägger till en helt ny bok manuellt
@scraper_bp.route('/api/v1/books/<category>', methods=['POST'])
def add_book(category):
    today = datetime.now().strftime('%y%m%d')
    filename = f"{category}_{today}.json"

    if not os.path.exists(filename):
        return jsonify({"error": "Ingen data finns. Gör en GET först"}), 404

    # Hämta datan (JSON) som användaren skickade i requesten
    new_data = request.get_json()

    with open(filename, 'r') as f:
        books = json.load(f)

    # Generera ett nytt ID baserat på antalet böcker som redan finns (t.ex. book_51)
    new_id = f"book_{len(books) + 1}"
    new_data['id'] = new_id

    # Lägg till boken i listan
    books.append(new_data)

    # Spara ändringen i filen
    with open(filename, 'w') as f:
        json.dump(books, f, indent=4)

    return jsonify({"message": "Bok tillagd", "books": new_data}), 201


# PUT: Uppdaterar informationen för en existerande bok
@scraper_bp.route('/api/v1/books/<category>/<book_id>', methods=['PUT'])
def update_book(category, book_id):
    today = datetime.now().strftime('%y%m%d')
    filename = f"{category}_{today}.json"

    if not os.path.exists(filename):
        return jsonify({"error": "Ingen data finns. Gör en GET först."}), 404

    # Hämta de nya värdena som ska skrivas över
    updates = request.get_json()

    with open(filename, 'r') as f:
        books = json.load(f)

    book_found = False

    # Leta upp rätt bok i listan och uppdatera dess värden med funktionen update()
    for book in books:
        if book['id'] == book_id:
            book.update(updates)
            book_found = True
            break

    # Om loopen kördes klart men vi aldrig ändrade book_found till True
    if not book_found:
        return jsonify({"error": "Boken hittades inte"}), 404

    # Spara till fil
    with open(filename, 'w') as f:
        json.dump(books, f, indent=4)

    return jsonify({"message": f"Bok {book_id}) uppdaterad", "book": updates})