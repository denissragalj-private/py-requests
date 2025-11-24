import requests
import os
import time
import re # Uvozimo 're' za čišćenje naziva datoteka

# URL API-ja za recepte
URL = 'https://dummyjson.com/recipes'

# Definiranje ciljane mape za spremanje: "photos/recepti"
SAVE_DIR = os.path.join('photos', 'recepti')

def sanitize_filename(name):
    """
    Čisti ime datoteke od znakova koji nisu dopušteni u većini operacijskih sustava
    i zamjenjuje ih podcrtom.
    """
    # Zamjenjujemo nevažeće znakove (_/:*?"<>|) s podcrtom
    name = re.sub(r'[\\/:*?"<>|]', '_', name)
    # Uklanjamo sve vodeće i prateće razmake
    name = name.strip()
    return name

def download_recipe_images(api_url, save_directory):
    """
    Preuzima recepte, izdvaja URL-ove slika i sprema slike koristeći ime jela.
    """
    
    # 1. Kreiranje mape ako ne postoji
    try:
        os.makedirs(save_directory, exist_ok=True)
        print(f"Mapa '{save_directory}' je spremna za spremanje slika.")
    except Exception as e:
        print(f"Greška pri kreiranju mape: {e}")
        return

    # 2. Preuzimanje JSON podataka
    try:
        response = requests.get(api_url)
        response.raise_for_status() 
        data = response.json()
        
    except requests.exceptions.RequestException as ex:
        print(f'Dogodila se greška pri preuzimanju JSON podataka: {ex}')
        return

    # 3. Izdvajanje URL-ova slika i preuzimanje datoteka
    recipes_list = data.get('recipes', []) 
    
    if not recipes_list:
        print("Nema recepata za obradu.")
        return

    print(f"Pronađeno je {len(recipes_list)} recepata. Započinjem preuzimanje...")
    
    for recipe in recipes_list:
        image_url = recipe.get('image')
        # Uzimamo ime recepta ili generičko ime ako ime ne postoji
        recipe_name = recipe.get('name', f"ID_{recipe.get('id', 'nepoznato')}")
        
        if image_url:
            
            # 1. Sanitizacija (čišćenje) imena jela
            sanitized_name = sanitize_filename(recipe_name)
            
            # 2. Kreiranje naziva datoteke s traženim '.png' nastavkom
            # NAPOMENA: Iako je tražen '.png', API vraća slike u drugom formatu (.webp ili .jpeg).
            # Spremamo sadržaj kako jest, ali s ekstenzijom .png. Za pravu konverziju u PNG
            # bila bi potrebna biblioteka poput Pillow.
            file_name = f"{sanitized_name}.png" 
            
            # Kreiranje pune putanje do datoteke
            file_path = os.path.join(save_directory, file_name)
            
            try:
                # Novi zahtjev za PREUZIMANJE BINARNE SLIKE
                image_response = requests.get(image_url, stream=True)
                image_response.raise_for_status()

                # Spremanje slike (binarni zapis, 'wb')
                with open(file_path, 'wb') as file:
                    # Koristimo iter_content za efikasno spremanje
                    for chunk in image_response.iter_content(chunk_size=8192):
                        file.write(chunk)
                
                print(f"✅ Uspješno spremljeno: '{recipe_name}' kao '{file_name}'")

            except requests.exceptions.RequestException as e:
                print(f"❌ Greška pri preuzimanju slike za recept '{recipe_name}': {e}")
                
            # Kratka pauza radi usporavanja zahtjeva
            time.sleep(0.1) 
        else:
            print(f"⚠️ Recept '{recipe_name}' nema definiran 'image' URL.")

    print("\nPreuzimanje slika je završeno!")

# Pokretanje glavne funkcije
if __name__ == "__main__":
    download_recipe_images(URL, SAVE_DIR)