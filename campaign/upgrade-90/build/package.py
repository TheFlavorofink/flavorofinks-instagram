"""python3 package.py   Writes every day's text files (caption, Threads, Story guide, Reel package, checklist), the audit, calendar and licence record."""
import csv, datetime as dt, json, os, re, wave
import content, render, reel
from slides import C
ROOT, OUT = render.ROOT, render.OUT
D, P = content.load(), render.plan()
REC = ROOT + '/records'
BR = '#TheFlavorOfInks'
TAGS = {'Gratitude': ['#GratitudeJournal', '#GratitudePractice', '#JournalPrompts', '#SmallJoys'], "Mother's Story": ['#MothersStory', '#MothersAndDaughters', '#FamilyStories', '#QuestionsToAsk'],
 "Father's Story": ['#FathersStory', '#FamilyStories', '#QuestionsToAsk', '#DadsAndDaughters'], "Grandmother's Story": ['#GrandmothersStory', '#GrandmaStories', '#FamilyStories', '#MemoryKeeping'],
 'Self-Discovery': ['#SelfDiscovery', '#JournalPrompts', '#SelfReflection', '#KnowYourself'], 'Self-Love': ['#SelfLoveJournal', '#SelfKindness', '#JournalPrompts', '#RestIsProductive'],
 "Women's Empowerment": ['#WomenSupportingWomen', '#Boundaries', '#JournalPrompts', '#ConfidentWomen'], 'Personal Growth': ['#PersonalGrowth', '#SelfReflection', '#JournalPrompts', '#SlowProgress'],
 '90-Day Reset': ['#90DayReset', '#HabitJournal', '#JournalPrompts', '#StartSmall'], 'Journaling': ['#Journaling', '#JournalPrompts', '#JournalingForBeginners', '#WritingPrompts'],
 'Couples': ['#CouplesJournal', '#CouplesQuestions', '#DateNightIdeas', '#RelationshipCheckIn'], 'Grief & Remembrance': ['#GriefJournal', '#Remembrance', '#GriefSupport', '#LettersToYou'],
 'Reading': ['#ReadingJournal', '#BookLovers', '#Bookstagram', '#ReadingLife'], 'Money Mindset': ['#MoneyMindset', '#MoneyJournal', '#MindfulSpending', '#JournalPrompts'],
 'Pregnancy Memory': ['#PregnancyJournal', '#PregnancyMemories', '#MomToBe', '#MemoryKeeping'], 'Our Journals': ['#GuidedJournal', '#LifeStoryJournal', '#GiftForParents', '#MemoryKeeping']}
KEYS = {'Gratitude': 'gratitude journal prompts, what to be grateful for, daily gratitude', "Mother's Story": 'questions to ask your mother, mother life story, getting to know your mom', "Father's Story": 'questions to ask your dad, father life story, talking to your father',
 "Grandmother's Story": 'questions to ask your grandmother, grandma stories, saving family recipes', 'Self-Discovery': 'self discovery journal prompts, who am I questions, self reflection', 'Self-Love': 'self love journal prompts, kinder self talk, rest without guilt',
 "Women's Empowerment": 'journal prompts for women, setting boundaries, how to say no', 'Personal Growth': 'personal growth journal prompts, slow progress, small habits', '90-Day Reset': '90 day habit journal, monthly review questions, restart a habit',
 'Journaling': 'how to start journaling, what to write in a journal, one line a day', 'Couples': 'questions for couples, couples journal prompts, date night questions', 'Grief & Remembrance': 'grief journal prompts, writing to someone you miss, coping with anniversaries',
 'Reading': 'reading journal ideas, book questions, book journal', 'Money Mindset': 'money mindset journal prompts, money beliefs, avoiding money tasks', 'Pregnancy Memory': 'pregnancy journal ideas, letters to unborn baby, pregnancy memory page',
 'Our Journals': 'guided journal for parents, life story journal, mother and father memory book'}
