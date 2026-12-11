from datetime import datetime, timedelta, timezone

import requests

from app.models import ItemIn
from collectors.base import BaseCollector

API = "https://api.github.com"


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


class GitHubCollector(BaseCollector):
    name = "github"

    def __init__(self, username, token=None):
        self.username = username
        self.token = token

    def _get(self, path, params=None):
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        response = requests.get(
            API + path, headers=headers, params=params, timeout=30
        )
        response.raise_for_status()
        return response.json()

    def _repos(self):
        if self.token:
            return self._get(
                "/user/repos",
                {"affiliation": "owner", "sort": "pushed", "per_page": 30},
            )
        return self._get(
            f"/users/{self.username}/repos",
            {"sort": "pushed", "per_page": 30},
        )

    def fetch(self, cursor):
        if cursor:
            since = parse_time(cursor)
        else:
            since = datetime.now(timezone.utc) - timedelta(days=30)
        since_str = since.strftime("%Y-%m-%dT%H:%M:%SZ")

        items = []
        for repo in self._repos():
            if not repo.get("pushed_at"):
                continue
            pushed = parse_time(repo["pushed_at"])
            if pushed <= since:
                continue
            items.append(self._repo_item(repo, pushed))
            items.extend(self._commit_items(repo, since_str))

        items.extend(self._issue_items(since))

        newest = max((item.timestamp for item in items), default=None)
        new_cursor = newest.isoformat() if newest else cursor
        return items, new_cursor

    def _repo_item(self, repo, pushed):
        return ItemIn(
            source="github",
            type="repo",
            external_id=f"repo:{repo['full_name']}",
            title=repo["full_name"],
            content=repo.get("description") or "",
            timestamp=pushed,
            url=repo["html_url"],
            raw={
                "language": repo.get("language"),
                "stars": repo.get("stargazers_count"),
            },
        )

    def _commit_items(self, repo, since_str):
        try:
            commits = self._get(
                f"/repos/{repo['full_name']}/commits",
                {"author": self.username, "since": since_str, "per_page": 50},
            )
        except requests.HTTPError:
            return []

        items = []
        for commit in commits:
            message = commit["commit"]["message"] or ""
            first_line = message.splitlines()[0] if message else "(no message)"
            items.append(
                ItemIn(
                    source="github",
                    type="commit",
                    external_id=f"{repo['full_name']}@{commit['sha']}",
                    title=first_line,
                    content=message,
                    timestamp=parse_time(commit["commit"]["author"]["date"]),
                    participants=[self.username],
                    url=commit["html_url"],
                    raw={"repo": repo["full_name"]},
                )
            )
        return items

    def _issue_items(self, since):
        data = self._get(
            "/search/issues",
            {
                "q": f"author:{self.username} updated:>={since:%Y-%m-%d}",
                "sort": "updated",
                "per_page": 50,
            },
        )
        items = []
        for issue in data["items"]:
            kind = "pull_request" if "pull_request" in issue else "issue"
            items.append(
                ItemIn(
                    source="github",
                    type=kind,
                    external_id=f"{kind}:{issue['id']}",
                    title=issue["title"],
                    content=issue.get("body") or "",
                    timestamp=parse_time(issue["updated_at"]),
                    participants=[issue["user"]["login"]],
                    url=issue["html_url"],
                    raw={
                        "state": issue["state"],
                        "repo": issue["repository_url"].split("repos/")[-1],
                    },
                )
            )
        return items