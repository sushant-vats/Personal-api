from datetime import datetime, timedelta, timezone

from app import config
from app.database import init_db
from app.repository import list_items
from app.sync import run_sync
from collectors.github import GitHubCollector


def iso(days_ago):
    moment = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


class FakeGitHub(GitHubCollector):
    def _get(self, path, params=None):
        if path == "/users/tester/repos":
            return [
                {
                    "full_name": "tester/demo",
                    "description": "A demo repo",
                    "html_url": "https://github.com/tester/demo",
                    "pushed_at": iso(1),
                    "language": "Python",
                    "stargazers_count": 3,
                }
            ]
        if path == "/repos/tester/demo/commits":
            return [
                {
                    "sha": "abc123",
                    "html_url": "https://github.com/tester/demo/commit/abc123",
                    "commit": {
                        "message": "Fix bug\n\nMore details here",
                        "author": {"date": iso(2)},
                    },
                }
            ]
        if path == "/search/issues":
            base = {
                "body": "text",
                "updated_at": iso(3),
                "user": {"login": "tester"},
                "html_url": "https://github.com/tester/demo/issues/1",
                "state": "open",
                "repository_url": "https://api.github.com/repos/tester/demo",
            }
            return {
                "items": [
                    {**base, "id": 1, "title": "Add search"},
                    {**base, "id": 2, "title": "Fix login", "pull_request": {}},
                ]
            }
        return []


def test_github_collector(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", tmp_path / "test.db")
    init_db()

    collector = FakeGitHub("tester")
    assert run_sync(collector) == 4
    run_sync(collector)

    items = list_items(source="github")
    assert len(items) == 4
    assert {i.type for i in items} == {"repo", "commit", "issue", "pull_request"}