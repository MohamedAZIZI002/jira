import os.path
import sys
import yaml
from atlassian import Jira
import logging


labels = ["CIF", "KR"]   # on variabilisera de argv, quand le besoin arrivera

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

for label in labels:

    jql_request = f"project = OCC AND issuetype = Epic AND Labels = {label} AND Status != Done"
    epic_quarter_reply = jira_client.jql(jql_request)

    for issue in epic_quarter_reply["issues"]:
        if "customfield_10006" not in issue["fields"]:
            continue
        print("")
        print("Processing " + str(issue["key"]) + " : "+ str(issue["fields"]["customfield_10006"]))

        sublabels = []
        for epiclabel in issue["fields"]["labels"]:
            if epiclabel.startswith(label):
                sublabels.append(epiclabel)
        sublabels.append(label)

        source_epic_key = issue["key"]

        jql_sub_request = f'"Epic Link" = {source_epic_key} AND status != "DONE"'
        issues_in_epic_reply = jira_client.jql(jql_sub_request)
        issues_in_epic = issues_in_epic_reply["issues"]

        for issue in issues_in_epic:
            labels = issue["fields"]["labels"]
            changed = False
            for sublabel in sublabels:
                if sublabel not in labels:
                    labels.append(sublabel)
                    changed = True
            if changed:
                print(labels)
                print(f"adding {label} Label to " + str(issue["key"]) + " from epic : "+ str(source_epic_key))
                jira_client.update_issue_field(issue["key"], { "labels": labels })
