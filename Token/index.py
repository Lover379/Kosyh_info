import requests
from key import API_KEY

STEAM_ID = '76561199038725869'

def get_steam_library(api_key, steam_id):
    url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"
    
    params = {
        'key': api_key,
        'steamid': steam_id,
        'format': 'json',
        'include_appinfo': True,
        'include_played_free_games': True
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        if 'response' not in data or 'games' not in data['response']:
            print("---")
            print("Ошибка: Игры не получены.")
            print("Убедись, что в Steam: Профиль -> Редактировать -> Приватность")
            print("Везде стоит 'Открытый' (включая 'Доступ к игровой информации').")
            return

        games = data['response']['games']
        total_minutes = 0

        print(f"\n{'Название игры':<40} | {'Время (часы)':<10}")
        print("-" * 55)

        sorted_games = sorted(games, key=lambda x: x.get('playtime_forever', 0), reverse=True)

        for game in sorted_games:
            name = game.get('name', 'Неизвестная игра')
            playtime = game.get('playtime_forever', 0)
            
            if playtime > 0:
                hours = round(playtime / 60, 1)
                total_minutes += playtime
                print(f"{name[:38]:<40} | {hours:<10}")

        print("-" * 55)
        print(f"ИТОГО: {round(total_minutes / 60, 1)} ч. в библиотеке Steam.")

    except requests.exceptions.RequestException as e:
        print(f"Ошибка сети: {e}")
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")

if __name__ == "__main__":
    get_steam_library(API_KEY, STEAM_ID)