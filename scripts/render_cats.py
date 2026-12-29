#!/usr/bin/env python3
"""Build the profile's original cat SVGs from the public GitHub activity calendar."""
import argparse
import calendar
from datetime import date, timedelta
from html import escape
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
USER = "navyaanubhutii"
INK = "#4b3544"
PINK = "#df8e9b"
CREAM = "#fff7eb"
PEACH = "#ffd2ad"
BROWN = "#bb785e"


class ContributionParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = {}
        self.labels = {}
        self.tip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a and a.get("id"):
            self.ids[a["id"]] = (a["data-date"], int(a["data-level"]))
        elif tag == "tool-tip" and a.get("for"):
            self.tip = a["for"]
            self.labels[self.tip] = ""

    def handle_data(self, text):
        if self.tip:
            self.labels[self.tip] += text

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tip = None

    def result(self):
        days = {}
        for key, (day, level) in self.ids.items():
            if not level:
                days[day] = 0
                continue
            match = re.search(r"([\d,]+)\s+contributions?", self.labels.get(key, ""))
            if not match:
                raise ValueError(f"Could not read counts for {day}")
            days[day] = int(match.group(1).replace(",", ""))
        if len(days) < 350:
            raise ValueError("Incomplete contribution calendar; refusing to overwrite last good animation")
        return dict(sorted(days.items()))


def fetch_days():
    url = f"https://github.com/users/{USER}/contributions"
    request = urllib.request.Request(url, headers={"User-Agent": "Navya-profile-calendar/1.0", "Accept": "text/html"})
    with urllib.request.urlopen(request, timeout=35) as response:
        parser = ContributionParser()
        parser.feed(response.read().decode("utf-8"))
    return parser.result()


# The original cat is built from SVG geometry, with a wagging tail, blinking eyes
# and two animated paws. All animation stays in the image; no JavaScript.
def cat(animated=True):
    tail_anim = '<animateTransform attributeName="transform" type="rotate" values="0 -22 4;-27 -22 4;0 -22 4;17 -22 4;0 -22 4" dur="2.3s" repeatCount="indefinite"/>' if animated else ''
    eyes = '<animate attributeName="ry" values="2.2;2.2;.2;2.2;2.2" keyTimes="0;.72;.76;.8;1" dur="4.6s" repeatCount="indefinite"/>' if animated else ''
    paws = '<animateTransform attributeName="transform" type="rotate" values="-10 13 11;14 13 11;-10 13 11" dur=".55s" repeatCount="indefinite"/>' if animated else ''
    return f'''
    <g stroke="{INK}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">
      <g><path d="M-21 4 Q-39 0 -33 -14 Q-31 -20 -24 -17" fill="none" stroke="{INK}" stroke-width="7"/>
      <path d="M-21 4 Q-39 0 -33 -14 Q-31 -20 -24 -17" fill="none" stroke="{PEACH}" stroke-width="4.5"/>{tail_anim}</g>
      <ellipse cx="-10" cy="3" rx="19" ry="11" fill="{PEACH}"/>
      <path d="M-14 -6l-2 5 M-8 -7l-2 5 M-2 -7l-2 5" stroke="{BROWN}" fill="none" stroke-width="1.5"/>
      <ellipse cx="-20" cy="13" rx="5.5" ry="3.4" fill="{CREAM}"/>
      <g><ellipse cx="12" cy="13" rx="5.5" ry="3.4" fill="{CREAM}"/>{paws}</g>
      <path d="M1 -8 L0 -23 Q1 -25 4 -23 L14 -16 Q20 -17 25 -13 L34 -23 Q37 -24 36 -20 L35 -5 Q38 7 26 11 Q14 15 5 8 Q-1 3 1 -8Z" fill="{PEACH}"/>
      <path d="M4 -18 L5 -10 L11 -15Z M32 -18 L28 -12 L34 -9Z" fill="{PINK}" stroke="none"/>
      <path d="M15 -13 L15 -8 M20 -13 L20 -9 M25 -11 L24 -7" fill="none" stroke="{BROWN}" stroke-width="1.6"/>
      <ellipse cx="12" cy="0" rx="5" ry="2.4" fill="{PINK}" stroke="none" opacity=".8"/>
      <ellipse cx="31" cy="1" rx="4" ry="2.2" fill="{PINK}" stroke="none" opacity=".8"/>
      <ellipse cx="16" cy="-3" rx="1.7" ry="2.2" fill="{INK}" stroke="none">{eyes}</ellipse>
      <ellipse cx="28" cy="-3" rx="1.7" ry="2.2" fill="{INK}" stroke="none">{eyes}</ellipse>
      <path d="M20 1 Q22 -1 24 1 L22 3Z" fill="{PINK}" stroke="none"/>
      <path d="M22 3q-2 3 -4 0 M22 3q2 3 4 0" fill="none" stroke-width=".9"/>
      <path d="M8 1l-6 -2 M8 4l-6 1 M33 2l6 -1 M33 5l6 2" fill="none" stroke-width=".8"/>
      <path d="M4 9l11 3" stroke="{PINK}" stroke-width="2.7"/>
      <circle cx="10" cy="12" r="2.1" fill="#f7c76d" stroke-width=".8"/>
    </g>'''


