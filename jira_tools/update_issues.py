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
    error(f"update_issue.py OCC-1124")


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



input_file = sys.argv[1]

if not os.path.exists(input_file):
    error(f"the file {input_file} doesn't exists")


with open(input_file, "r", encoding="utf-8") as f:
    source = yaml.safe_load(f.read())

for key in source["issues"]:

    fields = dict()

    if "epic" in source:
        fields["customfield_10005"] = source["epic"]

    print(fields)

    jira_client.update_issue_field(key, fields)
