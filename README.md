# caia-jira-client

[![CI](https://github.com/prakashgbid/caia-jira-client/actions/workflows/ci.yml/badge.svg)](https://github.com/prakashgbid/caia-jira-client/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)

> **Alpha** — API stability not yet guaranteed. External contributions
> welcome after the "Stable v1.0.0" milestone (see [CONTRIBUTING.md](CONTRIBUTING.md)).

Shared Jira Cloud REST v3 helper for CAIA services. Basic-auth (email + PAT)
client with JQL count (approximate-count with a `/search` fallback), issue
fetch, transitions, and automatic 429/5xx retry with exponential backoff.
Extracted from `caia-hourly-reporter`, `caia-dod-gate`,
`caia-matrix-jira-syncer`, `caia-jira-bridge`, and `caia-scheduler`.

The API token (PAT) itself is **not** fetched by this library — pass it in
from wherever your service sources secrets (e.g. HashiCorp Vault via
[`caia-vault-client`](https://github.com/prakashgbid/caia-vault-client)) or
via the `ATLASSIAN_API_TOKEN` / `ATLASSIAN_EMAIL` / `JIRA_BASE_URL`
environment variables.

## Install

```bash
pip install "caia-jira-client @ git+https://github.com/prakashgbid/caia-jira-client@v0.1.0"
```

(PyPI trusted publishing is wired in `.github/workflows/release.yml` but not
yet enabled — see [SECURITY.md](SECURITY.md) / repo variables.)

## Quickstart

```python
from caia_jira_client import JiraClient, JiraError

client = JiraClient(
    base_url="https://your-org.atlassian.net",
    email="bot@your-org.com",
    api_token="...",  # sourced from Vault/secrets manager, not hardcoded
)

count = client.jql_count("project = ABC AND status = Open")
issue = client.get_issue("ABC-123")
client.transition("ABC-123", transition_id="31")
```

## Development

```bash
pip install -e ".[dev]"
pytest --cov=caia_jira_client
```

## License

Apache-2.0 — see [LICENSE](LICENSE).
