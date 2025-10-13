import os.path
import sys
import yaml
from atlassian import Jira
import logging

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


jql_request = f"project = OCC AND issuetype = Epic AND Status = Done"
epic_quarter_reply = jira_client.jql(jql_request)

for issue in epic_quarter_reply["issues"]:
    if "customfield_10006" not in issue["fields"]:
        continue
    print("")
    print("Processing " + str(issue["key"]) + " : "+ str(issue["fields"]["customfield_10006"]))
    if issue["fields"]["customfield_10006"].startswith("DONE"):
        print("Already ended")
        continue
    print("Updating title")
    jira_client.issue_update(issue["key"], fields={"customfield_10006": "DONE - " + issue["fields"]["customfield_10006"]})



