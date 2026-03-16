from flask import Flask
from scraper_blueprint import scraper_bp

# Skapa själva Flask-applikationen
app = Flask(__name__)

# Registrera vår blueprint som innehåller alla våra API-rutter (GET, POST etc.)
app.register_blueprint(scraper_bp)

# Om vi kör denna fil direkt, starta servern i debug-läge
if __name__ == '__main__':
    app.run(debug=True)