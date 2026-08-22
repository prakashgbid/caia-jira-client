"""caia-jira-client: Jira Cloud REST v3 helper (Basic auth via PAT).

Extracted from caia-hourly-reporter/app/jira_client.py plus scattered
patterns in caia-dod-gate, caia-matrix-jira-syncer, caia-jira-bridge,
caia-scheduler.

Zero LLM. Zero MCP. Direct REST. Handles:
  - Basic auth header (email + PAT)
  - JQL count (approximate-count with fallback to /search?maxResults=0)
  - Issue GET
  - Simple 429/5xx retry with exponential backoff
"""
from .client import JiraClient, JiraError

__all__ = ["JiraClient", "JiraError"]
__version__ = "0.1.0"
