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


def check_is_epic(issue):
    if issue["fields"]["issuetype"]["name"] == "Epic":
        return True
    return False

if len(sys.argv) < 3:
    error(f"migrate_issues_quarter.py OCC-860 OCC-1558")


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



source_epic_key = sys.argv[1]
target_epic_key = sys.argv[2]

source_epic = jira_client.get_issue(source_epic_key)
if not check_is_epic(source_epic):
    error("Source is not an Epic")

target_epic = jira_client.get_issue(target_epic_key)
if not check_is_epic(target_epic):
    error("Source is not an Epic")

jql_request = f'"Epic Link" = {source_epic_key} AND status != "DONE"'
issues_in_epic_reply = jira_client.jql(jql_request)
issues_in_epic = issues_in_epic_reply["issues"]

while issues_in_epic_reply["total"] == issues_in_epic_reply["maxResults"]:
    issues_in_epic_reply = jira_client.jql(jql_request, start=len(issues_in_epic))
    issues_in_epic += issues_in_epic_reply["issues"]

#print(len(issues_in_epic))
#print(yaml.dump(issues_in_epic))
fields = { "customfield_10005": target_epic_key }

for issue in issues_in_epic:
    print("migrating " + str(issue["key"]) + " from epic : "+ str(source_epic_key) + " to : "+ str(target_epic_key))
    jira_client.update_issue_field(issue["key"], fields)
