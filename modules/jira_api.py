import os
import requests
import logging
from dotenv import load_dotenv

load_dotenv()

# Konfiguracja logowania
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JiraAPI:
    def __init__(self):
        self.base_url = os.getenv('JIRA_BASE_URL')
        self.email = os.getenv('JIRA_EMAIL')
        self.token = os.getenv('JIRA_API_TOKEN')
        self.auth = (self.email, self.token)
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

    def get_projects(self):
        """Pobiera listę wszystkich projektów"""
        try:
            url = f"{self.base_url}/rest/api/3/project"
            response = requests.get(url, auth=self.auth, headers=self.headers)
            response.raise_for_status()
            projects = response.json()
            logger.info(f"Pobrano {len(projects)} projektów")
            return projects
        except Exception as e:
            logger.error(f"Błąd pobierania projektów: {e}")
            return []

    def get_issues(self, project_key):
        """Pobiera zadania z projektu"""
        try:
            url = f"{self.base_url}/rest/api/3/search/jql"
            params = {
                "jql": f"project = {project_key}",
                "maxResults": 50,
                "fields": ["summary", "description", "status", "priority", "issuetype"]#
            }
            response = requests.get(url, auth=self.auth, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            issues = data.get('issues', [])
            logger.info(f"Pobrano {len(issues)} zadań z projektu {project_key}")
            return issues
        except Exception as e:
            logger.error(f"Błąd pobierania zadań: {e}")
            return []
    def create_issue(self, project_key, summary, description="", issue_type="Task"):
        """Tworzy nowe zadanie"""
        try:
            url = f"{self.base_url}/rest/api/3/issue"
            payload = {
                "fields": {
                    "project": {"key": project_key},
                    "summary": summary,
                    "description": {
                        "type": "doc",
                        "version": 1,
                        "content": [{"type": "paragraph", "content": [{"type": "text", "text": description}]}]
                    },
                    "issuetype": {"name": issue_type}
                }
            }
            response = requests.post(url, auth=self.auth, headers=self.headers, json=payload)
            response.raise_for_status()
            issue = response.json()
            logger.info(f"Utworzono zadanie: {issue['key']}")
            return issue
        except Exception as e:
            logger.error(f"Błąd tworzenia zadania: {e}")
            return None

    def update_issue(self, issue_key, summary=None, description=None):
        """Aktualizuje istniejące zadanie"""
        try:
            url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
            fields = {}
            if summary:
                fields["summary"] = summary
            if description:
                fields["description"] = {
                    "type": "doc",
                    "version": 1,
                    "content": [{"type": "paragraph", "content": [{"type": "text", "text": description}]}]
                }
            response = requests.put(url, auth=self.auth, headers=self.headers, json={"fields": fields})
            response.raise_for_status()
            logger.info(f"Zaktualizowano zadanie: {issue_key}")
            return True
        except Exception as e:
            logger.error(f"Błąd aktualizacji zadania: {e}")
            return False

    def get_issue(self, issue_key):
        """Pobiera szczegóły zadania"""
        try:
            url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
            response = requests.get(url, auth=self.auth, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Błąd pobierania zadania {issue_key}: {e}")
            return None


# Test modułu
if __name__ == "__main__":
    jira = JiraAPI()
    print("=== Test modułu Jira ===")
    projects = jira.get_projects()
    for p in projects:
        print(f"Projekt: {p['key']} – {p['name']}")
