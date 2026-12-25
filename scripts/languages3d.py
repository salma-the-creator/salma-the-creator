"""Draws the main language of each public repository as 3D bars. Standard library only.
Usage: python scripts/languages3d.py USERNAME assets/languages.svg"""
import collections
import html
import json
import os
import sys
import urllib.request

user, out = sys.argv[1], sys.argv[2]
req = urllib.request.Request(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner")
if os.environ.get("GITHUB_TOKEN"):
    req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
repos = json.load(urllib.request.urlopen(req, timeout=30))
count = collections.Counter(r["language"] for r in repos if r["language"] and not r["fork"])
if not count:
    sys.exit("No languages found; keeping the old picture.")
rows, total = count.most_common(6), sum(count.values())
COLORS = [("#FF6BA6", "#F0327F", "#8E1B52"), ("#8FA6E6", "#2F4FC0", "#1E2A66"), ("#FFE07A", "#F2C230", "#B88A12"),
          ("#FFFFFF", "#DDE3F2", "#A9B6DD"), ("#A9BCF2", "#6F8ADB", "#3F57A8"), ("#FF9CC4", "#D81E69", "#6B143E")]
H, L, body = 90 + len(rows) * 74, 640, ""
for i, (name, n) in enumerate(rows):
    y, w, (t, f, s) = 70 + i * 74, max(24, L * n / rows[0][1]), COLORS[i]
    x, h, d = 250, 36, 18

    def bar(w, t, f, s, extra=""):
        return (f'<path d="M{x},{y}l{d},-{d}h{w:.1f}l-{d},{d}z" fill="{t}"{extra}/><path d="M{x + w:.1f},{y}l{d},-{d}v{h}l-{d},{d}z" fill="{s}"{extra}/>'
                f'<path d="M{x},{y}h{w:.1f}v{h}h-{w:.1f}z" fill="{f}"{extra}/>')
    body += (f'<text x="225" y="{y + 27}" text-anchor="end" font-size="24" fill="#DDE3F2">{html.escape(name)}</text>'
             + bar(L, "#2B3157", "#1E2342", "#181B33") + bar(w, t, f, s)
             + f'<text x="935" y="{y + 27}" font-size="24" fill="#FF86B5">{n} repo{"s" if n > 1 else ""} · {round(100 * n / total)}%</text>')
label = html.escape("Main language of my public repositories. " + ", ".join(f"{a}: {b}" for a, b in rows))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {H}" width="1200" height="{H}" role="img" aria-label="{label}"><title>{label}</title>
<style>text{{font-family:"JetBrains Mono",ui-monospace,Consolas,Menlo,monospace;font-weight:700}}</style>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14141C"/><stop offset=".62" stop-color="#1A2148"/><stop offset="1" stop-color="#4A1840"/></linearGradient></defs>
<rect width="1200" height="{H}" rx="18" fill="url(#bg)"/>{body}</svg>
'''
with open(out, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(svg)
print(label)
