"""Refresh public GitHub contribution calendar. No fabricated data or private tokens."""
import json
import os
import urllib.request
from pathlib import Path
from html import escape
from datetime import datetime, timezone

OUT = Path(__file__).resolve().parent / "activity.svg"
LOGIN = "Mayur156492"
def render(calendar=None, repo_count=None, date=None):
    body = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="192" viewBox="0 0 960 192" role="img"><title>Public GitHub activity</title><rect width="960" height="192" fill="#0A0B10"/>',
            '<style>text{font-family:ui-monospace,Consolas,monospace}@media(prefers-reduced-motion:reduce){.pulse{display:none}}</style>']
    def t(x,y,v,size=12,color="#9BC5DA",anchor="start"):
        body.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{escape(str(v))}</text>')
    t(24,25,"PUBLIC CONTRIBUTION HISTORY",13,"#E1E9EF")
    if calendar is None:
        t(24,75,"Awaiting first activity refresh.",16,"#E1E9EF")
        t(24,100,"Open the live GitHub calendar for current data.")
    else:
        t(936,25,f"UPDATED {date}",11,anchor="end")
        weeks=calendar["weeks"]
        count=len(weeks)
        step=min(16,880/max(count,1))
        size=min(12,step-3)
        colors=["#19212D","#273A52","#3D5976","#5B80A4","#94B7D1"]
        levels={"NONE":0,"FIRST_QUARTILE":1,"SECOND_QUARTILE":2,"THIRD_QUARTILE":3,"FOURTH_QUARTILE":4}
        for i,week in enumerate(weeks):
            for day in week["contributionDays"]:
                x=36+i*step;y=45+day["weekday"]*14
                level=levels[day["contributionLevel"]]
                body.append(f'<rect x="{x:.2f}" y="{y}" width="{size:.2f}" height="11" rx="1" fill="{colors[level]}"><title>{escape(day["date"])}: {int(day["contributionCount"])} contributions</title></rect>')
        body.append('<rect class="pulse" x="34" y="43" width="2" height="98" fill="#9BC5DA" opacity=".35"><animate attributeName="x" values="34;920;34" dur="16s" repeatCount="indefinite"/></rect>')
        t(24,170,f'{calendar["totalContributions"]} contributions in the last year',13,"#E1E9EF")
        t(936,170,f"{repo_count} public owned repositories",13,anchor="end")
    body.append('</svg>')
    return ''.join(body)
def render_stats(stars, commits, prs, issues, repos, updated):
    """Render public counts only, with explicit time scopes."""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="520" height="252" viewBox="0 0 520 252" role="img"><title>GitHub statistics</title><rect width="520" height="252" rx="8" fill="#0A0B10"/><style>text{font-family:ui-monospace,Consolas,monospace}</style>']
    def text(x, y, value, size=13, color="#E1E9EF", anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>')
    text(24, 30, "GITHUB STATISTICS", 16, "#9BC5DA")
    text(496, 30, "PUBLIC DATA", 10, "#819CF5", "end")
    parts.append('<path d="M24 45H496 M24 211H496" stroke="#273A52"/>')
    rows = [
        ("Stars earned", stars),
        ("Commits · last 12 months", commits),
        ("Pull requests", prs),
        ("Issues", issues),
        ("Repos contributed to · last 12 months", repos),
    ]
    for i, (label, value) in enumerate(rows):
        y = 68 + i * 32
        parts.append(f'<rect x="24" y="{y-10}" width="5" height="5" rx="1" fill="#819CF5"/>')
        text(40, y, label)
        text(496, y, f"{value:,}", 15, "#9BC5DA", "end")
    text(24, 233, f"UPDATED {updated} UTC", 10, "#819CF5")
    parts.append('</svg>')
    return ''.join(parts)

def graphql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "nightfall-profile"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as res:
        response = json.load(res)
    if response.get("errors") or not response.get("data", {}).get("user"):
        raise RuntimeError("GitHub query failed; previous snapshots retained.")
    return response["data"]["user"]

def main():
    token = os.environ["GITHUB_TOKEN"]
    query = """query($login:String!, $after:String){
      user(login:$login){
        repositories(privacy:PUBLIC,ownerAffiliations:[OWNER],first:100,after:$after){
          totalCount nodes{stargazerCount} pageInfo{hasNextPage endCursor}
        }
        pullRequests(first:1){totalCount}
        issues(first:1){totalCount}
        contributionsCollection{
          totalCommitContributions totalRepositoriesWithContributedCommits
          contributionCalendar{totalContributions weeks{contributionDays{
            date weekday contributionCount contributionLevel
          }}}
        }
      }
    }"""
    user = graphql(query, {"login": LOGIN, "after": None}, token)
    page = user["repositories"]
    repo_count = page["totalCount"]
    stars = sum(r["stargazerCount"] for r in page["nodes"])
    while page["pageInfo"]["hasNextPage"]:
        page = graphql("""query($login:String!, $after:String){
          user(login:$login){repositories(privacy:PUBLIC,ownerAffiliations:[OWNER],first:100,after:$after){
            nodes{stargazerCount} pageInfo{hasNextPage endCursor}
          }}
        }""", {"login": LOGIN, "after": page["pageInfo"]["endCursor"]}, token)["repositories"]
        stars += sum(r["stargazerCount"] for r in page["nodes"])
    c = user["contributionsCollection"]
    now = datetime.now(timezone.utc)
    activity = render(c["contributionCalendar"], repo_count, now.date())
    stats = render_stats(stars, c["totalCommitContributions"], user["pullRequests"]["totalCount"],
                         user["issues"]["totalCount"], c["totalRepositoriesWithContributedCommits"],
                         now.strftime("%Y-%m-%d %H:%M"))
    OUT.write_text(activity, encoding="utf-8")
    OUT.with_name("stats.svg").write_text(stats, encoding="utf-8")

if __name__ == "__main__":
    main()
