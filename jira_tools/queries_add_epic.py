import os.path
import sys
import yaml
from atlassian import Jira
import logging

query = sys.argv[1]
target_epic_key = sys.argv[2]

DEFAULT_JIRA_CREDS_FILE = "jira_credentials.env"
JIRA_USERNAME = os.getenv("JIRA_USERNAME")
JIRA_PASSWORD = os.getenv("JIRA_PASSWORD")
JIRA_URL = "https://jira.agilefabric.fr.carrefour.com"

def error(msg):
    print("ERROR:", msg)
    print("exit")
    sys.exit(1)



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


#####################################
# Enable DEBUG logging
#####################################
# logging.basicConfig(stream=sys.stderr, level=logging.DEBUG)
issues_reply = jira_client.jql(query)

for issue in issues_reply["issues"]:
    key = issue["key"]
    labels = issue["fields"]["labels"]
    changed = False
    if issue["fields"]["customfield_10005"] != target_epic_key:
        changed = True
    if changed:
        res = input(f"Setting EPIC : {target_epic_key} Label to issue " + str(issue["key"]) + "  "+ str(issue["fields"]["summary"]) +" ? (y/n) : ")
        if res == "y":
            jira_client.update_issue_field(issue["key"], { "customfield_10005": target_epic_key })
            print("updated")
