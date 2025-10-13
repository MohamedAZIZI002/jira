# ce fichier va contenir les queries utilisées dans looker

```sql

SELECT
  KEY,
  label,
  json_extract_path_text(DATA::json, 'fields', 'created') AS created,
  json_extract_path_text(DATA::json, 'fields', 'updated') AS updated,
  json_extract_path_text(DATA::json, 'fields', 'status', 'name') AS status,
  json_extract_path_text(DATA::json, 'fields', 'assignee', 'name') AS assignee
FROM
  tickets,
  JSON_ARRAY_elements_text(tickets.data::json -> 'fields' -> 'labels') AS label



SELECT
  KEY,
  label,
  created,
  updated,
  resolutiondate,
  issuetype,
  status,
  json_extract_path_text(DATA::json, 'fields', 'assignee', 'name') AS assignee
FROM
  occ,
  JSON_ARRAY_elements_text(occ.data::json -> 'fields' -> 'labels') AS label



SELECT
  KEY,
  label,
  created,
  updated,
  resolutiondate,
  issuetype,
  status,
  json_extract_path_text(DATA::json, 'fields', 'assignee', 'name') AS assignee
FROM
  vpod,
  JSON_ARRAY_elements_text(vpod.data::json -> 'fields' -> 'labels') AS label


SELECT
  KEY,
  created,
  updated,
  resolutiondate,
  issuetype,
  status,
  json_extract_path_text(DATA::json, 'fields', 'assignee', 'name') AS assignee
FROM
  vpod





























```