"""Render the certifications card (dark + light SVG) shown in the READMEs.

The data is static (taken from the LinkedIn "Licenses & certifications" list),
so run this by hand after editing FEATURED / COURSES and commit the output:

    python3 .github/scripts/certifications_card.py
"""

import os
from html import escape

OUT_DIR = "assets"
WIDTH = 985
FONT = "ConsolasFallback,Consolas,'SF Mono',Menlo,'DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans','Noto Sans CJK SC','Helvetica Neue',Arial,sans-serif"

THEMES = {
    "dark": {
        "bg": "#0d1117", "bar": "#161b22", "border": "#30363d", "text": "#c9d1d9", "muted": "#8b949e",
        "tile": "#161b22", "tile_hi": "#1c2128", "prompt": "#9fef00", "cmd": "#a5d6ff", "chip": "#0d1117",
        "gold": "#e3b341",
    },
    "light": {
        "bg": "#f6f8fa", "bar": "#eaeef2", "border": "#d0d7de", "text": "#24292f", "muted": "#57606a",
        "tile": "#ffffff", "tile_hi": "#ffffff", "prompt": "#2b7a0b", "cmd": "#0a3069", "chip": "#f6f8fa",
        "gold": "#9a6700",
    },
}

# --- logos (simple-icons paths, 24x24 viewBox) -----------------------------------
GOOGLE = "M12.48 10.92v3.28h7.84c-.24 1.84-.853 3.187-1.787 4.133-1.147 1.147-2.933 2.4-6.053 2.4-4.827 0-8.6-3.893-8.6-8.72s3.773-8.72 8.6-8.72c2.6 0 4.507 1.027 5.907 2.347l2.307-2.307C18.747 1.44 16.133 0 12.48 0 5.867 0 .307 5.387.307 12s5.56 12 12.173 12c3.573 0 6.267-1.173 8.373-3.36 2.16-2.16 2.84-5.213 2.84-7.667 0-.76-.053-1.467-.173-2.053H12.48z"
COURSERA = "M11.374 23.977c-4.183-.21-8.006-2.626-9.959-6.347-2.097-3.858-1.871-8.864.732-12.454C4.748 1.338 9.497-.698 14.281.23c4.583.857 8.351 4.494 9.358 8.911 1.122 4.344-.423 9.173-3.925 12.04-2.289 1.953-5.295 2.956-8.34 2.797zm7.705-8.05a588.737 588.737 0 0 0-3.171-1.887c-.903 1.483-2.885 2.248-4.57 1.665-2.024-.639-3.394-2.987-2.488-5.134.801-2.009 2.79-2.707 4.357-2.464a4.19 4.19 0 0 1 2.623 1.669c1.077-.631 2.128-1.218 3.173-1.855-2.03-3.118-6.151-4.294-9.656-2.754-3.13 1.423-4.89 4.68-4.388 7.919.54 3.598 3.73 6.486 7.716 6.404a7.664 7.664 0 0 0 6.404-3.563z"
COPILOT = "M23.922 16.997C23.061 18.492 18.063 22.02 12 22.02 5.937 22.02.939 18.492.078 16.997A.641.641 0 0 1 0 16.741v-2.869a.883.883 0 0 1 .053-.22c.372-.935 1.347-2.292 2.605-2.656.167-.429.414-1.055.644-1.517a10.098 10.098 0 0 1-.052-1.086c0-1.331.282-2.499 1.132-3.368.397-.406.89-.717 1.474-.952C7.255 2.937 9.248 1.98 11.978 1.98c2.731 0 4.767.957 6.166 2.093.584.235 1.077.546 1.474.952.85.869 1.132 2.037 1.132 3.368 0 .368-.014.733-.052 1.086.23.462.477 1.088.644 1.517 1.258.364 2.233 1.721 2.605 2.656a.841.841 0 0 1 .053.22v2.869a.641.641 0 0 1-.078.256Zm-11.75-5.992h-.344a4.359 4.359 0 0 1-.355.508c-.77.947-1.918 1.492-3.508 1.492-1.725 0-2.989-.359-3.782-1.259a2.137 2.137 0 0 1-.085-.104L4 11.746v6.585c1.435.779 4.514 2.179 8 2.179 3.486 0 6.565-1.4 8-2.179v-6.585l-.098-.104s-.033.045-.085.104c-.793.9-2.057 1.259-3.782 1.259-1.59 0-2.738-.545-3.508-1.492a4.359 4.359 0 0 1-.355-.508Zm2.328 3.25c.549 0 1 .451 1 1v2c0 .549-.451 1-1 1-.549 0-1-.451-1-1v-2c0-.549.451-1 1-1Zm-5 0c.549 0 1 .451 1 1v2c0 .549-.451 1-1 1-.549 0-1-.451-1-1v-2c0-.549.451-1 1-1Zm3.313-6.185c.136 1.057.403 1.913.878 2.497.442.544 1.134.938 2.344.938 1.573 0 2.292-.337 2.657-.751.384-.435.558-1.15.558-2.361 0-1.14-.243-1.847-.705-2.319-.477-.488-1.319-.862-2.824-1.025-1.487-.161-2.192.138-2.533.529-.269.307-.437.808-.438 1.578v.021c0 .265.021.562.063.893Zm-1.626 0c.042-.331.063-.628.063-.894v-.02c-.001-.77-.169-1.271-.438-1.578-.341-.391-1.046-.69-2.533-.529-1.505.163-2.347.537-2.824 1.025-.462.472-.705 1.179-.705 2.319 0 1.211.175 1.926.558 2.361.365.414 1.084.751 2.657.751 1.21 0 1.902-.394 2.344-.938.475-.584.742-1.44.878-2.497Z"


