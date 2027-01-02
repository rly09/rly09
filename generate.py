"""Draws the terminal on my GitHub profile. Needs only Python, no packages.

    GITHUB_TOKEN=... python generate.py

The terminal is a stack of small SVGs, so each project and contact line can be
its own link. Every piece comes in dark and light, for desktop and for phones.
README.md is written here too, so the links and the pictures always match.
"""
import json
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

USERNAME = "rly09"

# ---- What the terminal says -------------------------------------------------

NAME = "Roshan Lal Yogi"
ROLE = "Research intern at Samsung R&D Institute India"
TAGLINE = "I build everything."

SKILLS = [
    ("mobile", "Flutter, Kotlin, Jetpack Compose"),
    ("web", "React, Next.js, TypeScript, Three.js"),
    ("ai", "LLMs, MCP, vector search, OpenCV"),
    ("backend", "Python, FastAPI, Supabase, Firebase"),
    ("data", "PostgreSQL, SQLite, MySQL, MongoDB"),
    ("plugins", "VS Code and Chrome extensions"),
]

# file name, what it is (keep under 46 characters), made with, link
PROJECTS = [
    ("pannier", "Carries your context between AI tools", "Python", "https://github.com/rly09/TokenLess"),
    ("srm-campus-walk", "My campus as a 3D world in the browser", "Three.js", "https://srm-campus-walk.vercel.app"),
    ("farmaish", "Voice assistant in English and Hindi", "Flutter", "https://github.com/rly09/farmaish"),
    ("codeloom", "Your codebase as a graph you can explore", "VS Code", "https://github.com/rly09/codeloom"),
    ("syncmind", "Moves a chat from one AI to another", "Chrome", "https://github.com/rly09/syncmind"),
    ("ledger-lens", "Explains every payment that doesn't add up", "FastAPI", "https://github.com/rly09/ledger-lens"),
]

CONTACT = [
    ("website", "roshanlalyogi.dev", "https://roshanlalyogi.dev"),
    ("linkedin", "roshanlalyogi", "https://www.linkedin.com/in/roshanlalyogi"),
    ("email", "yogiroshan2005@gmail.com", "mailto:yogiroshan2005@gmail.com"),
]

# ---- How it looks -----------------------------------------------------------

THEMES = {
    "dark": dict(bg="#0f141c", dots="#1d2433", text="#e6edf3", dim="#8b949e", accent="#62ef8a"),
    "light": dict(bg="#ffffff", dots="#e1e4e8", text="#24292f", dim="#57606a", accent="#008033"),
}
WIDTHS = {"desktop": 846, "phone": 400}
RAMP = ".:-=+*#%@"  # light to heavy; draws both the portrait and the contributions
DAY_MARKS = ".:+#@"
FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace"
PAD = 20


