import json, os, subprocess, datetime

def gql(q):
    out = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={q}"])
    return json.loads(out)["data"]["user"]

LOGIN = "Abdullah-5603"
u = gql('{user(login:"%s"){name createdAt pullRequests{totalCount}issues{totalCount}repositoriesContributedTo(contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount}contributionsCollection{contributionYears}}}' % LOGIN)
name = u["name"] or LOGIN
repos = json.loads(subprocess.check_output(["gh", "api", "--paginate", "--slurp", "user/repos?affiliation=owner&per_page=100"]))
stars = sum(r["stargazers_count"] for page in repos for r in page if not r["fork"])
commits = 0
for y in u["contributionsCollection"]["contributionYears"]:
    c = gql('{user(login:"%s"){contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%d-12-31T23:59:59Z"){totalCommitContributions restrictedContributionsCount}}}' % (LOGIN, y, y))["contributionsCollection"]
    commits += c["totalCommitContributions"] + c["restrictedContributionsCount"]

rows = [
    ("Total Stars Earned", stars),
    ("Total Commits (all time)", commits),
    ("Total PRs", u["pullRequests"]["totalCount"]),
    ("Total Issues", u["issues"]["totalCount"]),
    ("Contributed to", u["repositoriesContributedTo"]["totalCount"]),
]
body = ""
for i, (k, v) in enumerate(rows):
    y = 80 + i * 30
    body += f'<text x="25" y="{y}" class="l">{k}:</text><text x="270" y="{y}" class="v">{v:,}</text>\n'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="210" viewBox="0 0 450 210">
<style>.t{{font:600 18px 'Segoe UI',Ubuntu,Sans-Serif;fill:#0891b2}}.l{{font:600 14px 'Segoe UI',Ubuntu,Sans-Serif;fill:#fff}}.v{{font:700 14px 'Segoe UI',Ubuntu,Sans-Serif;fill:#fff}}</style>
<rect width="450" height="210" rx="4.5" fill="#1c1917"/>
<text x="25" y="35" class="t">{name}'s GitHub Stats</text>
{body}</svg>
'''
os.makedirs("profile", exist_ok=True)
open("profile/stats.svg", "w").write(svg)
print(rows)
