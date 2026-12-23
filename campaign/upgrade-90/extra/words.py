"""The 5 extra posts a day (2 carousels, 1 Reel, 2 Threads texts), 24 December 2026 to 21 March 2027.

    python3 words.py          checks the words and writes them to autopost/days/DATE/ and words.json
    python3 words.py list     only shows what was chosen

The words come from campaign/3-month-plan/weeks/ (journaling only). For each day it takes the pieces that suit
readers everywhere: nothing tied to a northern winter or spring, and no made-up first-person stories.
On 23 Dec 2026 the opening lines of 32 Reels in words.json and all caption endings in autopost/days were changed by hand.
Running this file again would undo that.
fixes.txt replaces single lines. extra-day/ holds rewritten seasonal days and 21 March, which the older plan did not cover.
"""
import datetime as dt, glob, hashlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..'); DAYS = ROOT + '/autopost/days'
sys.path.insert(0, ROOT + '/campaign/3-month-plan/tools')
import plan
FIRST, LAST = dt.date(2026, 12, 24), dt.date(2027, 3, 21)
TIMES = {'carousel 2': '06:00', 'carousel 3': '13:00', 'reel 2': '03:30'}; THREADS = '07:00, 19:30, 23:30, 05:30, 09:00'
SEASON = re.compile(r'\b(winter|spring|summer|autumn|snow\w*|frost\w*|equinox|clocks?( change)?|lighter evenings?|hibernat\w*|gr[ae]y (february|january|day)|cold (nights?|days?|months?)|dark (december|january|evenings?)|warmer)\b', re.I)
ME = re.compile(r"\b(I'm|I've|I'd|I'll|I|my|mine|me)\b", re.I)
h = lambda s: int(hashlib.md5(s.encode()).hexdigest(), 16)

def told(t):
    """A statement about ourselves outside the numbered questions and quotes."""
    t = re.sub(r'"[^"]*"', '', t); t = '\n'.join(l for l in t.split('\n') if not re.match(r'\d\.', l))
    return bool(ME.search(t))

def fixes():
    F = {}
    if os.path.exists(HERE + '/fixes.txt'):
        for l in open(HERE + '/fixes.txt', encoding='utf-8'):
            if ' => ' in l and l[0] != '#': a, b = l.rstrip('\n').split(' => '); F[a.strip()] = b.strip()
    return F

def source():
    F = fixes(); used = set(); days = plan.parse_all()
    plan.WEEKS = HERE + '/extra-day'
    for date, new in plan.parse_all().items():             # a day may replace only some of its pieces
        old = days.setdefault(date, new); kinds = {c['kind'] for c in new['C']}
        old['C'] = new['C'] + [c for c in old['C'] if c['kind'] not in kinds]; old['R'] = new['R'] or old['R']; old['T'] = old['T'][:4] + new['T'] if len(new['T']) == 1 else new['T'] or old['T']
    def f(s):
        if s in F: used.add(s); return F[s]
        return s
    for d in days.values():
        for b in d['C'] + d['R']:
            for k in ('kicker', 'title', 'sub', 'hook', 'hook_card'):
                if k in b: b[k] = f(b[k])
            b['items'] = [(f(a), f(c)) for a, c in b['items']]
        d['T'] = [f(t.replace('\n', '\\n')).replace('\\n', '\n') for t in d['T']]
    if set(F) - used: print('fixes that match nothing:', set(F) - used)
    return days

def blob(b): return ' '.join([b.get(k, '') for k in ('kicker', 'title', 'sub', 'hook', 'hook_card')] + [x for i in b['items'] for x in i])
def pick(d, i):
    s = lambda b: len(SEASON.findall(blob(b)))
    C = {c['kind']: c for c in d['C']}; want = ['H', 'PF'[i % 2], 'FP'[i % 2]]
    cs = sorted(want, key=lambda k: (s(C[k]) > 0, want.index(k)))[:2]
    r = sorted(d['R'], key=lambda b: (s(b), d['R'].index(b) != i % len(d['R'])))[0]
    if len(d['T']) == 2: return [C[k] for k in cs], r, d['T']
    tips = sorted((0, 3), key=lambda k: (bool(SEASON.search(d['T'][k])) or told(d['T'][k]), k != 3 * (i % 2)))
    rest = sorted((4, 1, 2), key=lambda k: (bool(SEASON.search(d['T'][k])) or told(d['T'][k]), k != 4))
    return [C[k] for k in cs], r, [d['T'][tips[0]], d['T'][rest[0]]]

