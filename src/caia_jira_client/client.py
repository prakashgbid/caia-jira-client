from __future__ import annotations

import base64
import logging
import os
import time
from typing import Any

import httpx

log = logging.getLogger("caia_jira_client")


class JiraError(RuntimeError):
    pass


class JiraClient:
    def __init__(
        self,
        base_url: str | None = None,
        email: str | None = None,
        api_token: str | None = None,
        *,
        timeout: float = 15.0,
        max_retries: int = 3,
    ) -> None:
        self.base_url = (base_url or os.environ.get("JIRA_BASE_URL", "https://thivaan.atlassian.net")).rstrip("/")
        self.email = email or os.environ.get("ATLASSIAN_EMAIL", "")
        self.api_token = api_token or os.environ.get("ATLASSIAN_API_TOKEN", "")
        self.timeout = timeout
        self.max_retries = max_retries

    def _auth(self) -> dict[str, str]:
        raw = f"{self.email}:{self.api_token}".encode()
        return {
            "Authorization": f"Basic {base64.b64encode(raw).decode()}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    def _request(self, method: str, path: str, client: httpx.Client, **kw) -> httpx.Response:
        url = f"{self.base_url}{path}" if path.startswith("/") else path
        attempt = 0
        while True:
            attempt += 1
            r = client.request(method, url, headers=self._auth(), timeout=self.timeout, **kw)
            if r.status_code == 429 or (500 <= r.status_code < 600):
                if attempt <= self.max_retries:
                    sleep = min(2 ** (attempt - 1), 8)
                    log.warning("jira %s %s -> %s, retrying in %ss", method, path, r.status_code, sleep)
                    time.sleep(sleep)
                    continue
            return r

    def jql_count(self, jql: str, client: httpx.Client | None = None) -> int:
        owns = client is None
        c = client or httpx.Client(timeout=self.timeout)
        try:
            r = self._request("POST", "/rest/api/3/search/approximate-count", c, json={"jql": jql})
            if r.status_code == 200:
                return int(r.json()["count"])
            log.warning("approximate-count %s failed status=%s; falling back to /search", jql, r.status_code)
            r2 = self._request("GET", "/rest/api/3/search", c, params={"jql": jql, "maxResults": 0})
            if r2.status_code != 200:
                raise JiraError(f"jql_count fallback failed status={r2.status_code} jql={jql!r}")
            return int(r2.json()["total"])
        finally:
            if owns:
                c.close()

    def get_issue(self, key: str, client: httpx.Client | None = None) -> dict[str, Any]:
        owns = client is None
        c = client or httpx.Client(timeout=self.timeout)
        try:
            r = self._request("GET", f"/rest/api/3/issue/{key}", c)
            if r.status_code != 200:
                raise JiraError(f"get_issue {key} status={r.status_code}")
            return r.json()
        finally:
            if owns:
                c.close()

    def transition(self, key: str, transition_id: str, client: httpx.Client | None = None) -> None:
        owns = client is None
        c = client or httpx.Client(timeout=self.timeout)
        try:
            r = self._request(
                "POST", f"/rest/api/3/issue/{key}/transitions", c,
                json={"transition": {"id": transition_id}},
            )
            if r.status_code >= 300:
                raise JiraError(f"transition {key}->{transition_id} status={r.status_code}")
        finally:
            if owns:
                c.close()
