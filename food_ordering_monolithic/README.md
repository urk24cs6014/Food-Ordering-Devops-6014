# Online Food Ordering System – Monolithic Architecture

A beginner-friendly local demonstration built with Python Flask, SQLite, HTML and CSS.

## Features
- Customer details
- Restaurant listing and food menu
- Shopping cart
- Checkout with simulated UPI or Cash on Delivery
- Order placement and order history
- Order and delivery status demonstration

## Run on Windows
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal in VS Code.
4. Create a virtual environment:
   `python -m venv venv`
5. Activate it in PowerShell:
   `.env\Scripts\Activate.ps1`
6. Install Flask:
   `pip install -r requirements.txt`
7. Start the application:
   `python app.py`
8. Open this address in your browser:
   `http://127.0.0.1:5000`

The SQLite database file `food_ordering.db` is created automatically the first time the application starts.

## Architecture note
This is a monolithic application: all modules run inside one Flask application and use one SQLite database. Payment is only simulated; do not enter real payment details.
