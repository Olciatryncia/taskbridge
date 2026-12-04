import os
import requests
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Mapowanie statusów Jira → Trello
STATUS_JIRA_TO_TRELLO = {
    "Do zrobienia": "Do zrobienia",
    "W toku": "W trakcie",
    "W trakcie weryfikacji": "W recenzji",
    "Gotowe": "Zrobione"
}

# Mapowanie statusów Trello → Jira
STATUS_TRELLO_TO_JIRA = {
    "Do zrobienia": "Do zrobienia",
    "W trakcie": "W toku",
    "W recenzji": "W trakcie weryfikacji",
    "Zrobione": "Gotowe"
}

def map_jira_to_trello(jira_issue):
    """Konwertuje zadanie z Jiry na kartę Trello"""
    try:
        fields = jira_issue.get('fields', {})
        summary = jira_issue.get('fields', {}).get('summary') or jira_issue.get('summary', 'Brak tytułu')
        description = ""

        # Pobierz opis jeśli istnieje
        desc_field = fields.get('description')
        if desc_field and isinstance(desc_field, dict):
            contents = desc_field.get('content', [])
            for block in contents:
                for inline in block.get('content', []):
                    if inline.get('type') == 'text':
                        description += inline.get('text', '')

        # Pobierz status
        status = fields.get('status', {}).get('name', 'Do zrobienia')
        trello_list = STATUS_JIRA_TO_TRELLO.get(status, 'Do zrobienia')

        return {
            'name': summary,
            'desc': description,
            'trello_list': trello_list,
            'jira_key': jira_issue.get('key')
        }
    except Exception as e:
        logger.error(f"Błąd mapowania Jira → Trello: {e}")
        return None

def map_trello_to_jira(trello_card, list_name):
    """Konwertuje kartę Trello na zadanie Jiry"""
    try:
        name = trello_card.get('name', 'Brak tytułu')
        description = trello_card.get('desc', '')
        jira_status = STATUS_TRELLO_TO_JIRA.get(list_name, 'Do zrobienia')

        return {
            'summary': name,
            'description': description,
            'status': jira_status,
            'trello_id': trello_card.get('id')
        }
    except Exception as e:
        logger.error(f"Błąd mapowania Trello → Jira: {e}")
        return None


# Test modułu
if __name__ == "__main__":
    print("=== Test mapowania ===")

    # Przykładowe zadanie z Jiry
    test_jira = {
        'key': 'KAN-1',
        'fields': {
            'summary': 'Produkcja partii nr 001',
            'description': None,
            'status': {'name': 'Do zrobienia'}
        }
    }

    # Przykładowa karta z Trello
    test_trello = {
        'id': 'abc123',
        'name': 'Budżet na Q3 2024',
        'desc': 'Przygotowanie budżetu'
    }

    wynik_jira = map_jira_to_trello(test_jira)
    print(f"Jira → Trello: {wynik_jira}")

    wynik_trello = map_trello_to_jira(test_trello, 'Do zrobienia')
    print(f"Trello → Jira: {wynik_trello}")