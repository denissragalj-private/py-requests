import requests
import os
import time
import re

# URL API-ja za recepte
URL = 'https://dummyjson.com/recipes'

# Definiranje ciljane mape: "photos/recipes_lujo_gem"
SAVE_DIR = os.path.join('photos', 'recipes_lujo_gem')

def sanitize_filename(name):
    """
    Čisti ime datoteke od nevažećih znakova i zamjenjuje razmake podcrtom.
    """
    # Uklanjanje nevažećih znakova (poput: \/:*?"<>|)
    cleaned_name = re.sub(r'[\\/:*?"<>|]', '', name)
    # Zamjena razmaka podcrtama
    cleaned_name = cleaned_name.replace(' ', '_')
    # Ograničavanje duljine imena datoteke
    return cleaned_name[:100].strip()

# --- 1. Provjera i kreiranje mape ---
try:
    # Kreira mapu (rekurzivno, uključujući 'photos') ako ne postoji
    os.makedirs(SAVE_DIR, exist_ok=True)
    print(f"Mapa '{SAVE_DIR}' je spremna.")
except Exception as e:
    print(f"FATALNA GREŠKA: Ne mogu kreirati mapu {SAVE_DIR}. Prekidam izvršavanje. Greška: {e}")
    exit()

# --- 2. Preuzimanje liste recepata ---
try:
    response = requests.get(URL)
    # Ako status nije 200, podigni iznimku (bolje nego ručno provjeravati)
    response.raise_for_status() 
    recipes_data = response.json()
    
    recipes_list = recipes_data.get('recipes', [])
    
    if not recipes_list:
        print("Nema pronađenih recepata za preuzimanje.")
        exit()

    print(f"Pronađeno je {len(recipes_list)} recepata. Započinjem preuzimanje slika...")

except requests.exceptions.RequestException as ex:
    # Uhvati greške pri spajanju ili HTTP greške
    print(f'GREŠKA: Dogodila se greška pri preuzimanju JSON podataka: {ex}')
    exit()

# --- 3. Iteracija i preuzimanje svake slike ---
for recipe in recipes_list:
    recipe_image_url = recipe.get('image')
    recipe_name = recipe.get('name', f"ID_{recipe.get('id', 'unknown')}")

    if recipe_image_url:
        try:
            # 3.1. Sanitizacija imena i ekstenzija datoteke
            sanitized_name = sanitize_filename(recipe_name)
            
            # Dohvaćanje originalne ekstenzije s URL-a (npr. 'webp', 'jpg')
            file_ext = recipe_image_url.split('.')[-1].lower().split('?')[0]
            
            # Ako je ekstenzija preduga ili čudna, koristimo 'dat'
            if len(file_ext) > 5 or not file_ext.isalpha():
                 file_ext = 'dat'
            
            # Kreiranje konačnog naziva datoteke
            file_name = f"{sanitized_name}.{file_ext}"
            file_path = os.path.join(SAVE_DIR, file_name)
            
            # 3.2. Preuzimanje binarne slike (Novi zahtjev za svaku sliku)
            image_response = requests.get(recipe_image_url, stream=True)
            image_response.raise_for_status()

            # 3.3. Spremanje u datoteku
            with open(file_path, 'wb') as file_writer:
                # Koristimo iter_content za efikasno rukovanje datotekama
                for chunk in image_response.iter_content(chunk_size=8192):
                    if chunk:
                        file_writer.write(chunk)

            print(f"✅ Preuzeto: '{recipe_name}' spremljeno kao '{file_name}'")

        except requests.exceptions.RequestException as ex:
            print(f"❌ Greška pri preuzimanju slike za '{recipe_name}': {ex}")
        except Exception as ex:
            print(f"❌ Neidentificirana greška kod '{recipe_name}': {ex}")

    else:
        print(f"⚠️ Preskočeno: Recept '{recipe_name}' nema definiran URL slike.")
    
    # Kraća pauza za ograničenje stope zahtjeva (0.1 sekunde je dovoljno)
    time.sleep(0.1)

print("\n--- ZAVRŠENO: Sve slike su preuzete i spremljene u mapu photos/recepti. ---")