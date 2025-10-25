
import os
from atlassian import Jira

DEFAULT_JIRA_CREDS_FILE = "jira_credentials.env"

class JiraClient:
    JIRA_USERNAME = os.getenv("JIRA_USERNAME")
    JIRA_PASSWORD = os.getenv("JIRA_PASSWORD")

    JIRA_URL = "https://jira.agilefabric.fr.carrefour.com"

    def __init__(self) -> None:
        if os.path.exists(DEFAULT_JIRA_CREDS_FILE) and not (self.JIRA_USERNAME and self.JIRA_PASSWORD):
            with open(DEFAULT_JIRA_CREDS_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("JIRA_USERNAME"):
                        self.JIRA_USERNAME = line.split("=", 1)[1]
                    elif line.startswith("JIRA_PASSWORD"):
                        self.JIRA_PASSWORD = line.split("=", 1)[1]
        pass



    def getClient(self):
        return Jira(url=self.JIRA_URL, username=self.JIRA_USERNAME, password=self.JIRA_PASSWORD)




commonfields = {
    "creator",
    "labels",
    "created",
    "updated",
    "assignee",
    "customfield_10225",
    "customfield_10005",
    "customfield_22516",
    "customfield_28700",
    "customfield_28701",
    "customfield_28702",
    "customfield_28703",
    "issuetype",
    "priority",
    "reporter",
    "resolution",
    "resolutiondate",
    "status",
    "summary",
    "key",
}