# One broad tag, one for the kind of post, one for the community, one for the topic, then the brand. Never the same set twice in a row.
KIND = dict(P=['#JournalPrompts', '#JournalingPrompts'], H=['#JournalingForBeginners', '#JournalingTips', '#JournalingIdeas'], F=['#JournalPrompts', '#GuidedJournal'], R=['#JournalPrompts', '#JournalingPrompts'])
WIDE = ['#JournalInspiration', '#JournalingCommunity', '#JournalWithMe', '#JournalIdeas', '#DailyJournal']
TOPIC = [('christmas|holiday', '#ChristmasJournal'), ('new year|2026|2027|resolution|intention|word of the year', '#NewYearJournal'), ('gratitude|grateful|appreciat|thank', '#GratitudeJournal'), ('valentine|self-love|love me|love myself|best friend|kindness|kinder', '#SelfLove'),
         ('sleep|bed|wind down|night|evening', '#NightRoutine'), ('morning', '#MorningRoutine'), ('habit|routine|ritual|streak', '#HealthyHabits'), ('anxi|worry|overthink|racing|heavy|stress|calm|hard day|feelings|emotion', '#MentalWellness'),
         ('goal|plan|month|week|sunday', '#PlanWithMe'), ('rest|slow|cozy|gentle', '#SlowLiving'), ('mindful|now|notice|present', '#Mindfulness'), ('creativ|play|dream|vision', '#CreativeJournaling'), ('', '#SelfReflection')]
def tags(kind, text, n):
    topic = next(t for r, t in TOPIC if re.search(r, text, re.I))
    out = ['#Journaling', KIND[kind][n % len(KIND[kind])], WIDE[n % 5], topic, '#TheFlavorOfInks']
    return ' '.join(dict.fromkeys(out))

END = dict(P=[('Save this for a quiet evening.', 'One prompt is enough.'), ('Pick one. Write three lines.', 'That counts as journaling.'), ('Send this to a friend who journals.', 'Compare answers later.'), ('Which one would you answer first?', 'Tell us in the comments.'), ('Keep this for a blank page day.', 'Come back to one at a time.')],
           H=[('Save this for when you start.', 'Small pages, kept often.'), ('Try the first one today.', 'Leave the rest for later.'), ('Send this to a friend with an empty journal.', 'You could start together.'), ("Your journal doesn't need to be pretty.", 'It only needs you.')],
           F=[('Copy these lines into your journal.', 'Fill in what you can.'), ('Save this page.', 'Read your answers again in a month.'), ('Fill in one line now.', 'The rest can wait.')])
ASK = dict(P=['Which one would you answer first?', 'Which one would you rather skip?', 'Which one stayed with you?'], H=['Which step would you try first?', 'What helps you keep going?', 'Do you write in the morning or at night?'], F=['Which line was hardest to finish?', 'What would your first line say?'])
DO = dict(P=['Save this for a quiet evening.', 'Send it to a friend who journals.', 'Pick one and write three lines.', "Keep it for a day when you don't know what to write."], H=['Save this for when you sit down to write.', 'Send it to someone who keeps buying journals and never starts them.', 'Try the first step today.'], F=['Copy the lines into any notebook.', 'Save this page and fill in one line a day.', 'Screenshot it and write on top.'])
RDO = ['Save this for tonight.', 'Send this to a friend who needs a slower evening.', 'Pick one and write three lines.', 'Pause on the one you would rather skip. Start there.', 'Save it and answer one before bed.']
stop = lambda s: s if s[-1:] in '.?!…' else s + '.'
def caption(c, n):
    k = c['kind']; T = [a for a, _ in c['items']]; hook = c['hook']; ask, do = ASK[k][n % len(ASK[k])], DO[k][n % len(DO[k])]
    dots = lambda t: t if t.endswith(('?', '.', '!')) else t.rstrip(':') + ('...' if k == 'F' else '.')
    body = [stop(c['sub']) + '\n\n' + '\n'.join(f'{i}. {dots(t)}' for i, t in enumerate(T, 1)) + '\n\n' + do, 
            stop(c['sub']) + '\n\n' + f'The first one: {dots(T[0])}\n\nThe other {len(T) - 1} are on the slides. ' + do, 
            stop(c['sub']) + '\n\n' + '\n'.join('· ' + dots(t) for t in T) + '\n\n' + ask][n % 3]
    return stop(hook) + '\n\n' + body + '\n\n' + tags(k, c['title'] + ' ' + (c['kicker'] if k != 'F' else ''), n)