def header():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="224" viewBox="0 0 920 224" role="img" aria-labelledby="title desc">
<title id="title">Hi, I'm Navya Anubhuti</title><desc id="desc">An animated peach-colored cat blinks and wags its tail beside the name Navya Anubhuti.</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#2f253b"/><stop offset="1" stop-color="#4c354b"/></linearGradient>
  <radialGradient id="halo"><stop stop-color="#f8c4bd" stop-opacity=".22"/><stop offset="1" stop-color="#f8c4bd" stop-opacity="0"/></radialGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#fff0de" opacity=".12"/></pattern>
  <style>@media (prefers-reduced-motion: reduce) {{ .motion {{ display:none }} .still {{ display:inline }} }} </style>
</defs>
<rect x="1" y="1" width="918" height="222" rx="22" fill="url(#bg)" stroke="#795d77"/>
<rect x="2" y="2" width="916" height="220" rx="21" fill="url(#dots)"/>
<circle cx="761" cy="111" r="110" fill="url(#halo)"/>
<path d="M35 32h38 M35 32v38 M885 192h-38 M885 192v-38" stroke="#dba6b6" opacity=".65" fill="none" stroke-width="2" stroke-linecap="round"/>
<g font-family="Segoe UI, Arial, sans-serif">
  <text x="54" y="59" fill="#f4b9bd" font-size="14" letter-spacing="3" font-weight="600">HELLO, WORLD!</text>
  <text x="50" y="116" fill="#fff5e9" font-size="48" font-weight="700" letter-spacing="-1.6">Navya Anubhuti</text>
  <path d="M54 132h76" stroke="#e2a2b1" stroke-width="3" stroke-linecap="round"/>
  <text x="54" y="157" fill="#dfc7dc" font-size="17">Computer science · AI · inclusive technology</text>
  <text x="54" y="188" fill="#f3d5c5" font-size="14" font-style="italic">Building thoughtful things, one commit at a time.</text>
</g>
<g fill="#f8d3aa">
  <path d="M824 46l3 9 9 3-9 3-3 9-3-9-9-3 9-3Z"><animate attributeName="opacity" values=".35;1;.35" dur="2.2s" repeatCount="indefinite"/></path>
  <path d="M688 77l2 6 6 2-6 2-2 6-2-6-6-2 6-2Z" opacity=".8"/>
  <path d="M866 102l2 6 6 2-6 2-2 6-2-6-6-2 6-2Z" opacity=".55"/>
</g>
<ellipse cx="766" cy="169" rx="86" ry="12" fill="#211e2c" opacity=".45"/>
<g transform="translate(766 131) scale(2.02)">
 <g class="motion">{cat()}<animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" dur="2.8s" repeatCount="indefinite"/></g>
 <g class="still" display="none">{cat(False)}</g>
