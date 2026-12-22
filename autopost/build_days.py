#!/usr/bin/env python3
"""Turn the finished 90-day package into one folder per date, ready for autopost.py.

    python3 autopost/build_days.py PACKAGE_DIR MEDIA_OUT

PACKAGE_DIR  output of campaign/upgrade-90/people/ (the version with drawn people)
MEDIA_OUT    gets DATE/slide-N.jpg, DATE/reel.mp4, DATE/story-N.jpg; push it to the branch post-media

The words and times go to autopost/days/DATE/. Existing words are overwritten, so run it only to start over.
"""
import csv, glob, os, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
THREADS_TIMES = '07:00, 19:30, 23:30'
REEL_TIME = '22:30'                                       # chosen 22 Dec 2026; overrides the calendar


def section(text, title):
    m = re.search(r'\*\*%s\*\*[^\n]*\n+(.*?)(?=\n\*\*|\Z)' % re.escape(title), text, re.S)
    return m[1].strip()


def ist(cell):
    h, m, half = re.search(r'\((\d+):(\d+) (AM|PM) IST\)', cell).groups()
    return f'{int(h) % 12 + (12 if half == "PM" else 0):02d}:{m}'


def cover_seconds(srt):
    """Just before the first line ends: the hook is complete and the drawing is fully coloured."""
    h, m, s = re.search(r'--> (\d+):(\d+):([\d,]+)', open(srt).read()).groups()
    return round(int(h) * 3600 + int(m) * 60 + float(s.replace(',', '.')) - 0.15, 2)


def jpg(job):
    src, dst = job
    Image.open(src).convert('RGB').save(dst, quality=92, subsampling=0)


def main(package, media):
    rows = {r['Date']: r for r in csv.DictReader(open(f'{package}/Content-Calendar/calendar.csv', encoding='utf-8-sig'))}
    jobs = []
    for d in sorted(glob.glob(f'{package}/20*/Week*/TFOI_Day*')):
        date = re.search(r'\d{4}-\d\d-\d\d', os.path.basename(d))[0]
        one = lambda pat: glob.glob(f'{d}/{pat}')[0]
        out, med = f'{HERE}/days/{date}', f'{media}/{date}'
        os.makedirs(out, exist_ok=True); os.makedirs(med, exist_ok=True)

        def put(name, text):
            with open(f'{out}/{name}', 'w', encoding='utf-8') as f: f.write(text.strip() + '\n')
        put('carousel.txt', open(one('*_Caption.txt'), encoding='utf-8').read())
        put('reel.txt', open(one('*_Reel.md'), encoding='utf-8').read().split('## Reel caption to paste')[1])
        alt = open(one('*_Caption.md'), encoding='utf-8').read().split('## Alt text')[1]
        put('alt-text.txt', '\n'.join(re.findall(r'^\d+\. (.+)$', alt, re.M)))
        t = open(one('*_Threads.md'), encoding='utf-8').read()
        put('threads.txt', f"=== post 1\n{section(t, 'Main post')}\n--- reply\n{section(t, 'Follow-up reply')}\n"
                           f"=== post 2\n{section(t, 'Conversation starter')}\n=== post 3\n{section(t, 'Reflective question')}")
        r = rows[date]
        put('times.txt', f"carousel: {ist(r['Carousel time to test'])}\nreel: {REEL_TIME}\n"
                         f"threads: {THREADS_TIMES}\nreel cover second: {cover_seconds(one('Reel/*.srt'))}")
        for i, p in enumerate(sorted(glob.glob(f'{d}/Carousel/*.png')), 1): jobs.append((p, f'{med}/slide-{i}.jpg'))
        for i, p in enumerate(sorted(glob.glob(f'{d}/Story/*.png')), 1): jobs.append((p, f'{med}/story-{i}.jpg'))
        shutil.copyfile(one('Reel/*.mp4'), f'{med}/reel.mp4')
    with ThreadPoolExecutor(4) as ex: list(ex.map(jpg, jobs))
    print(len(glob.glob(f'{HERE}/days/*')), 'days,', len(jobs), 'pictures')


if __name__ == '__main__':
    main(*sys.argv[1:3])
