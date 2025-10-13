# exemple creation tickets onboarding


```bash
cd jira_tools
poetry shell
python3 gen_issues.py jean_armel_ngantchoue_chonga onboarding.yml
```

si ça echoue, ce que les droits n'ont pas été donné sur le JIRA (dev tool access et Issue Management)

Penser à créer un fichier jira_credentials.env (exemple dans jira_credentials.env.sample) avec le compte à utiliser pour se connecter à JIRA
Les credentials se trouvent ici : https://vault.gcp.ocboot.carrefour.com/ui/vault/secrets/secret/show/ldap/fr_hy_vpoda_srv_02


# migration d'issues lors d'un nouveau quarter

Ce script va prendre toutes les issues d'une EPIC, si elles sont dans un état différent de DONE, les migre sur la nouvelle EPIC

```bash
cd jira_tools
poetry shell
python3 migrate_issues_quarter.py OCC-860 OCC-1558
```