def logo(kind, x, y, s):
    """Draw a logo of size s at (x, y) (top-left)."""
    k = s / 24
    if kind == "eccouncil":
        return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .22}" fill="#ffffff"/>'
                f'<rect x="{x}" y="{y + s * .78}" width="{s}" height="{s * .22}" fill="#c8102e"/>'
                f'<text x="{x + s / 2}" y="{y + s * .52}" text-anchor="middle" font-family="Impact,\'Arial Black\',{SANS}" '
                f'font-weight="900" font-size="{s * .36}" fill="#c8102e">C|EH</text>'
                f'<text x="{x + s / 2}" y="{y + s * .935}" text-anchor="middle" font-family="{SANS}" font-weight="700" '
                f'font-size="{s * .13}" fill="#ffffff" letter-spacing="0.5">EC-COUNCIL</text>')
    if kind == "google":
        return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .22}" fill="#ffffff"/>'
                f'<path transform="translate({x + s * .18} {y + s * .18}) scale({k * .64})" d="{GOOGLE}" fill="url(#g-google)"/>')
    if kind == "coursera":
        return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .22}" fill="#0056d2"/>'
                f'<path transform="translate({x + s * .2} {y + s * .2}) scale({k * .6})" d="{COURSERA}" fill="#ffffff"/>')
    if kind == "copilot":
        return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .22}" fill="url(#g-copilot)"/>'
                f'<path transform="translate({x + s * .18} {y + s * .18}) scale({k * .64})" d="{COPILOT}" fill="#ffffff"/>')
    if kind == "microsoft":
        q, g, o = s * .2, s * .03, s * .29
        return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .22}" fill="#ffffff"/>'
                f'<rect x="{x + o}" y="{y + o}" width="{q}" height="{q}" fill="#f25022"/>'
                f'<rect x="{x + o + q + g}" y="{y + o}" width="{q}" height="{q}" fill="#7fba00"/>'
                f'<rect x="{x + o}" y="{y + o + q + g}" width="{q}" height="{q}" fill="#00a4ef"/>'
                f'<rect x="{x + o + q + g}" y="{y + o + q + g}" width="{q}" height="{q}" fill="#ffb900"/>')
    if kind == "hsk":
        return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .22}" fill="#ffffff"/>'
                f'<circle cx="{x + s / 2}" cy="{y + s / 2}" r="{s * .38}" fill="#0b8a3e"/>'
                f'<circle cx="{x + s / 2}" cy="{y + s / 2}" r="{s * .31}" fill="none" stroke="#ffffff" stroke-width="{s * .025}"/>'
                f'<text x="{x + s / 2}" y="{y + s * .64}" text-anchor="middle" font-family="\'Noto Serif CJK SC\',\'Songti SC\',serif" '
                f'font-weight="700" font-size="{s * .36}" fill="#ffffff">汉</text>')
    if kind == "linkedin":
        return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .22}" fill="#0a66c2"/>'
                f'<text x="{x + s / 2}" y="{y + s * .74}" text-anchor="middle" font-family="{SANS}" font-weight="800" '
                f'font-size="{s * .66}" fill="#ffffff" letter-spacing="-1">in</text>')
    raise ValueError(kind)


