"""Pull skills from skill directories (SkillsLLM, mdskills) or any public SKILL.md.

The Agent Skills format (agentskills.io) is a folder with a SKILL.md file:
metadata plus instructions. The studio keeps short rules, not whole folders:
a pull fetches the document, extracts rule-sized lines, and the user keeps the
ones they want. Only https:// is fetched, only text is read, nothing is
executed, and the document is never stored as a whole.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request

MAX_BYTES = 256 * 1024          # one SKILL.md
PAGE_BYTES = 2 * 1024 * 1024    # directory pages and repository trees
MAX_PROPOSALS = 12
MAX_RULE = 400
MAX_REPOS = 3
TIMEOUT = 20
USER_AGENT = "TanzirAIStudio/1.0 (+local desktop app)"

GITHUB_RE = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
RAW = "https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{path}"
TREE_API = "https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
SKILL_NAMES = ("SKILL.md", "skill.md", "SKILL.MD")
BRANCHES = ("main", "master")
BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*\S)\s*$")
FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.S)
HEADING_RE = re.compile(r"^\s*#{1,6}\s+(.*\S)\s*$")


class PullError(RuntimeError):
    pass


def _fetch(url: str, limit: int = MAX_BYTES) -> str:
    if not str(url).startswith("https://"):
        raise PullError("Only https:// addresses can be pulled.")
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/markdown,text/plain,text/html;q=0.9,application/json;q=0.8,*/*;q=0.5",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as res:
            data = res.read(limit + 1)
    except urllib.error.HTTPError as exc:
        raise PullError(f"The host answered HTTP {exc.code} for {url}.") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise PullError(f"Could not reach {url}: {exc}") from exc
    if len(data) > limit:
        raise PullError(f"That file is larger than {limit // 1024} KB; refusing to pull it.")
    return data.decode("utf-8", "replace")


def _repo_candidates(page: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for owner, repo in GITHUB_RE.findall(page):
        repo = repo.removesuffix(".git")
        if repo in ("", "skills", "mdskills") and owner in ("skillsllm", "mdskills"):
            continue
        pair = (owner, repo)
        if pair not in found:
            found.append(pair)
    return found[:MAX_REPOS]


def _tree_skill(owner: str, repo: str, slug: str) -> tuple[str, str]:
    """Find a SKILL.md anywhere in the repo through the GitHub tree API."""
    last = ""
    for branch in BRANCHES:
        try:
            tree = json.loads(_fetch(TREE_API.format(owner=owner, repo=repo, branch=branch), PAGE_BYTES))
        except (PullError, ValueError) as exc:
            last = str(exc)
            continue
        paths = [
            item["path"]
            for item in tree.get("tree", [])
            if item.get("type") == "blob" and item.get("path", "").lower().endswith("skill.md")
        ]
        if not paths:
            continue
        paths.sort(key=lambda p: (slug not in p.lower(), p.count("/"), len(p)))
        url = RAW.format(owner=owner, repo=repo, branch=branch, path=paths[0])
        return _fetch(url), url
    raise PullError("No SKILL.md found in that repository." + (f" ({last})" if last else ""))


def _skill_md(owner: str, repo: str, slug: str = "") -> tuple[str, str]:
    tried = []
    for branch in BRANCHES:
        for name in SKILL_NAMES:
            url = RAW.format(owner=owner, repo=repo, branch=branch, path=name)
            try:
                return _fetch(url), url
            except PullError as exc:
                tried.append(str(exc))
    try:
        return _tree_skill(owner, repo, slug)
    except PullError as exc:
        raise PullError(str(exc) + " " + (tried[-1] if tried else "")) from exc


def _repo_page_skill(page_url: str, page: str, slug: str) -> tuple[str, str, str]:
    candidates = _repo_candidates(page)
    if not candidates:
        raise PullError("No GitHub repository is linked on that page.")
    errors = []
    for owner, repo in candidates:
        try:
            text, raw_url = _skill_md(owner, repo, slug)
            return text, raw_url, f"{owner}/{repo}"
        except PullError as exc:
            errors.append(f"{owner}/{repo}: {exc}")
    raise PullError("No SKILL.md found on the linked repositories. " + errors[-1])


def resolve(url: str) -> dict:
    """Fetch a skill source and return {origin, title, repo, rules, raw_url}."""
    url = str(url or "").strip()
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise PullError("Paste an https:// link (SkillsLLM, mdskills, GitHub or a SKILL.md).")
    host = parsed.hostname.lower()
    slug = urllib.parse.unquote(parsed.path.rstrip("/").split("/")[-1]).lower()

    repo = ""
    if host in ("skillsllm.com", "mdskills.ai") or host.endswith(".skillsllm.com") or host.endswith(".mdskills.ai"):
        text, raw_url, repo = _repo_page_skill(url, _fetch(url, PAGE_BYTES), slug)
        title = repo
    elif host == "github.com":
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) < 2:
            raise PullError("A GitHub link needs at least owner/repository.")
        owner, name = parts[0], parts[1].removesuffix(".git")
        text, raw_url = _skill_md(owner, name, slug)
        repo = f"{owner}/{name}"
        title = repo
    else:
        text = _fetch(url)
        raw_url = url
        title = urllib.parse.unquote(parsed.path.rstrip("/").split("/")[-1]) or host

    rules = parse_rules(text)
    if not rules:
        raise PullError("That document has no short rules to keep (only long prose).")
    return {"origin": url, "title": title, "repo": repo, "rules": rules, "raw_url": raw_url}


def parse_rules(text: str) -> list[str]:
    """Short, durable rules out of a SKILL.md-style document.

    Bullets and numbered items first, then short imperative lines. Long
    paragraphs are skipped, never truncated.
    """
    body = FRONTMATTER_RE.sub("", text or "")
    found: list[str] = []

    def add(candidate: str) -> None:
        candidate = " ".join(candidate.split()).strip(" .;")
        if not candidate or len(candidate) > MAX_RULE or len(candidate) < 12:
            return
        low = candidate.lower()
        if low.startswith(("http://", "https://", "```", "|---")):
            return
        if candidate not in found:
            found.append(candidate)

    for line in body.splitlines():
        bullet = BULLET_RE.match(line)
        if bullet:
            add(bullet.group(1))
            continue
        if HEADING_RE.match(line):
            continue
        if len(line.strip()) <= 140 and not line.strip().endswith((".", ":", ",", ";")):
            add(line)

    return found[:MAX_PROPOSALS]
