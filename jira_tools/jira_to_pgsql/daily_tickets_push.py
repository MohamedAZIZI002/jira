# /bin/env python3

import json
import os
import sys
from time import sleep
import psycopg2
import lib


# Paramètres de connexion à la base de données PostgreSQL
parametres_connexion = {
    'dbname': 'occ_tickets',
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'host': os.getenv('DB_HOST'),
    'port': '5432'
}
project = os.getenv('JIRA_PROJECT', 'OCC')
table = os.getenv('TABLE_NAME', project)

# Connexion à la base de données PostgreSQL
try:
    #connexion à la base de données
    connexion_bd = psycopg2.connect(**parametres_connexion)
    print("Connexion à la base de données réussie !")

except psycopg2.OperationalError as erreur_connexion:
    #si echec
    print("Erreur lors de la connexion à la base de données:", erreur_connexion)
    sys.exit(1)

jira_client = lib.JiraClient().getClient()


jql = f'project = {project}'
fields = lib.commonfields
issues_reply = jira_client.jql(jql, fields=fields, limit=500)
issues = issues_reply["issues"]

while len(issues_reply["issues"]) > 0:
    start = len(issues)
    print(str(issues_reply["maxResults"])+ " start=" + str(start))

    # give some air to jira
    sleep(1)

    issues_reply = jira_client.jql(jql, fields=fields, start=start, limit=500)
    issues += issues_reply["issues"]

print(str(issues_reply["total"]) + " vs " + str(len(issues)))

curseur = connexion_bd.cursor()

#Création de la table si elle n'existe pas
if os.getenv("DROP_TABLE", "false") == "true":
    curseur.execute(f"""
        DROP TABLE {table}
    """)

curseur.execute(f"""
    CREATE TABLE IF NOT EXISTS {table} (
        KEY VARCHAR(20),
        created timestamp,
        updated timestamp,
        resolutiondate timestamp,
        issuetype VARCHAR(50),
        status VARCHAR(50),
        ttr VARCHAR(50),
        tto VARCHAR(50),
        cycle_time VARCHAR(50),
        lead_time VARCHAR(50),
        data JSONB
    )
""")

# On vide la table
curseur.execute(f"TRUNCATE TABLE {table}")

for ticket in issues:
    key = ticket['key']
    created = ticket["fields"]["created"]
    updated = ticket["fields"]["updated"]
    status = ticket["fields"]["status"]["name"]
    resolutiondate = ticket["fields"]["resolutiondate"]
    issuetype = ticket["fields"]["issuetype"]["name"]
    tto = ticket["fields"].get("customfield_28701", None)
    lead_time = ticket["fields"].get("customfield_28702", None)
    cycle_time = ticket["fields"].get("customfield_28703", None)
    ttr = ticket["fields"].get("customfield_28700", None)

    #ajout du ticket a la base
    curseur.execute(f"""
        INSERT INTO {table} (key, created, updated, resolutiondate, issuetype, status, ttr, tto, cycle_time, lead_time, data)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        key,
        created,
        updated,
        resolutiondate,
        issuetype,
        status,
        ttr,
        tto,
        cycle_time,
        lead_time,
        json.dumps(ticket),
    ))


#on ferme la connexion
connexion_bd.commit()
connexion_bd.close()
