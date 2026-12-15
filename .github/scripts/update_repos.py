"""Rewrites the section between <!-- REPOS:START --> and <!-- REPOS:END -->
in README.md with the owner's own (non-fork) public repositories."""
import json
import os
import re
import urllib.request

USER = os.environ["GH_USER"]
TOKEN = os.environ.get("GITHUB_TOKEN", "")

url = f"https://api.github.com/users/{USER}/repos?per_page=100&sort=updated&type=owner"
req = urllib.request.Request(url, headers={
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {TOKEN}",
})
with urllib.request.urlopen(req) as resp:
    repos = json.load(resp)

# own repos only: no forks, no archived, not the profile repo itself
repos = [
    r for r in repos
    if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()
]

if repos:
    lines = [
        "| Repository | Description | Language | Stars |",
        "| :--- | :--- | :--- | :---: |",
    ]
    for r in repos:
        desc = (r["description"] or "-").replace("|", "\\|")
        lang = r["language"] or "-"
        lines.append(
            f"| [**{r['name']}**]({r['html_url']}) | {desc} | {lang} | {r['stargazers_count']} |"
        )
    block = "\n".join(lines)
else:
    block = "_No public repositories yet._"

with open("README.md", "r", encoding="utf-8") as f:
    content = f.read()

new = re.sub(
    r"<!-- REPOS:START -->.*?<!-- REPOS:END -->",
    lambda _: f"<!-- REPOS:START -->\n{block}\n<!-- REPOS:END -->",
    content,
    flags=re.S,
)

if new != content:
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new)
    print("README updated")
else:
    print("No changes")