</g>
<g transform="translate(836 146)"><path d="M0 4C-12-5-5-15 0-8C5-15 12-5 0 4Z" fill="#f2a6b3"><animateTransform attributeName="transform" type="translate" values="0 5;0 -6;0 5" dur="2.8s" repeatCount="indefinite"/></path></g>
</svg>'''


def snack_graph(days):
    start, end = date.fromisoformat(min(days)), date.fromisoformat(max(days))
    base = start - timedelta(days=(start.weekday()+1)%7)
    step = 15
    gx, gy = 40, 76
    # fixed-size 53/54 columns; compute width from actual calendar range
    cols = (end-base).days//7+1
    width = max(872, gx + cols*step + 27)
    height = 244
    active = []
    grid, labels = [], []
    prev_month = None
    for day_str, count in sorted(days.items()):
        day = date.fromisoformat(day_str)
        col, row = divmod((day-base).days, 7)
        x, y = gx+col*step, gy+row*step
        grid.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="#493b52" stroke="#66526a" stroke-width=".45"/>')
        if day.month != prev_month:
            if not labels or x-float(re.search(r'x="([\d.]+)"', labels[-1]).group(1)) >= 40:
                labels.append(f'<text x="{x}" y="67">{calendar.month_abbr[day.month]}</text>')
                prev_month = day.month
        if count > 0:
            active.append((day_str, count, x+6, y+6))

    # Travel from the previous target to the next and pause for the bite.
    # Cat's center is shifted so its mouth (x=22 in its own coordinate system)
    # meets the biscuit center at the bite; then a short chew bounce.
    origin = (22, 190)
    times = [0.]
    poses = [origin]
    bites = []
    clock = .65
    times.append(clock); poses.append(origin)
    for day, count, x, y in active:
        target = (x-11, y-1)
        distance = math.dist(poses[-1], target)
        clock += max(.18, min(1.55, distance / 165))
        times.append(clock); poses.append(target)
        bite = clock + .15
        times.extend([bite, bite+.12, bite+.26])
        poses.extend([target, (target[0],target[1]+2.2),target])
        clock = bite + .30
        times.append(clock); poses.append(target)
        bites.append((day,count,x,y,bite))
    clock += max(.28, min(1.5, math.dist(poses[-1], (width-43,190))/165))
    times.append(clock); poses.append((width-43,190))
    clock += 1.15
    times.append(clock); poses.append(poses[-1])
    # Loop: hold the final pose, reset at the exact start of the new cycle.
    duration = clock
    def fmt(v): return f"{v:.5f}".rstrip("0").rstrip(".") or "0"
    keytimes = ";".join(fmt(t/duration) for t in times)
    values = ";".join(f"{fmt(x)} {fmt(y)}" for x,y in poses)
    treats = []
    for day,count,x,y,bite in bites:
        color = "#f1b5ba" if count==1 else "#ffc992" if count<5 else "#ffe0a9"
        # Fish-shaped cat cookie. A hidden-after-bite copy fades out.
        geom = f'<path d="M-5 0Q0-5 4 0Q0 5-5 0ZM4 0l3-3v6Z" fill="{color}" stroke="#6e434d" stroke-width=".45"/><circle cx="-2" cy="-0.5" r=".65" fill="#6e434d"/>'
        t0,t1=fmt(bite/duration),fmt(min(duration,bite+.14)/duration)
        treats.append(f'<g transform="translate({x} {y})"><title>{escape(day)}: {count} contribution{"s" if count != 1 else ""}</title><g class="motion">{geom}<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{t0};{t1};1" dur="{fmt(duration)}s" repeatCount="indefinite"/></g><g class="still" display="none">{geom}</g></g>')
    motion = f'<animateTransform attributeName="transform" type="translate" values="{values}" keyTimes="{keytimes}" dur="{fmt(duration)}s" calcMode="linear" repeatCount="indefinite"/>'
    points = sum(days.values())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">The contribution snack hunt</title><desc id="desc">A cat visits every active day on Navya's public GitHub contribution calendar and eats one fish-shaped cookie per active day. {len(active)} active days and {points} contributions, {start} through {end}.</desc>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#2f253b"/><stop offset="1" stop-color="#443246"/></linearGradient><style>@media (prefers-reduced-motion: reduce) {{ .motion {{ display:none }} .still {{ display:inline }} }}</style></defs>
<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="19" fill="url(#bg)" stroke="#785d77"/>
<g font-family="Segoe UI, Arial, sans-serif">
<text x="25" y="31" fill="#fff5e9" font-size="19" font-weight="700">The contribution snack hunt</text>
<text x="25" y="49" fill="#cbb4ce" font-size="11">One fish cookie per active day · public GitHub calendar</text>
<text x="{width-25}" y="33" fill="#ffd2ad" font-size="13" text-anchor="end" font-weight="600">{len(active)} treats · {points} contributions</text>
<g fill="#d4becf" font-size="9">{''.join(labels)}
<text x="13" y="{gy+24}">M</text><text x="13" y="{gy+54}">W</text><text x="13" y="{gy+84}">F</text></g>
</g>
<g>{''.join(grid)}</g>
<g>{''.join(treats)}</g>
<g class="motion" transform="translate({origin[0]} {origin[1]})"><g transform="scale(.5)">{cat()}</g>{motion}</g>
<g class="still" display="none" transform="translate(24 191) scale(.5)">{cat(False)}</g>
<path d="M24 207H{width-24}" stroke="#775b70" stroke-width=".75"/>
<g font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#dfc7dc"><text x="25" y="226">Keep coding, keep the kitty fed.</text><text x="{width-25}" y="226" text-anchor="end">{start:%b %d, %Y} – {end:%b %d, %Y}</text></g>
</svg>'''


