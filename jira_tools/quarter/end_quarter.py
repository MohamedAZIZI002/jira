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


if len(sys.argv) < 2:
    error(f"end_quarter.py Q1")

quarter = sys.argv[1]
newquarter = ""

if quarter == "Q1":
    newquarter = "Q2"
elif quarter == "Q2":
    newquarter = "Q3"
elif quarter == "Q3":
    newquarter = "Q4"
elif quarter == "Q4":
    newquarter = "Q1"
else:
    error(f"end_quarter.py (Q1, Q2, Q3, Q4)")

jql_request = f"project = OCC AND issuetype = Epic AND labels = {quarter} AND Status != Done"
epic_quarter_reply = jira_client.jql(jql_request)

for issue in epic_quarter_reply["issues"]:
    if "summary" not in issue["fields"]:
        continue
    print("")
    print("Processing " + str(issue["key"]) + " : "+ str(issue["fields"]["summary"]))

    source_epic_key = str(issue["key"])

    # if "KR" in issue["fields"]["labels"]:
    #     print("  KR ignoring")
    #     continue



    jql_request = f'"Epic Link" = {source_epic_key}'
    issues_in_epic_reply = jira_client.jql(jql_request)
    issues_in_epic = issues_in_epic_reply["issues"]

    while issues_in_epic_reply["total"] == issues_in_epic_reply["maxResults"]:
        issues_in_epic_reply = jira_client.jql(jql_request, start=len(issues_in_epic))
        issues_in_epic += issues_in_epic_reply["issues"]

    count_Done = 0
    count_INPROGRESS = 0
    for issue_in_epic in issues_in_epic:
        print(f"  EPIC : {source_epic_key}, US : " + str(issue_in_epic["key"]) + " : "+ str(issue_in_epic["fields"]["summary"]) + ", Status : " + str(issue_in_epic["fields"]["status"]["name"]))
        if issue_in_epic["fields"]["status"]["name"] == "Done":
            count_Done += 1
        else:
            count_INPROGRESS += 1
    print(f"  EPIC : {source_epic_key} : {count_Done} Done, {count_INPROGRESS} In progress")

    if count_INPROGRESS == 0 and count_Done == 0:
        print("ignored no US")
        continue

    if count_INPROGRESS == 0:
        res = input("   All US done : Close Epic ? (y/n) : ")
        if res == "y":
            print(issue["fields"]["status"]["name"])
            if issue["fields"]["status"]["name"] == "To Do":
                if issue["fields"]["assignee"] is None:
                    fields = { "assignee" : { "name": "matthieu_tudury" } }
                    jira_client.update_issue_field(source_epic_key, fields)
                jira_client.issue_transition(source_epic_key, "In progress")
            jira_client.issue_transition(source_epic_key, "Done")
            jira_client.issue_update(source_epic_key, fields={"customfield_10006": "DONE - " + issue["fields"]["customfield_10006"]})
        continue


    if count_Done == 0:
        res = input("   All US in progress : Migrate Epic to current quarter ? (y/n) : ")
        if res == "y":
            labels = issue["fields"]["labels"]
            labels.remove(quarter)
            labels.append(newquarter)
            jira_client.update_issue_field(source_epic_key, { "labels": labels })
        continue

    res = input("   Some US in progress : Create new Epic close Previous ? (y/n) : ")
    if res == "y":
        labels = issue["fields"]["labels"]
        labels.remove(quarter)
        labels.append(newquarter)

        fields={
            'project': {'key': 'OCC'},
            'summary': issue["fields"]["summary"].replace(quarter, newquarter),
            'description': issue["fields"]["description"],
            'issuetype': {'name': 'Epic'},
            'customfield_10006': issue["fields"]["customfield_10006"].replace(quarter, newquarter),
            'labels': labels,
        }
        if fields["description"] is None:
            fields["description"] = ""

        new_epic = jira_client.create_issue(fields=fields)
        print("   New Epic created : " + new_epic["key"])
        new_epic_key = new_epic["key"]

        fields = { "customfield_10005": new_epic["key"] }
        for issue_in_epic in issues_in_epic:
            if issue_in_epic["fields"]["status"]["name"] != "Done":
                curtickey = issue_in_epic["key"]
                try:
                    jira_client.update_issue_field(curtickey, fields)
                except Exception as e:
                    print(f"Probleme {e} sur {curtickey} vers {new_epic_key}")

        if issue["fields"]["status"]["name"] == "To Do":
            if issue["fields"]["assignee"] is None:
                fields = { "assignee" : { "name": "matthieu_tudury" } }
                jira_client.update_issue_field(source_epic_key, fields)
            jira_client.issue_transition(source_epic_key, "In progress")
        jira_client.issue_transition(source_epic_key, "Done")
        jira_client.issue_update(source_epic_key, fields={"customfield_10006": "DONE - " + issue["fields"]["customfield_10006"]})
        continue

    res = input("   Some US in progress : Migrate Current epic to new Quarter ? (y/n) : ")
    if res == "y":
        labels = issue["fields"]["labels"]
        labels.remove(quarter)
        labels.append(newquarter)
        jira_client.update_issue_field(source_epic_key, { "labels": labels })
        continue

