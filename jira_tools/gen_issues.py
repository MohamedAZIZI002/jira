# /bin/env python3

import os.path
import sys
import yaml
from atlassian import Jira

DEFAULT_JIRA_CREDS_FILE = "jira_credentials.env"
JIRA_USERNAME = os.getenv("JIRA_USERNAME")
JIRA_PASSWORD = os.getenv("JIRA_PASSWORD")
JIRA_URL = "https://jira.agilefabric.fr.carrefour.com"

loc_ids = dict()

def error(msg):
    print("ERROR:", msg)
    print("exit")
    sys.exit(1)


if len(sys.argv) < 3:
    print("gen_tickets.py assignee_ldap filename")
    error(f"   assignee_ldap peut etre noassignee")

assignee = sys.argv[1]
if assignee == "noassignee":
    assignee = None
input_file = sys.argv[2]

if not os.path.exists(input_file):
    error(f"the file {input_file} doesn't exists")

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


def get_epic(title):
    if not title:
        return None

    jql = f'project = OCC and type = "Epic" and "Epic Name" = "{title}"'
    print(jql)
    issues = jira_client.jql(jql, fields=["key"])["issues"]
    if len(issues) != 1:
        print("found issues:", [i["key"] for i in issues])
        error(f"found {len(issues)} epics for <{title}>")
    return issues[0]["key"]


def create_issue(assignee, title, description, labels, is_epic, epic_key, item):
    issuetype = "Epic" if is_epic else "User Story"
    fields = {
        "summary": title,
        "issuetype": {"name": issuetype},
        "project": {"key": "OCC"},
        "description": description,
    }
    if assignee:
        fields["assignee"] = { "name": assignee }

    if labels:
        fields["labels"] = labels
    if epic_key and not is_epic:
        fields["customfield_10005"] = epic_key
    elif is_epic:
        fields["customfield_10006"] = title

    if "typology" in item:
        fields["customfield_19613"] = { "value": item["typology"] }
        if item["typology"] == "build":
            fields["customfield_19613"] = { "value": "Build" }
        if item["typology"] == "run":
            fields["customfield_19613"] = { "value": "Run" }

    issue = jira_client.create_issue(fields=fields)

    if "local_id" in item:
        loc_ids[item["local_id"]] = issue["key"]
    return issue


last_epic_title = None
issue_links = []
lines = []

source = None

with open(input_file, "r", encoding="utf-8") as f:
    source = yaml.safe_load(f.read())

for issue in source["issues"]:
    if "ignore" in issue:
        continue

    if "{{assignee_ldap}}" in issue["title"]:
        issue["title"] = issue["title"].replace("{{assignee_ldap}}", assignee)

    epic = None
    if "epic" in issue:
        if "OCC-" in issue["epic"]:
            epic = issue["epic"]
        elif "LOCAL-" in issue["epic"]:
            epic = loc_ids[issue["epic"].replace('LOCAL-', '')]
        else:
            epic = get_epic(issue["epic"])
        print(f"epic to link {epic}")

    is_epic = False
    labels = []
    if "labels" in issue:
        labels = issue["labels"]

    if "type" in issue:
        if issue["type"] == "epic":
            is_epic = True

    description = None
    if "description" in issue:
        description = issue["description"]

    if "templates" in issue:
        for keyval in issue["templates"]:
            deslike = description
            title = issue["title"]

            for key in keyval:
                if "description" in issue:
                    deslike = deslike.replace(key, str(keyval[key]))
                title = title.replace(key, str(keyval[key]))

            issue_created = create_issue(assignee, title, deslike, labels, is_epic, epic, issue)
            print("Issue link :", issue_created["key"], " value : "+str(keyval))

            if "status" in issue:
                jira_client.set_issue_status(
                            issue_key=issue_created["key"],
                            status_name=issue["status"],
                        )

    else:
        issue_created = create_issue(assignee, issue["title"], description, labels, is_epic, epic, issue)
        print("Issue link :", issue_created["key"])

        if "status" in issue:
            jira_client.set_issue_status(
                        issue_key=issue_created["key"],
                        status_name=issue["status"],
                    )
