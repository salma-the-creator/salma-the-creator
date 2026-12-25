"""Draws the last year of GitHub contributions as a 3D city. Standard library only.
Usage: python scripts/contributions3d.py USERNAME assets/activity.svg"""
import html
import re
import sys
import urllib.request

user, out = sys.argv[1], sys.argv[2]
page = urllib.request.urlopen(f"https://github.com/users/{user}/contributions", timeout=30).read().decode("utf-8")

days = {}
for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
    m = re.search(r'id="contribution-day-component-(\d+)-(\d+)"', tag)
    level = re.search(r'data-level="(\d)"', tag)
    if m and level:
        days[(int(m[2]), int(m[1]))] = [int(level[1]), 0]
for row, col, tip in re.findall(r'<tool-tip[^>]*for="contribution-day-component-(\d+)-(\d+)"[^>]*>([^<]*)', page):
    m = re.match(r"\s*([\d,]+) contribution", tip)
    if m and (int(col), int(row)) in days:
        days[(int(col), int(row))][1] = int(m[1].replace(",", ""))
if len(days) < 300:
    sys.exit("Could not read the contribution calendar; keeping the old picture.")

total = sum(c for _, c in days.values())
best = max(c for _, c in days.values())
active = sum(c > 0 for _, c in days.values())
# top, left side, right side for each level
COLORS = [("#2B3157", "#1E2342", "#181B33"), ("#5B7BE0", "#2F4FC0", "#1E2A66"), ("#A9BCF2", "#6F8ADB", "#3F57A8"),
          ("#FF6BA6", "#F0327F", "#8E1B52"), ("#FFE07A", "#F2C230", "#B88A12")]
S, G = 20.5, 17.5  # cell pitch, cube size
X0, Y0 = 160, 150


def p(x, y, z):
    return f"{X0 + (x - y) * .866:.1f},{Y0 + (x + y) * .5 - z:.1f}"


cubes = []
for (c, r), (level, count) in sorted(days.items(), key=lambda d: (sum(d[0]), d[0])):
    x, y, w = c * S, r * S, G
    h = 4 if not count else 14 + 106 * (count / best) ** .6
    t, l, q = COLORS[level]
    move = f' class="c" style="animation-delay:-{c % 9 * .5}s"' if count else ""
    cubes.append(
        f'<g{move}>'
        f'<polygon points="{p(x, y + w, h)} {p(x + w, y + w, h)} {p(x + w, y + w, 0)} {p(x, y + w, 0)}" fill="{l}"/>'
        f'<polygon points="{p(x + w, y, h)} {p(x + w, y + w, h)} {p(x + w, y + w, 0)} {p(x + w, y, 0)}" fill="{q}"/>'
        f'<polygon points="{p(x, y, h)} {p(x + w, y, h)} {p(x + w, y + w, h)} {p(x, y + w, h)}" fill="{t}"/></g>')

label = html.escape(f"{total} contributions in the last year, {active} active days, {best} on the best day")


def stat(x, y, value, name, color):
    return (f'<text x="{x + 4}" y="{y + 4}" font-size="76" font-weight="800" fill="#2F4FC0">{value}</text>'
            f'<text x="{x}" y="{y}" font-size="76" font-weight="800" fill="{color}">{value}</text>'
            f'<text x="{x}" y="{y + 32}" font-size="20" fill="#DDE3F2">{name}</text>')


svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 780" width="1200" height="780" role="img" aria-label="{label}"><title>{label}</title>
<style>text{{font-family:"JetBrains Mono",ui-monospace,Consolas,Menlo,monospace}}.c{{animation:f 4s ease-in-out infinite}}@keyframes f{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}@media(prefers-reduced-motion:reduce){{.c{{animation:none}}}}</style>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14141C"/><stop offset=".62" stop-color="#1A2148"/><stop offset="1" stop-color="#4A1840"/></linearGradient></defs>
<rect width="1200" height="780" rx="18" fill="url(#bg)"/>
{stat(640, 120, total, "contributions this year", "#FFFFFF")}{stat(70, 560, active, "active days", "#FF6BA6")}{stat(70, 690, best, "on the best day", "#F2C230")}
{"".join(cubes)}
</svg>
'''
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(svg)
print(label)