# --- data -------------------------------------------------------------------------
# (logo, title lines, issuer, issued, tag, accent colour)
FEATURED = [
    ("eccouncil", ["Certified Ethical", "Hacker (Master)"], "EC-Council", "2026.08", "C|EH MASTER", "#e3b341"),
    ("eccouncil", ["Certified Ethical", "Hacker"], "EC-Council", "2026.06", "C|EH", "#c8102e"),
    ("google", ["Google Cybersecurity", "Professional Cert."], "Google · Coursera", "2026.04", "PROFESSIONAL", "#4285f4"),
    ("copilot", ["GitHub Copilot"], "Microsoft", "2026.11", "MICROSOFT CERT.", "#8957e5"),
    ("hsk", ["HSK Level 6", "汉语水平考试 六级"], "Hanban / Confucius Inst.", "2012.06", "HIGHEST LEVEL", "#0b8a3e"),
]

# (logo, title, issuer, issued)
COURSES = [
    ("google", "Automate Cybersecurity Tasks with Python", "Google", "2026.03"),
    ("google", "Connect and Protect: Networks and Network Security", "Google", "2026.03"),
    ("google", "Tools of the Trade: Linux and SQL", "Google", "2025.07"),
    ("google", "Google AI Essentials", "Google", "2025.07"),
    ("google", "Google Prompting Essentials", "Google", "2025.07"),
    ("linkedin", "网络安全：威胁一览", "LinkedIn", "2025.10"),
    ("linkedin", "Python 进阶实战", "LinkedIn", "2025.09"),
    ("linkedin", "Python 高级知识", "LinkedIn", "2025.09"),
]


