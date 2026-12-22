"""python3 audit.py   Turns records/audit_scores.txt (hand-given scores) into the audit of the 90 earlier posts."""
import csv, os, statistics as S
import content, render
ROOT = render.ROOT; D = content.load()
STY = {}
for x in "Dürer 6.5,6,7,5.5; Mucha 6.5,6.5,7,6; Atkins 7.5,7.5,7,6; Beardsley 7,6,7,7; Monet 4.5,4,3,4; Matisse 6,4,6,7; Lautrec 5.5,3.5,5,6; Klint 5.5,4,3.5,4; Turner 5.5,5,3.5,4.5; Vermeer 4.5,5,7,6; Gauguin 4.5,3,5,6; Klee 5,4,4,4.5; Mondrian 6,4,7,7.5; Rembrandt 6,6,7,6; Delaunay 5,3,6,6; Munch 5,3.5,4.5,6; Schiele 5.5,4.5,4.5,5.5; Marc 4.5,3,6,5; Seurat 5,4.5,6.5,6; Klimt 6,5.5,6.5,6; Gris 5.5,4.5,6.5,6; Hokusai 7,7,7,7; Malevich 5.5,3.5,7,7.5; Redon 4.5,4,3,3.5; Cézanne 5,4.5,6,5; Sesshū 7,7,6.5,6.5; Hiroshige 6.5,6.5,6.5,5.5; Gogh 6.5,5,4.5,6; Kandinsky 5,3.5,6,5.5; Morris 7.5,7.5,7,6.5".split(';'):
    k, v = x.strip().split(' '); STY[k] = [float(q) for q in v.split(',')]
NAMES = ['Content originality', 'Visual quality', 'Brand consistency', 'Typography', 'Mobile readability', 'Emotional connection', 'Hook strength', 'Educational value', 'Prompt quality', 'Shareability', 'Save potential', 'Growth potential', 'Audience relevance', 'Product connection']
band = lambda s: 'Excellent' if s >= 9 else 'Strong' if s >= 8 else 'Good but needs improvement' if s >= 7 else 'Average' if s >= 6 else 'Weak' if s >= 5 else 'Major redesign needed'
old = list(csv.DictReader(open(ROOT + '/../artist-plan/schedule.csv', encoding='utf-8-sig')))
caps = {}
import glob, re
for f in sorted(glob.glob(ROOT + '/../artist-plan/posts/*.txt')):
    for b in re.split(r'(?m)^@ ', open(f, encoding='utf8').read())[1:]: caps[b[:10]] = re.search(r'(?m)^> (.*)$', b)[1].replace(' // ', ' ')
R = []
for l in open(ROOT + '/records/audit_scores.txt', encoding='utf8'):
    if l[0] == '#': continue
    a, good, weak = l.strip().split('|', 1)[0], *l.strip().split('|')[2:4]; q = [float(x) for x in l.split('|')[1].split()]
    n = int(a); o = old[n - 1]; art = o['inspired_by'] or ''; key = next((k for k in STY if k in art), None)
    if not key: raise SystemExit(f'{n} {o}')
    v, b, t, m = STY[key]; org, emo, hook, edu, pr, sh, sa, gr, aud, prod = q
    sc = [org, v, b, t, m, emo, hook, edu, pr, sh, sa, gr, aud, prod]; ov = round(S.mean(sc[:-1]) * .93 + prod * .07, 1)
    dec = 'Replace' if o['topic'] == 'Family Legacy' else 'Revise'; d = D[n]
    better = (f"New topic: {d['cat']}. " if dec == 'Replace' or d['cat'].split()[0][:5] not in o['topic'] else '') + f"New hook: \"{d['hook']}\" Format: {content.FORMATS[d['fmt']].lower()}, {len(d['slides'])+1} slides."
    R.append([n, o['date'], o['topic'], art, o['title'], caps[o['date']], *sc, ov, band(ov), dec, good, weak, better])
H = ['Day', 'Date', 'Category', 'Style', 'Hook on the cover', 'Caption', *NAMES, 'Overall', 'Band', 'Decision', 'Strength', 'Weakness', 'Improvement made']
csv.writer(open(ROOT + '/records/audit_90_old_posts.csv', 'w', newline='', encoding='utf-8-sig')).writerows([H] + R)
O = H.index('Overall'); srt = sorted(R, key=lambda r: -r[O]); avg = {k: S.mean(r[6 + i] for r in R) for i, k in enumerate(NAMES)}
import collections
bands = collections.Counter(r[O + 1] for r in R)
tab = lambda rs: '| Day | Old hook | Category | Score | Why |\n|---|---|---|---|---|\n'
md = f"""# Audit of the 90 earlier carousels

How it was done: the slide text and caption of all 90 posts were read in full. The design was judged once for each of the 30 art styles, because posts in the same style share the same look. The design scores are therefore per style, and the writing scores are per post. The scores are Claude's own editorial judgement. None of these posts was published, so there are no audience results behind them.

Every old post had the same build: 7 slides, one cover, five prompts and one closing slide, saved as JPG.

## The result

- Average score: **{S.mean(r[O] for r in R):.1f} out of 10**
- {', '.join(f'{v} posts: {k}' for k, v in bands.most_common())}
- Keep as they are: 0. Revise: {sum(r[O+2]=='Revise' for r in R)}. Replace: {sum(r[O+2]=='Replace' for r in R)} (Family Legacy, which you asked to drop).

| Quality | Average |
|---|---|
""" + '\n'.join(f'| {k} | {v:.1f} |' for k, v in sorted(avg.items(), key=lambda x: -x[1])) + """

## What was good

The writing. The prompts are specific, kind and easy to answer. The best of them were kept or moved to the cover of the new posts.

## What held the posts back

1. **Hooks.** 76 of the 90 start with the number 5, as in "5 questions" or "5 prompts". They say what the post is, and give no reason to stop.
2. **One structure 90 times.** Followers would stop swiping after a few.
3. **30 styles and about 20 fonts.** Each looked different, so nothing said "The Flavor of Inks".
4. **Small icons and thin handwriting.** Hard to read on a phone, and closer to clip art than art.
5. **No path to your journals,** no Stories and no Reels attached.

## Top 10

| Day | Old hook | Category | Score | Why it is strong |
|---|---|---|---|---|
""" + '\n'.join(f'| {r[0]} | {r[4]} | {r[2]} | {r[O]} | {r[O+3]} |' for r in srt[:10]) + """

## Bottom 10

| Day | Old hook | Category | Score | What is wrong |
|---|---|---|---|---|
""" + '\n'.join(f'| {r[0]} | {r[4]} | {r[2]} | {r[O]} | {r[O+4]} |' for r in srt[-10:]) + """

## All 90

The full sheet with all 15 scores, the old captions and the change made is `audit_90_old_posts.csv`.

| Day | Date | Category | Old hook | Score | Decision | Strength | Weakness | What changed |
|---|---|---|---|---|---|---|---|---|
""" + '\n'.join(f'| {r[0]} | {r[1]} | {r[2]} | {r[4]} | {r[O]} | {r[O+2]} | {r[O+3]} | {r[O+4]} | {r[O+5]} |' for r in R)
os.makedirs(ROOT + '/docs', exist_ok=True); open(ROOT + '/docs/02-Content-Audit.md', 'w', encoding='utf8').write(md + '\n')
if __name__ == '__main__': print(bands, round(S.mean(r[O] for r in R), 2), [r[0] for r in srt[:10]], [r[0] for r in srt[-10:]])
