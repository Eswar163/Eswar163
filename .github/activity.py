"""Render only the contribution levels visible on the public GitHub calendar."""
import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.levels = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'td' and 'data-date' in attrs and 'data-level' in attrs:
            date = datetime.date.fromisoformat(attrs['data-date'])
            level = int(attrs['data-level'])
            if not 0 <= level <= 4:
                raise ValueError('Invalid contribution level')
            self.levels[date.isoformat()] = level

def svg(name, w, h, body):
    target = Path('assets') / (name + '.svg')
    target.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Segoe UI,Arial,sans-serif">'+body+'</svg>', encoding='utf8')

calendar = Calendar()
req = Request('https://github.com/users/Eswar163/contributions', headers={'User-Agent':'Eswar163-public-profile'})
with urlopen(req, timeout=30) as response:
    calendar.feed(response.read().decode('utf-8'))
days = dict(sorted(calendar.levels.items()))
if not 365 <= len(days) <= 372:
    raise ValueError('Incomplete calendar, preserving the previous graph')
last = datetime.date.fromisoformat(max(days))
start = datetime.date.fromisoformat(min(days))
if (last-start).days != len(days)-1 or last < datetime.datetime.now(datetime.timezone.utc).date()-datetime.timedelta(days=2):
    raise ValueError('Stale or discontinuous calendar')
print(len(days), 'days through', last)
grid=''
for i,(date,level) in enumerate(days.items()):
    x=18+15*(i//7);y=43+15*(i%7)
    color=['#252c37','#7d243a','#c73251','#fb5871','#ffacaa'][level]
    grid+=f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"/>'
    d=datetime.date.fromisoformat(date)
    if d.day==1 and x<797:grid+=f'<text x="{x}" y="28" font-size="13" fill="#bbc5d4">{d:%b}</text>'
path='M24 49 '+' '.join(f'L{24+i*15} {49+15*((i//4)%7 if i<28 else 6-((i-28)//4)%7)}' for i in range(53))
svg('activity',830,190,f'<rect width="830" height="190" fill="#10151d" rx="12"/>'+grid+f'<path d="{path}" fill="none" stroke="#ffe3da" stroke-width="7" stroke-linecap="round" stroke-dasharray="52 920"><animate attributeName="stroke-dashoffset" values="52;-920" dur="14s" repeatCount="indefinite"/></path><text x="18" y="174" fill="#bdc8d8" font-size="14">Eswar163   /   {sum(v>0 for v in days.values())} active days   ·   {min(days)} — {max(days)}</text>')
