import logging
from modules.jira_api import JiraAPI
from modules.trello_api import TrelloAPI
from modules.sync_mapper import map_jira_to_trello, map_trello_to_jira

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SyncEngine:
    def __init__(self, jira_project_key, trello_board_name):
        self.jira = JiraAPI()
        self.trello = TrelloAPI()
        self.jira_project_key = jira_project_key
        self.trello_board_name = trello_board_name
        self.trello_board_id = None
        self.trello_lists = {}

    def _get_trello_board(self):
        """Znajdź tablicę Trello po ID lub nazwie"""
        boards = self.trello.get_boards()
        for board in boards:
            if board['id'] == self.trello_board_name or board['name'] == self.trello_board_name:
                self.trello_board_id = board['id']
                logger.info(f"Znaleziono tablicę Trello: {board['name']}")
                return True
        logger.error(f"Nie znaleziono tablicy: {self.trello_board_name}")
        return False

    def _get_trello_lists(self):
        """Pobierz listy z tablicy Trello"""
        if not self.trello_board_id:
            return False
        lists = self.trello.get_lists(self.trello_board_id)
        for lst in lists:
            self.trello_lists[lst['name']] = lst['id']
        logger.info(f"Pobrano listy Trello: {list(self.trello_lists.keys())}")
        return True

    def sync_jira_to_trello(self):
        """Synchronizacja Jira → Trello"""
        print("\n=== Synchronizacja Jira → Trello ===")

        if not self._get_trello_board():
            return False
        if not self._get_trello_lists():
            return False

        # Pobierz istniejące karty z Trello
        existing_cards = self.trello.get_cards(self.trello_board_id)
        existing_names = [c['name'] for c in existing_cards]

        # Pobierz zadania z Jiry
        issues = self.jira.get_issues(self.jira_project_key)

        synced = 0
        skipped = 0

        for issue in issues:
            mapped = map_jira_to_trello(issue)
            if not mapped:
                continue

            # Sprawdź czy karta już istnieje
            if mapped['name'] in existing_names:
                print(f"⏭️  Pominięto (już istnieje): {mapped['name']}")
                skipped += 1
                continue

            # Znajdź odpowiednią listę w Trello
            list_name = mapped['trello_list']
            list_id = self.trello_lists.get(list_name)

            if not list_id:
                # Jeśli nie ma listy użyj pierwszej dostępnej
                list_id = list(self.trello_lists.values())[0]

            # Utwórz kartę w Trello
            card = self.trello.create_card(
                list_id=list_id,
                name=mapped['name'],
                description=mapped['desc']
            )

            if card:
                print(f"✅ Dodano do Trello: {mapped['name']} → {list_name}")
                synced += 1
            else:
                print(f"❌ Błąd dodawania: {mapped['name']}")

        print(f"\nWynik: {synced} dodano, {skipped} pominięto")
        return True

    def sync_trello_to_jira(self):
        """Synchronizacja Trello → Jira"""
        print("\n=== Synchronizacja Trello → Jira ===")

        if not self._get_trello_board():
            return False
        if not self._get_trello_lists():
            return False

        # Pobierz istniejące zadania z Jiry
        existing_issues = self.jira.get_issues(self.jira_project_key)
        existing_summaries = [i['fields']['summary'] for i in existing_issues]

        synced = 0
        skipped = 0

        # Dla każdej listy pobierz karty
        for list_name, list_id in self.trello_lists.items():
            cards = self.trello.get_cards(self.trello_board_id)
            cards_in_list = [c for c in cards if c.get('idList') == list_id]

            for card in cards_in_list:
                mapped = map_trello_to_jira(card, list_name)
                if not mapped:
                    continue

                # Sprawdź czy zadanie już istnieje
                if mapped['summary'] in existing_summaries:
                    print(f"⏭️  Pominięto (już istnieje): {mapped['summary']}")
                    skipped += 1
                    continue

                # Utwórz zadanie w Jirze
                issue = self.jira.create_issue(
                    project_key=self.jira_project_key,
                    summary=mapped['summary'],
                    description=mapped['description']
                )

                if issue:
                    print(f"✅ Dodano do Jiry: {mapped['summary']}")
                    synced += 1
                else:
                    print(f"❌ Błąd dodawania: {mapped['summary']}")

        print(f"\nWynik: {synced} dodano, {skipped} pominięto")
        return True


# Test modułu
if __name__ == "__main__":
    engine = SyncEngine(

        jira_project_key="KAN",
        trello_board_name="6a22d968eb217a66973b91db"
    )
    engine.sync_trello_to_jira()
