"""Loader for the 3-month journaling plan (21 Dec 2026 to 20 Mar 2027).

Each file in ../weeks/ holds days in this plain-text format:

    # 2026-12-21 | theme note
    C P | kicker | Title | subtitle | caption hook line      (carousel; kind P=prompts, H=how-to, F=fill-in)
    prompt or tip :: short note                               (6 lines)
    R | hook card | sub line | caption hook line              (Reel)
    prompt                                                    (4 lines)
    T threads text (use \\n for a line break)                 (5 per day)

A day has 3 carousels, 2 Reels and 5 Threads posts. Captions, closing slides, calls to
action and hashtags are assembled here from rotating pools so no two posts read the same.
"""
import os, re, json, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(HERE)
WEEKS = os.path.join(PLAN, 'weeks')

# Slots in IST (Buffer account timezone) for New York day D. Order of post types per day.
SLOT_TIMES = [('19:00', 0, 'C'), ('19:30', 0, 'T'), ('22:30', 0, 'R'), ('23:30', 0, 'T'),
              ('02:00', 1, 'C'), ('03:00', 1, 'T'), ('04:00', 1, 'R'), ('05:30', 1, 'C'),
              ('07:00', 1, 'T'), ('08:30', 1, 'T')]

CHANNELS = {'instagram': '6b0d06468541f09ecbf091c8', 'threads': '6b0d0a248541f09ecbf0f107',
            'pinterest': '6b27763c01be4a856c830caa'}

# Hashtag pool. Every post gets 3 or 4, rotated so neighbouring posts never repeat the same set.
CORE = ['#journaling', '#journalingprompts', '#journalprompts', '#journal']
EXTRA = {
    'P': ['#selfreflection', '#journalinspiration', '#journalingcommunity', '#journalideas',
          '#dailyjournal', '#mindfuljournaling', '#reflectionquestions', '#journalwithme'],
    'H': ['#journalingforbeginners', '#journaltips', '#journalingroutine', '#journalinspiration',
          '#journalwithme', '#journalideas', '#dailyjournal', '#journalcommunity'],
    'F': ['#journalwithme', '#selfreflection', '#journalingcommunity', '#gratitudejournal',
          '#dailyjournal', '#journalpage', '#mindfuljournaling', '#journalinspiration'],
    'R': ['#journalingprompts', '#selfreflection', '#journalwithme', '#slowliving',
          '#mindfuljournaling', '#journalinspo', '#journalingcommunity', '#cozyjournaling'],
}
SEASON_TAGS = [('2026-12-21', '2026-12-25', '#christmasjournal'), ('2026-12-26', '2027-01-10', '#newyearjournal'),
               ('2027-01-11', '2027-01-31', '#journalinghabit'), ('2027-02-01', '2027-02-28', '#selflovejournal'),
               ('2027-03-01', '2027-03-20', '#springjournal')]

CTA_C = ["Save this for tonight, and send it to someone who journals.",
         "Save it for the next time you open your journal. Which one are you starting with?",
         "Bookmark this for a quiet evening. Tell me which one got you.",
         "Save this and come back to one prompt a night.",
         "Send this to the friend who always has a notebook in her bag.",
         "Save it for Sunday. Which one would you answer first?",
         "Keep this for the nights you don't know what to write.",
         "Screenshot it, then pick just one. That's enough for today.",
         "Save this for your next five quiet minutes.",
         "Share it with someone who'd love a slower evening.",
         "Save this. Answer one in the comments if you feel brave.",
         "Keep it for later, and tell me which one surprised you."]
CTA_H = ["Save this for when you're ready to start.",
         "Send it to someone who keeps buying journals and never starting them.",
         "Save this and try the first one tonight.",
         "Keep this for the next time you fall off. No guilt needed.",
         "Bookmark it. Which one do you already do?",
         "Share it with a friend who wants to journal this year."]
CTA_F = ["Screenshot it and fill it in tonight.",
         "Copy these into your journal, or write on a screenshot.",
         "Save this page and fill in one line a day.",
         "Fill it in tonight, then send it to someone you'd compare answers with.",
         "Save it and fill it in with your morning coffee.",
         "Screenshot, fill in, keep. That's the whole method."]
