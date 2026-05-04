import json
import os
import time
from datetime import datetime

# Fayl adları
USER_FILE = "users.json"
PRODUCTS_FILE = "products.json"

def load_data(filename):
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    return []

def save_data(filename, data):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

def log_event(username, message):
    filename = f"history_{username}.log"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")

def initialize_system():
    if not os.path.exists(USER_FILE):
        default_users = [{
            "username": "student1",
            "password": "123",
            "balance": 100000.0,
            "failed_attempts": 0,
            "lock_until": None
        }]
        save_data(USER_FILE, default_users)
    
    if not os.path.exists(PRODUCTS_FILE):
        products = {
            "Geyimler": [
                {"id": 1, "name": "T-Shirt", "price": 12.50},
                {"id": 2, "name": "Hoodie", "price": 45.00},
                {"id": 3, "name": "Jeans", "price": 60.00}
            ],
            "Elektronika": [
                {"id": 1, "name": "Qulaqlıq", "price": 35.00},
                {"id": 2, "name": "Powerbank", "price": 25.00}
            ]
        }
        save_data(PRODUCTS_FILE, products)



def login(users):
    username = input("\nIstifadeci adi: ")
    user = next((u for u in users if u["username"] == username), None)
            
    if not user:
        print("Istifadeci tapilmadi!")
        return None

    if user["lock_until"] is not None:
        if time.time() < user["lock_until"]:
            qalan = int(user["lock_until"] - time.time())
            print(f"Hesab bloklanib! {qalan} saniye gozleyin.")
            return None

    password = input("Sifreni daxil edin: ")
    
    if user["password"] == password:
        print(f"\nXos geldiniz, {username}!")
        user["failed_attempts"] = 0
        user["lock_until"] = None
        save_data(USER_FILE, users)
        log_event(username, "LOGIN_SUCCESS")
        return user
    else:
        user["failed_attempts"] += 1
        print(f"Sehv sifre! (Cehd: {user['failed_attempts']}/3)")
        if user["failed_attempts"] >= 3:
            user["lock_until"] = time.time() + 10
            log_event(username, "LOGIN_FAIL -> COOLDOWN 10s")
        save_data(USER_FILE, users)
        return None


def show_categories(products_data, user):
    categories = list(products_data.keys())
    while True:
        print("\n--- Kateqoriyalar ---")
        for i, cat in enumerate(categories, 1):
            print(f"{i}. {cat}")
        print("0. Geri")
        
        choice = input("Secim edin: ")
        if choice == "0": break
        
        if choice.isdigit() and 1 <= int(choice) <= len(categories):
            cat_name = categories[int(choice)-1]
            show_products(cat_name, products_data[cat_name], user)

def show_products(cat_name, items, user):
    print(f"\n--- {cat_name} ---")
    for item in items:
        print(f"ID: {item['id']} | {item['name']} - {item['price']} AZN")
    
    prod_id = input("\nMehsul ID daxil et (Geri ucun Enter): ")
    if not prod_id: return

    product = next((i for i in items if str(i['id']) == prod_id), None)
    if product:
        qty = input(f"{product['name']} ucun miqdar: ")
        if qty.isdigit() and int(qty) > 0:
            qty = int(qty)
            action = input("Sebete elave et (B) | Favorit (F) | Legv (X): ").upper()
            
            if action == 'B':
                basket_file = f"basket_{user['username']}.json"
                basket = load_data(basket_file)
                basket.append({
                    "category": cat_name,
                    "product": product['name'],
                    "unit": product['price'],
                    "qty": qty,
                    "line_total": product['price'] * qty
                })
                save_data(basket_file, basket)
                log_event(user['username'], f"BASKET_ADD ({cat_name}/{product['name']} x{qty})")
                print("Sebete elave edildi!")


initialize_system()
users_db = load_data(USER_FILE)
prods_db = load_data(PRODUCTS_FILE)

print("--- MINI MARKET SISTEMINE XOS GELMISINIZ ---")

active_user = None
while not active_user:
    active_user = login(users_db)

while True:
    print(f"\n--- ANA MENYU (Balans: {active_user['balance']} AZN) ---")
    print("1. Kateqoriyalar")
    print("2. Sebetim")
    print("3. Balansimi goster")
    print("0. Cixis")
    
    m_choice = input("Secim: ")
    
    if m_choice == "1":
        show_categories(prods_db, active_user)
    elif m_choice == "2":
        b_file = f"basket_{active_user['username']}.json"
        basket = load_data(b_file)
        total = sum(item['line_total'] for item in basket)
        print(f"\nSebetiniz (Cemi: {total} AZN):")
        for i, item in enumerate(basket):
            print(f"{item['product']} x{item['qty']} = {item['line_total']} AZN")
        
        if basket and input("\nCheckout edilsin? (h/y): ").lower() == 'h':
            if active_user['balance'] >= total:
                active_user['balance'] -= total
                save_data(USER_FILE, users_db)
                save_data(b_file, []) # Sebeti temizle
                log_event(active_user['username'], f"CHECKOUT_SUCCESS total={total}")
                print("Alis tamamlandi!")
            else:
                print("Balans kifayet etmir!")
    elif m_choice == "3":
        print(f"\nCari balans: {active_user['balance']} AZN")
    elif m_choice == "0":
        print("Sag olun!")
        break