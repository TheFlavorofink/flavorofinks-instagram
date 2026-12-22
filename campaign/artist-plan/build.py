"""Ninety dated carousels in thirty artist looks (23 Dec 2026 to 22 Mar 2027).

posts/*.txt holds all the writing. One post looks like this:
    @ date | topic | artist number | cover title | cover picture
    - prompt | note | picture          (five of these)
    = closing line | note | picture
    > caption, paragraphs split by //
Run:  python3 build.py check            check the writing
      python3 build.py 2026-12-23 7     render seven days into out/
"""
import datetime as dt
import glob
import json
import os
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '3-month-plan', 'tools'))
import masters  # noqa: E402
import styles  # noqa: E402
from artist import MOTIFS  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

START, DAYS = dt.date(2026, 12, 23), 90
TAGS = {
    'Journaling': 'journaling journalprompts dailyjournaling journalideas writingprompts',
    'Family Legacy': 'familyhistory familystories familylegacy journalprompts familytraditions',
    "Mother's Life Story": 'motherdaughter momstories familystories journalprompts lifestories',
    "Grandmother's Story": 'grandmother grandmastories familystories journalprompts familyrecipes',
    'Self-Discovery': 'selfdiscovery journalprompts selfreflection knowyourself journaling',
    "Women's Empowerment": 'womenempowerment journalprompts confidence womensupportingwomen journaling',
    'Couples Journal': 'couplesjournal relationshipquestions datenightideas journalprompts couplegoals',
    'Gratitude Journal': 'gratitudejournal gratitude journalprompts dailygratitude journaling',
    'Personal Growth': 'personalgrowth journalprompts selfreflection smallsteps journaling',
    'Grief & Remembrance': 'grief griefjournal remembrance griefsupport journaling',
    'Money Mindset': 'moneymindset moneyjournal journalprompts moneystory journaling',
    '90-Day Transformation': '90daychallenge habitbuilding journalprompts smallhabits journaling',
    'Self-Love Journal': 'selflove selflovejournal journalprompts selfcompassion journaling',
    'Reading Journal': 'readingjournal bookjournal bookstagram journalprompts readinglife',
    'Pregnancy Memory': 'pregnancyjournal pregnancymemories journalprompts momtobe memorykeeping',
}
BANNED = r'gumroad|amazon|link in bio|\$|\bbuy (it|now)|our (book|journal)|burgundy|hand.?painted|—|–'


def load():
    posts = []
    for f in sorted(glob.glob(os.path.join(HERE, 'posts', '*.txt'))):
        for raw in open(f, encoding='utf8'):
            t = raw.strip()
            if not t:
                continue
            c = [x.strip() for x in t[1:].split(' | ')]
            if t[0] == '@':
                posts.append(dict(date=c[0], topic=c[1], artist=int(c[2]) - 1, pages=[(c[3], f'{c[1].lower()}, 5 prompts', c[4])]))
            elif t[0] in '-=':
                assert len(c) == 3, t
                posts[-1]['pages'].append(tuple(c))
            elif t[0] == '>':
                posts[-1]['caption'] = [x.strip() for x in t[1:].split(' // ')]
    return posts


def caption(p):
    return '\n\n'.join(p['caption'] + [f"Digital art inspired by {masters.ARTISTS[p['artist']][0]}.",
                                       ' '.join('#' + t for t in TAGS[p['topic']].split())]) + '\n'


def check(posts):
    bad = []
    seen = Counter()
    for p in posts:
        d = p['date']
        if len(p['pages']) != 7 or p['topic'] not in TAGS or len(p.get('caption', [])) != 3:
            bad.append((d, 'shape', len(p['pages']), p['topic'], len(p.get('caption', []))))
        for a, b, m in p['pages']:
            seen[a.lower()] += 1
            if len(a) > 58 or len(b) > 40 or m not in MOTIFS or m in ('phone', 'moon'):
                bad.append((d, len(a), len(b), m, a))
        if re.search(BANNED, caption(p) + str(p['pages']), re.I):
            bad.append((d, 'banned words'))
        ms = [{'path': 'hills'}.get(m, m) for *_, m in p['pages']]
        if any(x == y for x, y in zip(ms, ms[1:])):
            bad.append((d, 'same picture twice in a row', ms))
    dates = [p['date'] for p in posts]
    want = [str(START + dt.timedelta(k)) for k in range(len(posts))]
    bad += [('date', a, b) for a, b in zip(dates, want) if a != b]
    bad += [('repeated', k) for k, v in seen.items() if v > 1]
    last = {}
    for k, p in enumerate(posts):
        if p['artist'] in last and k - last[p['artist']] < 12:
            bad.append((p['date'], 'artist too soon', masters.ARTISTS[p['artist']][0]))
        last[p['artist']] = k
    print(len(posts), 'posts', dict(Counter(p['topic'] for p in posts)))
    print('artists', sorted(Counter(p['artist'] + 1 for p in posts).items()))
    for b in bad:
        print('PROBLEM', b)
    return not bad