CTA_R = ["Save this for tonight.", "Save this for your next quiet ten minutes.",
         "Send this to someone who needs a slower evening.", "Save it and answer one before bed.",
         "Keep this for the next time your head is loud.", "Share it with a friend who journals.",
         "Save this and come back when you need it.", "Pick one. Write three lines. Done."]
END_C = [("Save this for tonight.", "Send it to someone who journals."),
         ("One prompt is enough.", "Come back for the next one tomorrow."),
         ("Which one got you?", "Tell me in the comments."),
         ("Keep this somewhere safe.", "Your future self will want to read it."),
         ("Pick one. Write three lines.", "That counts as journaling."),
         ("Save it for a quiet night.", "Share it with someone who needs one.")]
END_H = [("Save this for when you start.", "Small pages, kept often."),
         ("Try one tonight.", "Tell me which one you're keeping."),
         ("Your journal doesn't need to be pretty.", "It just needs you."),
         ("Missed a day?", "Write today's date and keep going.")]
END_F = [("Screenshot it.", "Fill it in tonight."), ("Fill it in, then keep it.", "Read it again in a month."),
         ("Your answers stay yours.", "Share the page, not the words, if you like.")]
REEL_CLOSE = [("Save this for tonight.", "Send it to someone who journals."),
              ("Pick one.", "Three lines is plenty."),
              ("Write it down.", "Then let it go for the night."),
              ("Save it for later.", "Your journal will wait for you."),
              ("Which one are you answering?", "Tell me below.")]
PEN = {'P': ['my answer:', 'write it here:', 'tonight:', 'just for me:', 'honestly:'],
       'H': ['try it here:', 'my version:', 'sketch it here:'],
       'F': ['fill it in:', 'my answer:', 'write it here:']}
BOARD = {'P': 'journal prompts', 'H': 'journaling', 'F': 'journal prompts'}
EMOJI = ['📖', '✨', '🤍', '🕯️', '🌿', '☕', '✍️', '🌙']


def _h(s):
    return int(hashlib.md5(s.encode()).hexdigest(), 16)


def _pick(pool, key):
    return pool[_h(key) % len(pool)]


