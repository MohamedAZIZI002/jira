#!/bin/bash

if [[ ${VAULT_TOKEN} == "" ]]
then
  echo please set VAULT variables
  echo export VAULT_ADDR=https://vault.gcp.ocboot.carrefour.com/
  echo export VAULT_TOKEN=
  exit 1
fi
env=$1

vault token renew

# recup des creds sur le vault
postgres_user=$(vault kv get -field=user secret/apps/pmo_tools/gcp/${env}/postgresql )
postgres_password=$(vault kv get -field=password secret/apps/pmo_tools/gcp/${env}/postgresql )

# On les exportes en variable d'environnment
export DB_USER=$postgres_user
export DB_PASSWORD=$postgres_password