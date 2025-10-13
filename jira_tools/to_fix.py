

# /bin/env python3

import helpers.jira


jira_client = helpers.jira.JiraClient().getClient()


def filter(issues, method):
    res = []
    for issue in issues:
        if method(issue):
            res.append(issue)
    return res

def need_labels(issue):
    if "build" in issue["fields"]["labels"]:
        return False
    if "overhead" in issue["fields"]["labels"]:
        return False
    if "automation" in issue["fields"]["labels"]:
        return False
    if "mco" in issue["fields"]["labels"]:
        return False
    if "toil" in issue["fields"]["labels"]:
        return False
    if "accompagnement" in issue["fields"]["labels"]:
        return False
    if "toil" in issue["fields"]["labels"]:
        return False
    if "archi" in issue["fields"]["labels"]:
        return False
    return True


jql = 'project in (OCC, VPOD) AND status in (resolved, done) AND type != epic AND resolutiondate > startOfYear() AND resolution != canceled ORDER BY key'

start = 0
issues = []
subset = []
count = 1000

while count == 1000:
    subset = jira_client.jql(jql, fields=["key","labels","issuetype","reporter"], limit=1000, start=start)["issues"]
    count = len(subset)
    start += count
    issues.extend(subset)


print(len(issues))
#print(yaml.dump(issues))


need_labels_tickets = filter(issues, need_labels)

for issue in need_labels_tickets:
    print(issue["key"])

print("- " + str(len(need_labels_tickets)) + " sont sans labels")