def _tags(kind, key, date):
    extra = EXTRA[kind]; n = _h(key)
    tags = [CORE[n % len(CORE)]]
    for i in range(2):
        t = extra[(n // 7 + i * 3) % len(extra)]
        if t not in tags: tags.append(t)
    for a, b, t in SEASON_TAGS:
        if a <= date <= b and n % 2 == 0: tags.append(t)
    return ' '.join(tags[:4])


def parse_all():
    days = {}
    for fn in sorted(os.listdir(WEEKS)):
        if not fn.endswith('.txt'): continue
        cur = None; blk = None
        for raw in open(os.path.join(WEEKS, fn), encoding='utf-8'):
            ln = raw.rstrip('\n').strip()
            if not ln: continue
            if ln.startswith('# '):
                date, _, theme = ln[2:].partition('|')
                cur = dict(date=date.strip(), theme=theme.strip(), C=[], R=[], T=[]); days[cur['date']] = cur; blk = None
            elif ln.startswith('C '):
                p = [x.strip() for x in ln[2:].split('|')]
                blk = dict(kind=p[0], kicker=p[1], title=p[2], sub=p[3], hook=p[4], items=[]); cur['C'].append(blk)
            elif ln.startswith('R |'):
                p = [x.strip() for x in ln[3:].split('|')]
                blk = dict(hook_card=p[0], sub=p[1], hook=p[2], items=[]); cur['R'].append(blk)
            elif ln.startswith('T '):
                cur['T'].append(ln[2:].strip().replace('\\n', '\n')); blk = None
            else:
                if blk is None: raise ValueError(f'{fn}: stray line {ln!r}')
                if '::' in ln:
                    a, b = ln.split('::', 1); blk['items'].append((a.strip(), b.strip()))
                else:
                    blk['items'].append((ln, ''))
    return days


def build_day(d):
    """Return the 10 posts (and pins) for one New York day, captions assembled."""
    date = d['date']; posts = []; ci = ri = ti = 0
    from datetime import date as D, timedelta
    y, m, dd = map(int, date.split('-')); base = D(y, m, dd)
    for hhmm, off, typ in SLOT_TIMES:
        day = (base + timedelta(days=off)).isoformat(); slot = f'{day}T{hhmm}:00+05:30'
        if typ == 'C':
            c = d['C'][ci]; key = f'{date}-car{ci}'; k = c['kind']; ci += 1
            emo = _pick(EMOJI, key + 'e')
            numbered = _h(key) % 3 != 0 and k != 'F'
            lines = [(f'{i + 1}. ' if numbered else '') + t + ('...' if k == 'F' and not t.endswith(('?', '.', ':')) else '')
                     for i, (t, _) in enumerate(c['items'])]
            cta = _pick({'P': CTA_C, 'H': CTA_H, 'F': CTA_F}[k], key + 'c')
            end = _pick({'P': END_C, 'H': END_H, 'F': END_F}[k], key + 'x')
            cap = f"{c['hook']} {emo}\n\n" + '\n'.join(lines) + f"\n\n{cta}\n\n{_tags(k, key, date)}"
            posts.append(dict(slot=slot, key=f'car{"ABC"[ci - 1]}', channel='instagram', type='carousel',
                              kind=k, kicker=c['kicker'], title=c['title'], sub=c['sub'], items=c['items'],
                              pen=_pick(PEN[k], key + 'p'), end=end, caption=cap,
                              pin=dict(board=BOARD[k], title=c['title'][:100],
                                       description=(c['hook'] + ' ' + ' '.join(t for t, _ in c['items'][:2]) +
                                                    ' Save this pin for your next journaling session.')[:480])))
        elif typ == 'R':
            r = d['R'][ri]; key = f'{date}-reel{ri}'; ri += 1
            cap = f"{r['hook']} {_pick(EMOJI, key + 'e')}\n\n" + '\n'.join(t for t, _ in r['items']) + \
                  f"\n\n{_pick(CTA_R, key + 'c')}\n\n{_tags('R', key, date)}"
            posts.append(dict(slot=slot, key=f'reel{"AB"[ri - 1]}', channel='instagram', type='reel',
                              hook_card=r['hook_card'], sub=r['sub'], items=[t for t, _ in r['items']],
                              close=_pick(REEL_CLOSE, key + 'x'), caption=cap))
        else:
            posts.append(dict(slot=slot, key=f'thr{"ABCDE"[ti]}', channel='threads', type='threads_text',
                              caption=d['T'][ti])); ti += 1
    return posts


def validate(days):
    errs = []; seen = {}
    for date, d in sorted(days.items()):
        if len(d['C']) != 3 or len(d['R']) != 2 or len(d['T']) != 5:
            errs.append(f"{date}: {len(d['C'])}C {len(d['R'])}R {len(d['T'])}T")
        for c in d['C']:
            if len(c['items']) < 5: errs.append(f"{date}: carousel '{c['title']}' has {len(c['items'])} items")
        for r in d['R']:
            if len(r['items']) != 4: errs.append(f"{date}: reel '{r['hook_card']}' has {len(r['items'])} items")
        for t in d['T']:
            k = t[:60].lower()
            if k in seen: errs.append(f'{date}: Threads duplicate of {seen[k]}: {t[:50]}')
            seen[k] = date
            if len(t) > 500: errs.append(f'{date}: Threads post over 500 chars')
        for c in d['C']:
            k = c['hook'][:60].lower()
            if k in seen: errs.append(f'{date}: caption hook duplicate of {seen[k]}')
            seen[k] = date
    banned = re.compile(r'family stor|surname|last name|gumroad|amazon|link in (the )?bio|\$\d|burgundy|grandparent|family tree', re.I)
    for date, d in days.items():
        blob = json.dumps(d, ensure_ascii=False)
        for m in banned.finditer(blob): errs.append(f'{date}: banned phrase {m.group(0)!r}')
    return errs


if __name__ == '__main__':
    days = parse_all(); errs = validate(days)
    print(len(days), 'days', min(days) if days else '', '->', max(days) if days else '')
    print('\n'.join(errs) if errs else 'all checks passed')
    raise SystemExit(1 if errs else 0)