def activity_diary(days):
    """A self-contained, accessible monthly contribution summary."""
    end = date.fromisoformat(max(days))
    last_month = end.year * 12 + end.month - 1
    month_ids = list(range(last_month - 11, last_month + 1))
    totals = {key: 0 for key in month_ids}
    longest = run = 0
    previous = None
    for iso, count in sorted(days.items()):
        day = date.fromisoformat(iso)
        key = day.year * 12 + day.month - 1
        if key in totals:
            totals[key] += count
        if count:
            run = run + 1 if previous and day == previous + timedelta(days=1) else 1
            longest = max(longest, run)
        else:
            run = 0
        previous = day
    peak = max(month_ids, key=lambda key: totals[key])
    peak_count = totals[peak]
    peak_name = f"{calendar.month_abbr[peak % 12 + 1]} {peak // 12}" if peak_count else "Not yet"
    max_value = max(1, peak_count)
    bars = []
    monthly_desc = []
    for i, key in enumerate(month_ids):
        month = calendar.month_abbr[key % 12 + 1]
        year = key // 12
        count = totals[key]
        x = 322 + i * 43
        height = max(2, round(71 * count / max_value))
        color = "#ffd2ad" if count and key == peak else "#df8e9b" if count else "#59465d"
        monthly_desc.append(f"{month} {year}: {count}")
        bars.append(f'<g><title>{month} {year}: {count} contributions</title><rect x="{x}" y="{146-height}" width="25" height="{height}" rx="5" fill="{color}"/><text x="{x+12.5}" y="162" fill="#dfc7dc" font-size="10" text-anchor="middle">{month}</text>' + (f'<text x="{x+12.5}" y="{140-height}" font-size="10" text-anchor="middle" fill="#fff3e6">{count}</text>' if count else '') + '</g>')
    days_word = 'day' if longest == 1 else 'days'
    peak_text = f"{peak_count} contribution{'s' if peak_count != 1 else ''}"
    description = escape(f"Longest activity streak: {longest} {days_word}. Busiest month: {peak_name}, {peak_text}. Monthly contributions: {', '.join(monthly_desc)}. Public contribution calendar, ending {end}.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="872" height="200" viewBox="0 0 872 200" role="img" aria-labelledby="title desc">
<title id="title">Coding rhythm</title><desc id="desc">{description}</desc>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#2f253b"/><stop offset="1" stop-color="#443246"/></linearGradient></defs>
<rect x="1" y="1" width="870" height="198" rx="19" fill="url(#bg)" stroke="#785d77"/>
<g font-family="Segoe UI, Arial, sans-serif">
  <text x="26" y="30" fill="#fff5e9" font-size="19" font-weight="700">Coding rhythm</text>
  <g transform="translate(274 27) rotate(-17)" fill="#e2a2b1" opacity=".8"><ellipse rx="8" ry="6"/><ellipse cx="-10" cy="-6" rx="3.8" ry="4.5"/><ellipse cx="-3.5" cy="-12" rx="3.7" ry="4.5"/><ellipse cx="4" cy="-12" rx="3.7" ry="4.5"/><ellipse cx="10" cy="-6" rx="3.7" ry="4.5"/></g>
  <rect x="24" y="44" width="252" height="59" rx="11" fill="#4b3b51"/>
  <text x="37" y="63" font-size="10" fill="#e6bfd0" letter-spacing="1.2">LONGEST ACTIVE STREAK</text>
  <text x="36" y="90" fill="#fff3e6" font-size="24" font-weight="700">{longest} <tspan font-size="14" font-weight="400">{days_word}</tspan></text>
  <rect x="24" y="111" width="252" height="59" rx="11" fill="#4b3b51"/>
  <text x="37" y="130" font-size="10" fill="#e6bfd0" letter-spacing="1.2">BUSIEST MONTH</text>
  <text x="36" y="153" font-size="19" fill="#ffd2ad" font-weight="700">{peak_name}</text><text x="261" y="155" text-anchor="end" font-size="11" fill="#dfc7dc">{peak_text}</text>
  <text x="322" y="30" font-size="15" fill="#fff5e9" font-weight="600">Contributions by month</text>
  <text x="847" y="30" text-anchor="end" font-size="10" fill="#dfc7dc">Last 12 calendar months</text>
  <path d="M316 146H848" stroke="#76617a" stroke-width=".8"/>
  {''.join(bars)}
  <text x="847" y="185" text-anchor="end" font-size="10" fill="#dfc7dc">Public activity through {end:%b %d, %Y}</text>
</g></svg>'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--snapshot", type=Path, help="Optional verified public calendar JSON (for bootstrap or tests)")
    args = p.parse_args()
    days = json.loads(args.snapshot.read_text()) if args.snapshot else fetch_days()
    if not days or any(not isinstance(c, int) or c<0 for c in days.values()):
        raise ValueError("Invalid calendar")
    (ROOT/"assets").mkdir(exist_ok=True)
    (ROOT/"assets"/"hello-cat.svg").write_text(header(), encoding="utf-8")
    (ROOT/"assets"/"contribution-snacks.svg").write_text(snack_graph(days), encoding="utf-8")
    (ROOT/"assets"/"coding-rhythm.svg").write_text(activity_diary(days), encoding="utf-8")


if __name__ == "__main__":
    main()