def names(p):
    d = dt.date.fromisoformat(p['date'])
    w = (d - START).days // 7
    a, b = START + dt.timedelta(w * 7), min(START + dt.timedelta(w * 7 + 6), START + dt.timedelta(DAYS - 1))
    week = f'week-{w + 1:02d}_{a:%d-%b}_to_{b:%d-%b}'
    slug = lambda s: re.sub(r'[^A-Za-z0-9]+', '-', s.replace("'", '').replace('é', 'e').replace('ü', 'u').replace('ū', 'u').replace('ō', 'o')).strip('-')
    return week, f"{p['date']}_{slug(p['topic'])}_{slug(masters.ARTISTS[p['artist']][0])}"


def page(a):
    p, n, out = a
    t, note, m = p['pages'][n]
    f = os.path.join(out, f'slide_{n + 1}.jpg')
    masters.slide(p['artist'], t, note, f, m, n + 1, len(p['pages']))
    Image.open(f).save(f, quality=88, optimize=True)


def overview(a):
    """One picture per post: date, topic, all slides and the caption."""
    p, out, dest = a
    font = lambda n, s: ImageFont.truetype(styles.F(n), s)
    W, H = 1700, 1330
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    day = dt.date.fromisoformat(p['date'])
    navy = (28, 40, 70)
    d.text((24, 14), f'{day:%A}, {day.day} {day:%B %Y}', font=font('jost-bold', 54), fill=navy)
    d.text((24, 82), f"{p['topic']}   |   inspired by {masters.ARTISTS[p['artist']][0]}", font=font('jost-regular', 34), fill=navy)
    w, h = 400, 500
    for n in range(7):
        s = Image.open(os.path.join(out, f'slide_{n + 1}.jpg')).resize((w, h), Image.LANCZOS)
        im.paste(s, (24 + n % 4 * (w + 18), 144 + n // 4 * (h + 18)))
    x, y, f = 24 + 3 * (w + 18), 144 + h + 18, font('jost-regular', 23)
    d.text((x, y), 'Caption', font=font('jost-bold', 26), fill=navy)
    y += 40
    for para in caption(p).strip().split('\n\n'):
        cur = ''
        for word in para.split() + ['\0']:
            if word == '\0' or d.textlength(cur + ' ' + word, font=f) > w:
                d.text((x, y), cur, font=f, fill=(60, 66, 84))
                y += 30
                cur = word
            else:
                cur = (cur + ' ' + word).strip()
        y += 13
    im.crop((0, 0, W, max(H - 130, y + 10))).save(dest, quality=88, optimize=True)


if __name__ == '__main__':
    posts = load()
    ok = check(posts)
    if len(sys.argv) > 2:
        a = dt.date.fromisoformat(sys.argv[1])
        todo = [p for p in posts if a <= dt.date.fromisoformat(p['date']) < a + dt.timedelta(int(sys.argv[2]))]
        jobs, views = [], []
        for p in todo:
            week, name = names(p)
            out = os.path.join(HERE, 'out', week, name)
            os.makedirs(out, exist_ok=True)
            open(os.path.join(out, 'caption.txt'), 'w', encoding='utf8').write(caption(p))
            art = masters.ARTISTS[p['artist']][0]
            alt = [f'Slide {k + 1}. Digital art inspired by {art}. Text: "{t}" and "{n}".' for k, (t, n, m) in enumerate(p['pages'])]
            open(os.path.join(out, 'alt_text.json'), 'w', encoding='utf8').write(json.dumps(alt, indent=1, ensure_ascii=False))
            jobs += [(p, n, out) for n in range(7)]
            views.append((p, out, out + '.jpg'))
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(page, jobs))
            list(ex.map(overview, views))
    sys.exit(0 if ok else 1)
