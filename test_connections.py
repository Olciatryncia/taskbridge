import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_jira():
    url = f"{os.getenv('JIRA_BASE_URL')}/rest/api/3/myself"
    response = requests.get(
        url,
        auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN')),
        headers={"Accept": "application/json"}
    )
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Jira OK – zalogowano jako: {data['displayName']}")
    else:
        print(f"❌ Jira błąd {response.status_code}: {response.text}")
def test_trello():
    url = "https://api.trello.com/1/members/me"
    params = {
        "key": os.getenv('TRELLO_API_KEY'),
        "token": os.getenv('TRELLO_TOKEN')
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Trello OK – zalogowano jako: {data['fullName']}")
    else:
        print(f"❌ Trello błąd {response.status_code}: {response.text}")

if __name__ == "__main__":
    print("=== Test połączeń API ===")
    test_jira()
    test_trello()