import os.path
import sys
import yaml
from atlassian import Jira

DEFAULT_JIRA_CREDS_FILE = "jira_credentials.env"
JIRA_USERNAME = os.getenv("JIRA_USERNAME")
JIRA_PASSWORD = os.getenv("JIRA_PASSWORD")
JIRA_URL = "https://jira.agilefabric.fr.carrefour.com"

def error(msg):
    print("ERROR:", msg)
    print("exit")
    sys.exit(1)


if len(sys.argv) < 2:
    error(f"get_issue.py OCC-1124")


if os.path.exists(DEFAULT_JIRA_CREDS_FILE) and not (JIRA_USERNAME and JIRA_PASSWORD):
    with open(DEFAULT_JIRA_CREDS_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if line.startswith("JIRA_USERNAME"):
                JIRA_USERNAME = line.split("=", 1)[1]
            elif line.startswith("JIRA_PASSWORD"):
                JIRA_PASSWORD = line.split("=", 1)[1]
if not (JIRA_USERNAME and JIRA_PASSWORD):
    error("JIRA_USERNAME and JIRA_PASSWORD must be set")

jira_client = Jira(url=JIRA_URL, username=JIRA_USERNAME, password=JIRA_PASSWORD)

issue = yaml.dump(jira_client.issue(sys.argv[1]), sys.stdout)

print(issue)

