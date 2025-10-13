import os.path
import sys
import yaml
from atlassian import Jira
import logging
import datetime


labels = ["Q1", "Q2", "Q3", "Q4"]   # on variabilisera de argv, quand le besoin arrivera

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

issue_to_updates = []

#####################################
# Enable DEBUG logging
#####################################
# logging.basicConfig(stream=sys.stderr, level=logging.DEBUG)

for label in labels:

    jql_request = f"project = OCC AND issuetype = Epic AND Labels = {label} AND (Labels = CIF OR Labels = KR) AND Status != Done"
    epic_quarter_reply = jira_client.jql(jql_request)

    for epicIssue in epic_quarter_reply["issues"]:
        if "customfield_10006" not in epicIssue["fields"]:
            continue
        print("")
        print("Processing " + label + " " + str(epicIssue["key"]) + " : "+ str(epicIssue["fields"]["customfield_10006"]), flush=True)

        source_epic_key = epicIssue["key"]

        jql_sub_request = f'"Epic Link" = {source_epic_key}'
        issues_in_epic_reply = jira_client.jql(jql_sub_request, fields=["status"])
        issues_in_epic = issues_in_epic_reply["issues"]

        # Get the end date of the current quarter

        quarter = datetime.date.today()
        if label == "Q1":
            quarter = quarter.replace(month = 3, day = 31)
        if label == "Q2":
            quarter = quarter.replace(month = 6, day = 30)
        if label == "Q3":
            quarter = quarter.replace(month = 9, day = 30)
        if label == "Q4":
            quarter = quarter.replace(month = 12, day = 31)

        # Set the end date of the epic to the end date of the quarter
        jira_client.update_issue_field(source_epic_key, {"customfield_24501": str(quarter)})
        print(f"Updated epic due date to: {quarter}")

#        sys.exit(1)

        countstatusnotstarted = 0
        countstatusdone = 0
        countstatusprogress = 0

        for issue in issues_in_epic:
            status = issue["fields"]["status"]["name"]

            if status == "Done":
                countstatusdone += 1
            elif (status == "Product Backlog" or status == "Ready for dev"):
                countstatusnotstarted += 1
            else:
                countstatusprogress += 1

        print(f"Done : {countstatusdone}, In progress : {countstatusprogress}, Backlog : {countstatusnotstarted}")

        if countstatusdone + countstatusprogress + countstatusnotstarted == 0:
            print("No issues in epic")
            continue

        # Update the status of the epic based on the counters
        if countstatusdone == len(issues_in_epic):
            new_status = "Done"
        elif countstatusnotstarted == len(issues_in_epic):
            new_status = "To Do"
        else:
            new_status = "In progress"

        status = epicIssue["fields"]["status"]["name"]
        if new_status == status:
            print(f"No change in status {status} to {new_status}")
            continue

        if new_status != "Product Backlog":
            # Update the epic's status in Jira
            if epicIssue["fields"]["assignee"] is None:
                fields = { "assignee" : { "name": "matthieu_tudury" } }
                jira_client.update_issue_field(source_epic_key, fields)
            # jira_client.issue_transition(source_epic_key, new_status)
            issue_to_updates.append({ "key": source_epic_key, "from": status, "to": new_status })
            print(f"Updated epic status from: {status} to: {new_status}")

print("")
print("")

for issue in issue_to_updates:
    print(f"{issue['key']} - from : {issue['from']} - to : {issue['to']}")
