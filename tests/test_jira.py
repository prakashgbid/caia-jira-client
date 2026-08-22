import httpx
import pytest
import respx

from caia_jira_client import JiraClient, JiraError


BASE = "https://ex.atlassian.net"


def _cli() -> JiraClient:
    return JiraClient(base_url=BASE, email="e@x", api_token="t", max_retries=1)


@respx.mock
def test_jql_count_uses_approximate_endpoint():
    respx.post(f"{BASE}/rest/api/3/search/approximate-count").mock(
        return_value=httpx.Response(200, json={"count": 7})
    )
    assert _cli().jql_count("project=X") == 7


@respx.mock
def test_jql_count_falls_back_to_search():
    respx.post(f"{BASE}/rest/api/3/search/approximate-count").mock(
        return_value=httpx.Response(410, text="gone")
    )
    respx.get(f"{BASE}/rest/api/3/search").mock(
        return_value=httpx.Response(200, json={"total": 3})
    )
    assert _cli().jql_count("project=X") == 3


@respx.mock
def test_jql_count_fallback_raises_on_failure():
    respx.post(f"{BASE}/rest/api/3/search/approximate-count").mock(
        return_value=httpx.Response(410, text="gone")
    )
    respx.get(f"{BASE}/rest/api/3/search").mock(
        return_value=httpx.Response(500, text="boom")
    )
    with pytest.raises(JiraError):
        _cli().jql_count("project=X")


@respx.mock
def test_get_issue_success():
    respx.get(f"{BASE}/rest/api/3/issue/ABC-1").mock(
        return_value=httpx.Response(200, json={"key": "ABC-1", "fields": {}})
    )
    issue = _cli().get_issue("ABC-1")
    assert issue["key"] == "ABC-1"


@respx.mock
def test_get_issue_raises_on_non_200():
    respx.get(f"{BASE}/rest/api/3/issue/ABC-2").mock(
        return_value=httpx.Response(404, text="not found")
    )
    with pytest.raises(JiraError):
        _cli().get_issue("ABC-2")


@respx.mock
def test_transition_success_returns_none():
    respx.post(f"{BASE}/rest/api/3/issue/ABC-3/transitions").mock(
        return_value=httpx.Response(204)
    )
    assert _cli().transition("ABC-3", "31") is None


@respx.mock
def test_transition_raises_on_failure():
    respx.post(f"{BASE}/rest/api/3/issue/ABC-4/transitions").mock(
        return_value=httpx.Response(400, text="bad transition")
    )
    with pytest.raises(JiraError):
        _cli().transition("ABC-4", "99")
