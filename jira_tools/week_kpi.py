# /bin/env python3

import helpers.jira
import os


jira_client = helpers.jira.JiraClient().getClient()

start_date = os.getenv("START_DATE")
end_date = os.getenv("END_DATE")
if not start_date:
    start_date = "-14d"
if not end_date:
    end_date = "-7d"


def filter(issues, method):
    res = []
    for issue in issues:
        if method(issue):
            res.append(issue)
    return res

def panapi_filter(issue):
    if "fromJiraHub" in issue["fields"]["labels"]:
        return False
    if "panapi" in issue["fields"]["labels"]:
        return True
    if "firewall" in issue["fields"]["labels"]:
        return True
    return False

def accompagnements_filter(issue):
    if issue["fields"]["issuetype"]["name"] != "Demande":
        return False
    if "panapi" in issue["fields"]["labels"]:
        return False
    if "firewall" in issue["fields"]["labels"]:
        return False
    if "selfService" in issue["fields"]["labels"]:
        return False
    if "fromJiraHub" in issue["fields"]["labels"]:
        return False
    return True

def selfservice_filter(issue):
    # a review avec mohamed
    # if issue["fields"]["issuetype"]["name"] != "Demande":
    #     return False
    # if "panapi" in issue["fields"]["labels"]:
    #     return False
    # if "firewall" in issue["fields"]["labels"]:
    #     return False
    if "selfService" in issue["fields"]["labels"]:
        return True
    return False

def incident_filter(issue):
    if issue["fields"]["issuetype"]["name"] == "Demande":
        return False
    if "fr_hy_vpoda_srv_02" in issue["fields"]["reporter"]["name"]:
        return False
    if "customerIncident" in issue["fields"]["labels"]:
        return False
    if "horsScope" in issue["fields"]["labels"]:
        return False
    if "toil" in issue["fields"]["labels"]:
        return True
    return False

def customerincident_filter(issue):
    if issue["fields"]["issuetype"]["name"] == "Demande":
        return False
    if "fr_hy_vpoda_srv_02" in issue["fields"]["reporter"]["name"]:
        return False
    if "customerIncident" in issue["fields"]["labels"]:
        return True
    if "horsScope" in issue["fields"]["labels"]:
        return True
    return False


def old_incident_toil_filter(issue):
    if issue["fields"]["issuetype"]["name"] != "Demande":
        return False
    if "fr_hy_vpoda_srv_02" in issue["fields"]["reporter"]["name"]:
        return False
    if "toil" in issue["fields"]["labels"]:
        return True
    return False

fields = { "creator", "labels", "created", "updated", "assignee", "issuetype", "priority", "reporter", "resolution", "resolutiondate", "status", "key" }

jql = f'project = VPOD AND status in (resolved, done) AND resolutiondate >= "{start_date}" AND resolutiondate <= "{end_date}" ORDER BY key'
issues_reply = jira_client.jql(jql, fields=fields, limit=500)
issues = issues_reply["issues"]

while len(issues_reply["issues"]) > 0:
    start = len(issues)
    print(str(issues_reply["maxResults"])+ " start=" + str(start))
    issues_reply = jira_client.jql(jql, fields=fields, start=start, limit=500)
    issues += issues_reply["issues"]

print(len(issues))


panapis = filter(issues, panapi_filter)
accompagnements = filter(issues, accompagnements_filter)
selfservices = filter(issues, selfservice_filter)
incident = filter(issues, incident_filter)
oldincident = filter(issues, old_incident_toil_filter)
customerincident = filter(issues, customerincident_filter)

print("- " + str(len(panapis)) + " flux implementés")
msg = "- " + str(len(accompagnements)) + " demandes d'accompagnements"
if len(oldincident) > 0:
    msg += "(dont " + str(len(oldincident) + len(customerincident)) + " incident(s) transformé(s) en demande)"
print(msg)

print("- " + str(len(selfservices)) + " SelfService utilisés")
print("- " + str(len(incident)) + " incident OneCloud ("+ ",".join(map(lambda inc: inc["key"], incident)) +")")

# for issue in accompagnements:
#     print(issue["key"])

# print("et")

# for issue in incident:
#     print(issue["key"])