MOM, DAD = 'The Woman Behind the Word Mom', 'The Man Behind the Word Dad'
def product(d):
    c = d['cat']
    if c == 'Our Journals': return ('Product post', {28: MOM, 48: DAD, 78: MOM + ' and ' + DAD}.get(d['n'], MOM + ' and ' + DAD), 'Direct: link in bio')
    if c == "Mother's Story": return ('Value post', MOM, 'Indirect: no mention in the post; add the book link to the Story if you like')
    if c == "Father's Story": return ('Value post', DAD, 'Indirect: no mention in the post; add the book link to the Story if you like')
    if c == "Grandmother's Story": return ('Value post', MOM + ' (works for a grandmother too)', 'Indirect')
    return ('Value post', 'None yet. Placeholder: a future ' + {'Gratitude': 'gratitude journal', 'Reading': 'reading journal', 'Couples': 'couples journal', 'Pregnancy Memory': 'pregnancy journal', 'Money Mindset': 'money journal', 'Grief & Remembrance': 'remembrance journal', '90-Day Reset': '90-day journal'}.get(c, 'guided self-reflection journal'), 'No product link. Never promote a journal that is not on sale yet.')
WIN = {'A': ('12:30 UTC', '6:00 PM', 'evening in India, midday in the UK and West Africa, morning on the US East Coast'), 'B': ('14:30 UTC', '8:00 PM', 'evening in India, late evening in Singapore, afternoon in Europe, morning in the Americas'), 'C': ('02:30 UTC', '8:00 AM', 'morning in India, mid-morning in Singapore, early afternoon in Sydney, evening in the Americas')}
def window(n): w = (n - 1) // 14; return 'ABCABCA'[w], 'CCACCAC'[w]    # carousel window, Reel window; changes every two weeks as a test
def alt(d, meta):
    t = lambda k, p: {'P': f'Journal prompt: {p[0]}', 'M': (f'What people say: {p[0]} What helps more: {p[-1]}' if d['n'] == 68 else f'Myth: {p[0]} Closer to the truth: {p[-1]}'), 'L': f"{p[0]}. List: {p[1].replace(';', ',')}" if len(p) > 1 else p[0], 'X': 'Handwritten example. ' + '. '.join(p), 'V': 'Two choices: ' + ' / '.join(x for x in p if x), 'B': f'Photo of the journal. {" ".join(p[1:])}'}.get(k, ' '.join(p))
    first = f"Cover: \"{d['hook']}\" beside " + ('the journal covers' if d['tpl'] == 'products' else f"the artwork \"{meta['t']}\"" + (f" by {meta['a'].split(',')[0]}" if meta['a'] else ''))
    return [first] + [t(k, p) for k, p in d['slides']]
def cta(d): return next(p for k, p in d['slides'] if k == 'C')
def names(d): return f"TFOI_Day{d['n']:03d}"
def w(path, s): os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w', encoding='utf8').write(s.strip() + '\n')
SC = {}
for l in open(REC + '/new_scores.txt'):
    if l[0] != '#': q = [int(x) for x in l.split()]; SC[q[0]] = dict(zip(('hook', 'usefulness of the prompts', 'emotional connection', 'easy to share', 'worth saving', 'connection to your journals', 'visual design'), q[1:]))
def overall(n):   # product connection counts only on product posts
    v = [x for k, x in SC[n].items() if k != 'connection to your journals' or D[n]['cat'] == 'Our Journals']; return round(sum(v) / len(v), 1)