def render_svg(theme):
    c = THEMES[theme]
    pad, gap = 24, 14
    n = len(FEATURED)
    tw = (WIDTH - 2 * pad - (n - 1) * gap) / n
    th = 236
    hero_top = 84
    out = []

    for i, (lg, title, issuer, date, tag, accent) in enumerate(FEATURED):
        x = pad + i * (tw + gap)
        y = hero_top
        master = tag.endswith("MASTER")
        stroke = "url(#g-gold)" if master else c["border"]
        sw = 1.6 if master else 1
        if master:
            out.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12" fill="none" stroke="{c["gold"]}" '
                       f'stroke-opacity=".35" stroke-width="6" filter="url(#glow)"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12" fill="{c["tile_hi"] if master else c["tile"]}" stroke="{stroke}" stroke-width="{sw}"/>')
        out.append(f'<path d="M{x + 12} {y + 0.8} H{x + tw - 12}" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>')
        ls = 64
        out.append(f'<g filter="url(#shadow)">{logo(lg, x + (tw - ls) / 2, y + 24, ls)}</g>')
        # tag pill
        pw = len(tag) * 7.2 + 18
        py = y + 104
        out.append(f'<rect x="{x + (tw - pw) / 2}" y="{py}" width="{pw}" height="20" rx="10" fill="{accent}" fill-opacity=".15" stroke="{accent}" stroke-opacity=".6"/>')
        out.append(f'<text x="{x + tw / 2}" y="{py + 14}" text-anchor="middle" font-size="11" font-weight="700" fill="{accent if not master else c["gold"]}" letter-spacing="0.6">{escape(tag)}</text>')
        ty = y + 148 if len(title) > 1 else y + 158
        for j, line in enumerate(title):
            out.append(f'<text x="{x + tw / 2}" y="{ty + j * 19}" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="700" fill="{c["text"]}">{escape(line)}</text>')
        out.append(f'<text x="{x + tw / 2}" y="{y + th - 34}" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{c["muted"]}">{escape(issuer)}</text>')
        out.append(f'<text x="{x + tw / 2}" y="{y + th - 15}" text-anchor="middle" font-size="12" fill="{accent if not master else c["gold"]}">✓ {date}</text>')

    # courses
    sec_y = hero_top + th + 44
    out.append(f'<text x="{pad}" y="{sec_y}"><tspan fill="{c["prompt"]}">long-910@certs</tspan><tspan fill="{c["muted"]}">:~$ </tspan>'
               f'<tspan fill="{c["cmd"]}">ls ./courses --sort=date</tspan></text>')
    cols, rh = 2, 40
    cw = (WIDTH - 2 * pad - gap) / cols
    list_top = sec_y + 16
    courses = sorted(COURSES, key=lambda r: r[3], reverse=True)
    for i, (lg, title, issuer, date) in enumerate(courses):
        col, row = i % cols, i // cols
        x = pad + col * (cw + gap)
        y = list_top + row * (rh + 8)
        out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{rh}" rx="8" fill="{c["tile"]}" stroke="{c["border"]}"/>')
        out.append(logo(lg, x + 9, y + 8, 24))
        out.append(f'<text x="{x + 44}" y="{y + 25}" font-family="{SANS}" font-size="13" font-weight="600" fill="{c["text"]}">{escape(title)}</text>')
        out.append(f'<text x="{x + cw - 12}" y="{y + 25}" text-anchor="end" font-size="11.5" fill="{c["muted"]}">{date}</text>')
    rows = (len(COURSES) + cols - 1) // cols
    height = list_top + rows * (rh + 8) + 16

    total = len(FEATURED) + len(COURSES)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height:.0f}" viewBox="0 0 {WIDTH} {height:.0f}" font-family="{FONT}" font-size="14px">
<defs>
<linearGradient id="g-google" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ea4335"/><stop offset=".35" stop-color="#fbbc05"/><stop offset=".65" stop-color="#34a853"/><stop offset="1" stop-color="#4285f4"/></linearGradient>
<linearGradient id="g-copilot" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8957e5"/><stop offset="1" stop-color="#1f6feb"/></linearGradient>
<linearGradient id="g-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f9e2a2"/><stop offset=".5" stop-color="#e3b341"/><stop offset="1" stop-color="#9e6a03"/></linearGradient>
<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="shadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#000" flood-opacity="{.45 if theme == 'dark' else .15}"/></filter>
</defs>
<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1:.0f}" rx="10" fill="{c['bg']}" stroke="{c['border']}"/>
<path d="M0.5 30 V10.5 a10 10 0 0 1 10 -10 H{WIDTH - 10.5} a10 10 0 0 1 10 10 V30 Z" fill="{c['bar']}" stroke="{c['border']}"/>
<circle cx="20" cy="15" r="6" fill="#ff5f56"/><circle cx="40" cy="15" r="6" fill="#ffbd2e"/><circle cx="60" cy="15" r="6" fill="#27c93f"/>
<text x="{WIDTH / 2}" y="20" text-anchor="middle" fill="{c['muted']}">long-910@certs: ~/certifications — {total} credentials</text>
<text x="{pad}" y="64"><tspan fill="{c['prompt']}">long-910@certs</tspan><tspan fill="{c['muted']}">:~$ </tspan><tspan fill="{c['cmd']}">ls ./featured --verified</tspan></text>
{chr(10).join(out)}
</svg>
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for theme in THEMES:
        path = os.path.join(OUT_DIR, f"certifications-{theme}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(render_svg(theme))
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
