# Context
These scripts are use to push jira OCC tickets into a GCP database (postgre)

In order to do that, we use an image with build here https://gitlab.com/agilefabric/france/vpod/tools/deployment_dockers/-/tree/master/pmo-tools?ref_type=heads that contains libraries and packages for this project

# Deploy

There is a pipeline with a cron that deploy  the project every day
https://jenkins.ocboot.carrefour.com/job/tools/job/jira/job/daily_tickets_push/

Basically, it uses pg users to recreate the database and push tickets every day

to test localy, you first have to have access to the vault (ask Vpod team if it is not the case)

```bash
export DB_HOST=${Host_IP} #replace the Host ip
export VAULT_ADDR=https://vault.gcp.ocboot.carrefour.com/
export VAULT_TOKEN=$vaultkey #replace $vaultkey  with your token

source get_db_password.sh ${env} # replace this with the env you want to fetch var

python3 daily_tickets_push.py
```
