"""Draws assets/snake.svg from the real contribution calendar. Standard library only."""
import json
import os
import sys
import urllib.request

USER = os.environ.get("GH_USER", "soumilj2004")
COLORS = ["#1D1B19", "#4A1B0C", "#993C1D", "#EF9F27", "#FAC775"]
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
SECONDS = 24


def fetch():
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      weeks{contributionDays{weekday contributionLevel}}}}}}"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]},
    )
    data = json.load(urllib.request.urlopen(request, timeout=30))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {(x, d["weekday"]): LEVELS[d["contributionLevel"]] for x, w in enumerate(weeks) for d in w["contributionDays"]}


def draw(cells):
    columns = max(x for x, _ in cells) + 1
    step, size = 18, 14
    left = (1000 - columns * step) // 2
    route = [(x, y if x % 2 == 0 else 6 - y) for x in range(columns) for y in range(7)]
    out = ['<rect width="1000" height="170" rx="14" fill="#0B0B0A"/>']
    for i, (x, y) in enumerate(route):
        if (x, y) not in cells:
            continue
        level = cells[x, y]
        box = f'<rect x="{left + x * step}" y="{22 + y * step}" width="{size}" height="{size}" rx="3" fill="{COLORS[level]}"'
        if level:
            eaten = max(0.001, i / (len(route) - 1) * 0.94)
            box += (f'><animate attributeName="fill" values="{COLORS[level]};{COLORS[0]};{COLORS[level]}" '
                    f'keyTimes="0;{eaten:.4f};.985" calcMode="discrete" dur="{SECONDS}s" repeatCount="indefinite"/></rect>')
        else:
            box += "/>"
        out.append(box)
    path = "M" + "L".join(f"{left + x * step + 7} {29 + y * step}" for x, y in route)
    out.append(f'<defs><path id="p" d="{path}"/></defs>')
    for i in range(7, -1, -1):
        s = 15 - i
        out.append(f'<rect x="{-s / 2}" y="{-s / 2}" width="{s}" height="{s}" rx="4" fill="{"#A89A8A" if i else "#F6EFE6"}">'
                   f'<animateMotion dur="{SECONDS}s" begin="{i * 0.06 - SECONDS:.2f}s" repeatCount="indefinite" calcMode="linear" '
                   f'keyPoints="0;1;1" keyTimes="0;.94;1"><mpath href="#p"/></animateMotion></rect>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 170" width="1000" height="170" role="img" '
            'aria-label="A snake eating my contribution graph">' + "".join(out) + "</svg>\n")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "assets/snake.svg"
    with open(target, "w") as handle:
        handle.write(draw(fetch()))
