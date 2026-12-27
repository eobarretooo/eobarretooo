"""Draws the header and the project cards with live GitHub numbers.

Run: python scripts/profile.py   (needs the gh CLI signed in, or GH_TOKEN)
"""
import json, subprocess
from html import escape
from pathlib import Path

USER = "eobarretooo"
OUT = Path(__file__).resolve().parent.parent / "assets"
THEMES = {
    "dark": dict(bg="#0f141b", line="#30363d", text="#f0f6fc", soft="#9198a1", key="#ff8f5a", dot="#ff8f5a"),
    "light": dict(bg="#ffffff", line="#d1d9e0", text="#1f2328", soft="#59636e", key="#b83a05", dot="#e4601f"),
}
PROJECTS = {
    "ClawLite": ("ClawLite", ["Local-first AI assistant with memory, real", "chat channels and 20+ LLM providers."], None),
    "MareDeLume": ("Maré de Lume", ["Pixel art action RPG set on a whale's back.", "Built 100% with AI in 2 days."], ("Godot", "#478cbf")),
    "twig-blade": ("Twig Blade", ["Pixel art samurai sandbox for the browser.", "Dig, mine and forge a real katana."], None),
    "termux-store": ("Termux Store", ["Native graphical app store for Termux X11", "on Android."], None),
}
QUERY = """query($login:String!){user(login:$login){createdAt
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{name stargazerCount primaryLanguage{name color}}}
 contributionsCollection{contributionCalendar{totalContributions}}}}"""
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def fetch():
    run = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-F", f"login={USER}"], capture_output=True, text=True, encoding="utf8", check=True)
    return json.loads(run.stdout)["data"]["user"]


def header(theme, user):
    c, repos = THEMES[theme], user["repositories"]
    stars = sum(r["stargazerCount"] for r in repos["nodes"])
    year = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    stats = [(f"{stars:,}", "stars"), (f"{year:,}", "contributions in the last year"), (str(repos["totalCount"]), "repositories")]
    numbers = "".join(
        f'<text x="{x}" y="186" fill="{c["text"]}" font-size="22" font-weight="600">{n}</text><text x="{x}" y="207" fill="{c["soft"]}" font-size="13">{label}</text>'
        for x, (n, label) in zip((40, 150, 380), stats))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="846" height="240" viewBox="0 0 846 240" role="img" aria-label="Renan Barreto. I direct AI agents that build games and tools. {stars} stars, {year} contributions in the last year, {repos["totalCount"]} repositories." font-family="{SANS}">
<defs>
<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r="1.5" fill="{c["dot"]}"/></pattern>
<radialGradient id="glow"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#fff" stop-opacity=".42"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="light"><ellipse class="move" cx="700" cy="110" rx="250" ry="170" fill="url(#glow)"/></mask>
<clipPath id="card"><rect x="1" y="1" width="844" height="238" rx="12"/></clipPath>
</defs>
<style>.move{{animation:move 14s ease-in-out infinite alternate}}@keyframes move{{from{{transform:translate(-90px,40px)}}to{{transform:translate(70px,-50px)}}}}@media (prefers-reduced-motion:reduce){{.move{{animation:none}}}}</style>
<rect x=".5" y=".5" width="845" height="239" rx="12" fill="{c["bg"]}" stroke="{c["line"]}"/>
<g clip-path="url(#card)"><rect width="846" height="240" fill="url(#dots)" mask="url(#light)"/></g>
<text x="38" y="78" fill="{c["text"]}" font-size="42" font-weight="700" letter-spacing="-1">Renan Barreto</text>
<text x="40" y="112" fill="{c["soft"]}" font-size="18">I direct AI agents that build games and tools.</text>
{numbers}
</svg>
'''


def project(theme, repo, user):
    c = THEMES[theme]
    name, lines, language = PROJECTS[repo]
    data = next(r for r in user["repositories"]["nodes"] if r["name"] == repo)
    lang, color = language or (data["primaryLanguage"]["name"], data["primaryLanguage"]["color"])
    stars = data["stargazerCount"]
    text = "".join(f'<text x="20" y="{62 + i * 21}" fill="{c["soft"]}" font-size="14">{escape(l)}</text>' for i, l in enumerate(lines))
    star = f'<text x="398" y="36" text-anchor="end" fill="{c["key"]}" font-size="14" font-weight="600">★ {stars:,}</text>' if stars else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="418" height="126" viewBox="0 0 418 126" role="img" aria-label="{escape(name)}: {escape(" ".join(lines))}" font-family="{SANS}">
<rect x=".5" y=".5" width="417" height="125" rx="12" fill="{c["bg"]}" stroke="{c["line"]}"/>
<text x="20" y="36" fill="{c["text"]}" font-size="17" font-weight="600">{escape(name)}</text>{star}
{text}
<circle cx="26" cy="106" r="5.5" fill="{color}"/><text x="39" y="110.5" fill="{c["soft"]}" font-size="12.5">{escape(lang)}</text>
</svg>
'''


def main():
    user = fetch()
    for theme in THEMES:
        (OUT / f"header-{theme}.svg").write_text(header(theme, user), "utf8", newline="\n")
        for repo in PROJECTS:
            (OUT / f"{repo.lower()}-{theme}.svg").write_text(project(theme, repo, user), "utf8", newline="\n")


if __name__ == "__main__":
    main()