def text(x, y, content, fill, size=13, extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" {extra}>{escape(content)}</text>'


def prompt(y, command, t, x=PAD):
    return (
        f'<text x="{x}" y="{y}" font-size="13.5" font-weight="700" fill="{t["accent"]}">'
        f'roshan@roshan_os ~ % <tspan fill="{t["text"]}">{escape(command)}</tspan></text>'
    )


def piece(width, height, body, t, corners=""):
    """One slice of the terminal. Heights are multiples of 15 so the dots line up."""
    assert height % 15 == 0
    r = 8
    top, bottom = (r if "top" in corners else 0), (r if "bottom" in corners else 0)
    shape = (
        f"M0 {top}Q0 0 {top} 0H{width - top}Q{width} 0 {width} {top}V{height - bottom}"
        f"Q{width} {height} {width - bottom} {height}H{bottom}Q0 {height} 0 {height - bottom}Z"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="{FONT}">
<style>
.cursor {{ animation: blink 1s step-end infinite }}
@keyframes blink {{ 50% {{ opacity: 0 }} }}
@media (prefers-reduced-motion: reduce) {{ .cursor {{ animation: none }} }}
</style>
<pattern id="dots" width="15" height="15" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r=".8" fill="{t['dots']}" opacity=".4"/></pattern>
<path d="{shape}" fill="{t['bg']}"/>
<path d="{shape}" fill="url(#dots)"/>
{body}
</svg>
"""


def portrait(x, y, width, theme):
    t = THEMES[theme]
    rows = Path("assets/portrait.txt").read_text().rstrip("\n").split("\n")
    columns = max(map(len, rows))
    step = width / columns
    line_height = step / 0.522
    out = []
    for i, row in enumerate(rows):
        marks = ""
        for c in row:
            if c == " ":
                marks += " "
                continue
            # Dark theme prints bright areas heavily, light theme prints dark ones.
            level = int(c) if theme == "dark" else 9 - int(c)
            marks += RAMP[min(level, len(RAMP) - 1)]
        start = len(marks) - len(marks.lstrip())
        marks = marks.strip()
        out.append(
            f'<text x="{x + start * step:.1f}" y="{y + i * line_height:.1f}" '
            f'font-size="{step / 0.6:.2f}" fill="{t["text"]}" textLength="{len(marks) * step:.1f}">{escape(marks)}</text>'
        )
    return "\n".join(out), len(rows) * line_height


def intro(layout, theme):
    t, width = THEMES[theme], WIDTHS[layout]
    if layout == "desktop":
        art, _ = portrait(PAD, 32, 365, theme)
        x, y, height = 412, 62, 420
    else:
        art, tall = portrait(PAD, 28, 360, theme)
        x, y = PAD, round(tall) + 62
        height = (y + 320) // 15 * 15
    body = [art, prompt(y, "whoami", t, x)]
    body.append(text(x, y + 36, NAME, t["text"], 23, 'font-weight="700"'))
    body.append(text(x, y + 62, ROLE, t["text"], 12.5))
    body.append(text(x, y + 84, TAGLINE, t["dim"], 12.5))
    body.append(prompt(y + 142, "cat skills.yaml", t, x))
    for i, (key, value) in enumerate(SKILLS):
        line = y + 172 + i * 25
        body.append(text(x, line, key + ":", t["dim"], 12.5))
        body.append(text(x + 76, line, value, t["text"], 12.5))
    return piece(width, height, "\n".join(body), t, "top")


def heading(layout, theme, command):
    return piece(WIDTHS[layout], 60, prompt(40, command, THEMES[theme]), THEMES[theme])


def project(layout, theme, name, about, made_with):
    t, width = THEMES[theme], WIDTHS[layout]
    if layout == "desktop":
        body = text(PAD, 20, name, t["accent"], 13.5, 'text-decoration="underline"')
        body += text(190, 20, about, t["text"])
        body += text(width - PAD, 20, made_with, t["dim"], 13, 'text-anchor="end"')
        return piece(width, 30, body, t)
    body = text(PAD, 20, name, t["accent"], 14, 'text-decoration="underline"')
    body += text(width - PAD, 20, made_with, t["dim"], 12.5, 'text-anchor="end"')
    body += text(PAD, 41, about, t["text"], 12.5)
    return piece(width, 60, body, t)


def year(layout, theme, stats):
    t, width = THEMES[theme], WIDTHS[layout]
    weeks = stats["weeks"] if layout == "desktop" else stats["weeks"][-27:]
    step = (width - 2 * PAD) / len(weeks)
    since = "1.year" if layout == "desktop" else "6.months"
    body = [prompt(40, f"git log --since={since}", t)]
    fade = [(t["dim"], 0.45), (t["accent"], 0.55), (t["accent"], 0.75), (t["accent"], 0.9), (t["accent"], 1)]
    for column, week in enumerate(weeks):
        for weekday, level in week:
            colour, opacity = fade[level]
            weight = 'font-weight="700" ' if level else ""
            body.append(text(
                PAD + (column + 0.5) * step, 68 + weekday * 15, DAY_MARKS[level], colour, 13,
                f'{weight}text-anchor="middle" opacity="{opacity}"',
            ))
    facts = f"{stats['contributions']:,} contributions in the last year"
    more = f"{stats['repos']} public repos, {stats['followers']} followers"
    if layout == "desktop":
        body.append(text(PAD, 191, facts, t["text"]))
        body.append(text(width - PAD, 191, more, t["dim"], 13, 'text-anchor="end"'))
        return piece(width, 210, "\n".join(body), t)
    body += [text(PAD, 191, facts, t["text"]), text(PAD, 212, more, t["dim"])]
    return piece(width, 225, "\n".join(body), t)


def contact(layout, theme, label, value):
    t = THEMES[theme]
    body = text(PAD, 20, label, t["dim"]) + text(104, 20, "->", t["accent"])
    body += text(132, 20, value, t["text"], 13, 'text-decoration="underline"')
    return piece(WIDTHS[layout], 30, body, t)


def ending(layout, theme):
    t = THEMES[theme]
    # The cursor sits where the next command would go.
    body = prompt(40, "", t) + f'<rect class="cursor" x="194" y="28" width="8" height="15" fill="{t["accent"]}"/>'
    return piece(WIDTHS[layout], 60, body, t, "bottom")


# ---- Live numbers -----------------------------------------------------------

QUERY = """query($login: String!) { user(login: $login) {
  followers { totalCount }
  repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) { totalCount }
  contributionsCollection { contributionCalendar {
    totalContributions weeks { contributionDays { weekday contributionLevel } } } }
} }"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def fetch_stats():
    """Any failure stops the script, so the last good pictures stay up. Never guess numbers."""
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN to load the live numbers.")
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        sys.exit(f"GitHub returned an error: {result['errors']}")
    user = result["data"]["user"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    return {
        "followers": user["followers"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "contributions": calendar["totalContributions"],
        "weeks": [
            [(d["weekday"], LEVELS.index(d["contributionLevel"])) for d in w["contributionDays"]]
            for w in calendar["weeks"]
        ],
    }


# ---- Put it together --------------------------------------------------------

def picture(name, alt, link=None):
    html = (
        "<picture>"
        f'<source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./terminal/phone-dark/{name}.svg">'
        f'<source media="(max-width: 600px)" srcset="./terminal/phone-light/{name}.svg">'
        f'<source media="(prefers-color-scheme: dark)" srcset="./terminal/desktop-dark/{name}.svg">'
        f'<img align="top" src="./terminal/desktop-light/{name}.svg" alt="{escape(alt)}">'
        "</picture>"
    )
    return f'<a href="{link}">{html}</a>' if link else html


def main():
    stats = fetch_stats()
    for layout in WIDTHS:
        for theme in THEMES:
            folder = Path("terminal") / f"{layout}-{theme}"
            folder.mkdir(parents=True, exist_ok=True)
            pieces = {
                "intro": intro(layout, theme),
                "projects": heading(layout, theme, "ls ~/projects"),
                "year": year(layout, theme, stats),
                "contact": heading(layout, theme, "cat contact.txt"),
                "end": ending(layout, theme),
            }
            for name, about, made_with, _ in PROJECTS:
                pieces[f"project-{name}"] = project(layout, theme, name, about, made_with)
            for label, value, _ in CONTACT:
                pieces[f"contact-{label}"] = contact(layout, theme, label, value)
            for name, svg in pieces.items():
                (folder / f"{name}.svg").write_text(svg, encoding="utf-8")

    skills = "; ".join(f"{k}: {v}" for k, v in SKILLS)
    parts = [picture("intro", f"{NAME}. {ROLE}. {TAGLINE} Skills: {skills}.", CONTACT[0][2])]
    parts.append(picture("projects", "Projects", "https://github.com/rly09?tab=repositories"))
    parts += [picture(f"project-{n}", f"{n}: {about} ({w})", link) for n, about, w, link in PROJECTS]
    parts.append(picture("year", "My GitHub contributions over the last year", "https://github.com/rly09"))
    parts.append(picture("contact", "Contact", CONTACT[0][2]))
    parts += [picture(f"contact-{label}", f"{label}: {value}", link) for label, value, link in CONTACT]
    parts.append(picture("end", "", CONTACT[0][2]))
    # No spaces between the pictures, or gaps would show up in the terminal.
    Path("README.md").write_text("<p>" + "".join(parts) + "</p>\n", encoding="utf-8")


if __name__ == "__main__":
    main()
