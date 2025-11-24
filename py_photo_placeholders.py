import requests
import time


BASE_PHOTO_URL = 'https://placehold.co'

#  https://placehold.co/600x400/png
def get_random_photo() -> str:
    place_hold_name = f'{a}x{b}'
    PHOTO_URL = f'{BASE_PHOTO_URL}/{place_hold_name}/png'
    try:
        response = requests.get(PHOTO_URL)
        # response = requests.get(URL)
        response.raise_for_status()

        # content je binary -> odnosno file i koristi se za dohvat slika ili drugih datoteka
        with open(f'./photos/Placeholders/Placeholders-{place_hold_name}.png', 'wb') as photo:
            photo.write(response.content)
            return f'Datoteka "Placeholders-{place_hold_name}.png" je uspjesno kreirana!'

    except Exception as ex:
        print(f'Dogodila se greska: {ex}')


for a in range(600,1000,50):
    for b in range(600,1000,50):
        get_random_photo()
        time.sleep(2)