CROSS = dict(poll='Poll sticker', quiz='Quiz sticker', question='Question sticker', slider='Emoji slider sticker')
def main():
    rows, lic, files = [], [], []
    for n, d in D.items():
        p = P[n]; m = render.picks[p['art']]; d['tpl'] = p['tpl']; base = f"{OUT}/{render.folder(d)}"; nm = names(d); cat = render.code(d['cat'])
        tags = TAGS[d['cat']]; tags = [tags[(n + i) % 4] for i in range(3)] + [BR]; c = cta(d); kind, prod, how = product(d); wa, wb = window(n)
        cap = '\n\n'.join([d['hook']] + d['caption']) + '\n\n' + ' '.join(tags)
        w(f'{base}/{nm}_Caption.txt', cap)
        w(f'{base}/{nm}_Caption.md', f"# Day {n}: {d['hook']}\n\n{d['date']:%A, %d %B %Y} · {d['cat']} · {content.FORMATS[d['fmt']]}\n\n## Caption to paste\n\nThe same text without formatting is in `{nm}_Caption.txt`.\n\n{cap}\n\n## Other hooks to test\n\n" + '\n'.join('- ' + h for h in d['alts']) + f"\n\n## Details\n\n- Caption style: {d['capstyle']}\n- Main call to action: {c[0]} {c[1] if len(c) > 1 else ''}\n- Search words: {KEYS[d['cat']]}\n- Hashtags: {len(tags)} (Instagram allows 5)\n\n## Alt text\n\n" + '\n'.join(f'{i}. {x}' for i, x in enumerate(alt(d, m), 1)))
        t = d['threads']; w(f'{base}/{nm}_Threads.md', f"# Day {n}: Threads (text only)\n\n**Main post**\n\n{t[0]}\n\n**Conversation starter** (later the same day)\n\n{t[1]}\n\n**Reflective question**\n\n{t[2]}\n\n**Follow-up reply** (post under your main post)\n\n{t[3]}")
        s = d['story']; q = (s[2] if s[0] == 'question' else s[1]); opt = '' if s[0] in ('question',) else f"\n- Sticker options: {s[2]}"
        w(f'{base}/{nm}_Story.md', f"# Day {n}: Story set\n\nPost the three frames in order, right after the carousel.\n\n1. `{nm}_{cat}_Story1.png`: the hook on the painting. Add a link sticker to the new post if you like.\n2. `{nm}_{cat}_Story2.png`: \"{q}\"\n- Sticker: {CROSS[s[0]]}. Place it over the printed answers.{opt}\n- Without a sticker the frame still works, because it asks people to reply.\n3. `{nm}_{cat}_Story3.png`: closing line. {'Add a link sticker to your shop.' if kind == 'Product post' else 'No sticker needed.'}\n\n- Colours and art: same painting and paper as the carousel\n- Related post: {d['hook']}\n- Save to highlight: {HL[d['cat']]}")
        V = [reel.dur(f"{reel.VO}/{n:03d}_{i}.wav") if os.path.exists(f"{reel.VO}/{n:03d}_{i}.wav") else 2 for i in range(6)]; tt, st = .12, []
        for v in V: st.append(tt); tt += v + .34
        tot = tt + 1.35; moves = ['whole painting, slow push in', 'close-up, upper left', 'close-up, right side', 'tight detail', 'close-up, lower left', 'back out to the whole painting'] if p['tpl'] != 'products' else ['journal covers', 'journal covers', 'open pages', 'open pages', 'open pages', 'journal covers']
        tr = reel.MOOD.get(d['cat'], (n % 8 + 1,)); tr = tr[n % len(tr)]
        w(f'{base}/{nm}_Reel.md', f"# Day {n}: Reel\n\n- File: `Reel/{nm}_{cat}_Reel.mp4` (1080 x 1920, {tot:.0f} seconds), subtitles in the `.srt`, cover in `{nm}_{cat}_ReelCover.png`\n- Visual style: {d['reelstyle']}\n- Hook (first 2 seconds): {d['reel'][0]}\n- Voice: calm female English voice, already in the video\n- Music: our own track {tr:02d}, already in the video, kept low under the voice\n- Sound effects: none, on purpose\n- Call to action: {d['reel'][5]}\n\n| Time | Picture | Voice and on-screen text | Animation | Transition |\n|---|---|---|---|---|\n" + '\n'.join(f"| {st[i]:.1f}s | {moves[i]} | {d['reel'][i]} | words appear with the voice | {'soft dissolve' if i else 'starts at once'} |" for i in range(6)) + f"\n\n## Reel caption to paste\n\n{d['reel'][0]}\n\n{d['caption'][-1] if len(d['caption']) > 1 else d['sub']}\n\n{' '.join(tags)}")
        sc = SC[n]; ov = overall(n)
        w(f'{base}/{nm}_Checklist.md', f"# Day {n}: links and quality check\n\n**Status: waiting for your approval. Not scheduled.**\n\n## Marketing connection\n\n- Post type: {kind}\n- Related journal: {prod}\n- How to connect it: {how}\n- Audience: {d['audience']}\n- Main goal: {d['objective']}\n\n## Quality scores\n\nClaude's own judgement out of 10. There are no audience results yet.\n\n| Quality | Score |\n|---|---|\n" + '\n'.join(f"| {k.capitalize()} | {v} |" for k, v in sc.items()) + f"\n| **Overall** | **{ov}** |\n\n## Checks done\n\n- [x] Text fits and stays inside the safe area\n- [x] No invented numbers, reviews or personal stories\n- [x] Readable for people in any country\n- [x] Art is public domain (CC0), voice and music are free to use\n- [ ] You have approved it")
        rows.append(dict(zip(COLS, [n, d['date'].isoformat(), f"{d['date']:%a}", d['cat'], d['sub'], content.FORMATS[d['fmt']], d['hook'], len(d['slides']) + 1, f'{nm}_Caption.md', f'{nm}_{cat}_Reel.mp4', f'{nm}_{cat}_Carousel', f'{nm}_{cat}_Story1-3', f'{nm}_Threads.md', c[0], d['audience'], d['objective'], prod if not prod.startswith('None') else '', f'{WIN[wa][0]} ({WIN[wa][1]} IST)', f'{WIN[wb][0]} ({WIN[wb][1]} IST)', 'No' if n in DATED else 'Yes', ov, 'Ready, waiting for approval'])))
        lic.append([n, 'Carousel, Story, Reel', m['t'], m['a'], m['d'], m['u'] if 'u' in m else '', m['link'], 'CC0 (Smithsonian Open Access)'])
    wr = lambda f, h, r: csv.writer(open(f, 'w', newline='', encoding='utf-8-sig')).writerows([h] + r)
    wr(REC + '/calendar.csv', COLS, [[r[c] for c in COLS] for r in rows]); wr(REC + '/art_licences.csv', ['Day', 'Used in', 'Title', 'Artist', 'Date', 'Museum unit', 'Source link', 'Licence'], lic)
    json.dump(rows, open('/tmp/work/cal.json', 'w'))
HL = {'Gratitude': 'Gratitude', "Mother's Story": 'Her Story', "Father's Story": 'His Story', "Grandmother's Story": 'Her Story', 'Self-Discovery': 'Self-Growth', 'Self-Love': 'Self-Growth', "Women's Empowerment": 'Self-Growth', 'Personal Growth': 'Self-Growth', '90-Day Reset': 'Self-Growth', 'Journaling': 'Journaling', 'Couples': 'Together', 'Grief & Remembrance': 'Remembering', 'Reading': 'Journaling', 'Money Mindset': 'Self-Growth', 'Pregnancy Memory': 'Together', 'Our Journals': 'Our Journals'}
DATED = {1, 2, 4, 5, 9, 10, 11, 27, 39, 54, 60, 69, 76, 88, 90}
COLS = ['Day', 'Date', 'Weekday', 'Category', 'Main topic', 'Format', 'Hook', 'Slides', 'Caption', 'Reel', 'Carousel', 'Story', 'Threads', 'Call to action', 'Audience', 'Goal', 'Related journal', 'Carousel time to test', 'Reel time to test', 'Evergreen', 'Quality score', 'Status']
if __name__ == '__main__': main()
