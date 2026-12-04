import os
import requests
import logging
from dotenv import load_dotenv

load_dotenv()

# Konfiguracja logowania
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TrelloAPI:
    def __init__(self):
        self.api_key = os.getenv('TRELLO_API_KEY')
        self.token = os.getenv('TRELLO_TOKEN')
        self.base_url = "https://api.trello.com/1"
        self.params = {
            "key": self.api_key,
            "token": self.token
        }

    def get_boards(self):
        """Pobiera listę wszystkich tablic"""
        try:
            url = f"{self.base_url}/members/me/boards"
            response = requests.get(url, params=self.params)
            response.raise_for_status()
            boards = response.json()
            logger.info(f"Pobrano {len(boards)} tablic")
            return boards
        except Exception as e:
            logger.error(f"Błąd pobierania tablic: {e}")
            return []

    def get_lists(self, board_id):
        """Pobiera listy z tablicy"""
        try:
            url = f"{self.base_url}/boards/{board_id}/lists"
            response = requests.get(url, params=self.params)
            response.raise_for_status()
            lists = response.json()
            logger.info(f"Pobrano {len(lists)} list z tablicy {board_id}")
            return lists
        except Exception as e:
            logger.error(f"Błąd pobierania list: {e}")
            return []

    def get_cards(self, board_id):
        """Pobiera karty z tablicy"""
        try:
            url = f"{self.base_url}/boards/{board_id}/cards"
            response = requests.get(url, params=self.params)
            response.raise_for_status()
            cards = response.json()
            logger.info(f"Pobrano {len(cards)} kart z tablicy {board_id}")
            return cards
        except Exception as e:
            logger.error(f"Błąd pobierania kart: {e}")
            return []

    def create_card(self, list_id, name, description=""):
        """Tworzy nową kartę"""
        try:
            url = f"{self.base_url}/cards"
            payload = {
                **self.params,
                "idList": list_id,
                "name": name,
                "desc": description
            }
            response = requests.post(url, params=payload)
            response.raise_for_status()
            card = response.json()
            logger.info(f"Utworzono kartę: {card['name']}")
            return card
        except Exception as e:
            logger.error(f"Błąd tworzenia karty: {e}")
            return None

    def update_card(self, card_id, name=None, description=None):
        """Aktualizuje istniejącą kartę"""
        try:
            url = f"{self.base_url}/cards/{card_id}"
            payload = {**self.params}
            if name:
                payload["name"] = name
            if description:
                payload["desc"] = description
            response = requests.put(url, params=payload)
            response.raise_for_status()
            logger.info(f"Zaktualizowano kartę: {card_id}")
            return True
        except Exception as e:
            logger.error(f"Błąd aktualizacji karty: {e}")
            return False


# Test modułu
if __name__ == "__main__":
    trello = TrelloAPI()
    print("=== Test modułu Trello ===")
    boards = trello.get_boards()
    for b in boards:
        print(f"Tablica: {b['id']} – {b['name']}")