def reelcap(r, n):
    T = [a for a, _ in r['items']]; do = RDO[n % len(RDO)]
    if sum(t.endswith('?') for t in T) < 2: return stop(r['hook']) + '\n\n' + '\n'.join(T) + '\n\n' + ('Save this and try it tonight.', 'Send this to a friend who would try it with you.')[n % 2] + '\n\n' + tags('R', r['hook_card'] + ' ' + r['hook'], n + 2)
    return stop(r['hook']) + '\n\n' + ['\n'.join(T) + '\n\n' + do, do + '\n\n' + ASK['P'][n % 3]][n % 2] + '\n\n' + tags('R', r['hook_card'] + ' ' + r['hook'], n + 2)

def build():
    S, out = source(), {}
    for i in range((LAST - FIRST).days + 1):
        # The early slots (India time) are still the evening before in Europe and America, so they use the day before.
        day = FIRST + dt.timedelta(days=i); date, eve = str(day), str(day - dt.timedelta(days=1))
        (c2, _), r, th = pick(S[eve], i); c3 = pick(S[date], i + 1)[0][1]; cs = [c2, c3]; D = out[date] = dict(carousels=[], threads=th)
        for j, c in enumerate(cs):
            n = i * 2 + j; e = END[c['kind']][n % len(END[c['kind']])]
            D['carousels'].append(dict(kind=c['kind'], cat=c['kicker'], hook=c['title'], sub=c['sub'], items=c['items'], end=e, caption=caption(c, n)))
        D['reel'] = dict(cat=S[eve]['theme'], lines=[r['hook_card'], r['sub']] + [a for a, _ in r['items']], caption=reelcap(r, i))
    return out

def check(W):
    bad = []; seen = {}; new = ' '.join(open(f, encoding='utf-8').read().lower() for f in glob.glob(DAYS + '/*/threads.txt') if '=== post 4' not in f)
    for d, x in W.items():
        for c in x['carousels']:
            t = c['hook'] + c['sub'] + str(c['items']) + c['caption']
            m = re.match(r'(\d+)\b', c['hook'])
            if m and int(m[1]) != len(c['items']) and int(m[1]) < 11: bad.append((d, 'number', c['hook'], len(c['items'])))
            if len(c['items']) > 8: bad.append((d, 'too many slides', c['hook']))
            if SEASON.search(t): bad.append((d, 'season', c['kind'], c['hook'], sorted({q[0] for q in SEASON.findall(t)}), [a for i in c['items'] for a in i if SEASON.search(a)]))
        t = ' / '.join(x['reel']['lines']) + x['reel']['caption']
        if SEASON.search(t): bad.append((d, 'season reel', t))
        for q in x['threads']:
            if SEASON.search(q): bad.append((d, 'season threads', q))
            if told(q): bad.append((d, 'about us', q))
        for t in [c['hook'] for c in x['carousels']] + [x['reel']['lines'][0]] + x['threads'] + [c['caption'] for c in x['carousels']] + [x['reel']['caption']]:
            if t.lower()[:80] in seen: bad.append((d, 'twice', t[:80], seen[t.lower()[:80]]))
            seen[t.lower()[:80]] = d
        for t in [c['caption'] for c in x['carousels']] + [x['reel']['caption']]:
            if len(re.findall(r'#\w', t)) != 5: bad.append((d, 'tags', t[-120:]))
    return bad

def slides_alt(c):
    T = [' '.join(filter(None, (stop(a) if b else a, b))) for a, b in c['items']]
    if c['kind'] != 'F': return T
    return ['Lines to fill in: ' + ' '.join(T[i:i + 2]) for i in range(0, len(T), 2)] + ['The whole page to copy: ' + ', '.join(a for a, _ in c['items']) + '.']

def write(W):
    for d, x in W.items():
        o = f'{DAYS}/{d}'; put = lambda n, t: open(f'{o}/{n}', 'w', encoding='utf-8').write(t.strip() + '\n')
        for j, c in enumerate(x['carousels'], 2):
            put(f'carousel-{j}.txt', c['caption']); L = [f"Cover: \"{c['hook']}\" with a watercolour drawing of a person"] + slides_alt(c) + [' '.join(c['end'])]
            put(f'alt-text-{j}.txt', '\n'.join(L))
        put('reel-2.txt', x['reel']['caption'])
        t = open(o + '/threads.txt', encoding='utf-8').read().split('=== post 4')[0].strip()
        put('threads.txt', t + ''.join(f'\n=== post {k}\n{q}' for k, q in enumerate(x['threads'], 4)))
    json.dump(W, open(HERE + '/words.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    W = build(); bad = check(W)
    for b in bad: print(*b)
    print(len(W), 'days,', len(bad), 'problems')
    if sys.argv[1:] != ['list'] and not bad: write(W); print('written')
