# /bin/env python3

import time
import yaml
import helpers.jira


jira_client = helpers.jira.JiraClient().getClient()



start_date = '2023-01-01'
end_date = '2023-12-31'

# Récupérer tous les tickets de cette année
jql = f'project = VPOD AND created >= {start_date} AND created <= {end_date}'

# Un ensemble pour stocker tous les utilisateurs
users = set()

start_at = 0
while True:
    print(start_at)
    time.sleep(5)
    issues = jira_client.jql(jql, fields=["key","creator","comment"], limit=250, start=start_at)["issues"] #
    if len(issues) == 0:
        break
    for issue in issues:
        # Ajouter l'auteur du ticket
        users.add(issue["fields"]["creator"]["displayName"])
        # Ajouter tous les utilisateurs qui ont commenté le ticket
        for comment in issue["fields"]["comment"]["comments"]:
            users.add(comment["author"]["displayName"])
    start_at += len(issues)


print(len(users))

result = { "count": len(users), "users": list(users)}

with open("users.yaml", "w") as f:
    yaml.dump(result, f)
