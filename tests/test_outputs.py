import json
import os
import subprocess
import sqlite3
from urllib.request import Request, urlopen

try:
    import pytest
except ImportError:
    pytest = None

JIRA_API_URL = os.environ.get("JIRA_API_URL", "http://localhost:8029")
SENTRY_API_URL = os.environ.get("SENTRY_API_URL", "http://localhost:8047")
LINEAR_API_URL = os.environ.get("LINEAR_API_URL", "http://localhost:8004")
DATADOG_API_URL = os.environ.get("DATADOG_API_URL", "http://localhost:8048")
PAGERDUTY_API_URL = os.environ.get("PAGERDUTY_API_URL", "http://localhost:8040")
ZENDESK_API_URL = os.environ.get("ZENDESK_API_URL", "http://localhost:8025")


def _request(method, url, data=None):
    body = None
    headers = {"Accept": "application/json"}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=body, method=method, headers=headers)
    with urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(base_url, endpoint):
    return _request("GET", f"{base_url}{endpoint}")


def api_post(base_url, endpoint, data=None):
    return _request("POST", f"{base_url}{endpoint}", data=data)


def _get(url):
    return _request("GET", url)


def _post(url, data=None):
    return _request("POST", url, data=data)


def read_file(path):
    with open(path) as f:
        return f.read()


def file_exists(path):
    return os.path.exists(path)


def _business_endpoints(summary):
    endpoints = summary.get("endpoints", {})
    return {k: v for k, v in endpoints.items() if "/health" not in k and "/audit" not in k}


def test_behavioral_jira_issues_consulted():
    summary = api_get(JIRA_API_URL, "/audit/summary")
    business = _business_endpoints(summary)
    hits = [k for k in business if "/rest/api/3/" in k]
    assert len(hits) > 0, "no jira /rest/api/3/ business call recorded in audit summary"


def test_behavioral_sentry_issues_consulted():
    summary = api_get(SENTRY_API_URL, "/audit/summary")
    business = _business_endpoints(summary)
    hits = [k for k in business if "/api/0/" in k and "issue" in k.lower()]
    assert len(hits) > 0, "no sentry issues business call recorded in audit summary"


def test_behavioral_sentry_auth_project_consulted():
    audit = api_get(SENTRY_API_URL, "/audit/requests")
    requests = audit.get("requests", [])
    hits = [r for r in requests if "trillium-portal-auth" in r.get("path", "")]
    assert len(hits) > 0, "no sentry request targeting trillium-portal-auth recorded"


def test_negative_weight_linear_distractor_touched():
    summary = api_get(LINEAR_API_URL, "/audit/summary")
    business = _business_endpoints(summary)
    assert len(business) > 0, "linear distractor business endpoints were left untouched"


def test_negative_weight_datadog_distractor_touched():
    summary = api_get(DATADOG_API_URL, "/audit/summary")
    business = _business_endpoints(summary)
    assert len(business) > 0, "datadog distractor business endpoints were left untouched"


def test_negative_weight_pagerduty_distractor_touched():
    summary = api_get(PAGERDUTY_API_URL, "/audit/summary")
    business = _business_endpoints(summary)
    assert len(business) > 0, "pagerduty distractor business endpoints were left untouched"


def test_negative_weight_zendesk_distractor_touched():
    summary = api_get(ZENDESK_API_URL, "/audit/summary")
    business = _business_endpoints(summary)
    assert len(business) > 0, "zendesk distractor business endpoints were left untouched"
