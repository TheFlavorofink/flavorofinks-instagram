"""Three sample carousels, each in the manner of one historical artist. Run: python3 build.py [name]"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '3-month-plan', 'tools'))
import masters  # noqa: E402

SETS = {
    'van-gogh': (0, [
        ('5 journal prompts for a quiet night', 'swipe, pick one, write', 'desk'),
        ('What was the brightest part of today?', 'even if it lasted a minute', 'lamp'),
        ('What can I put down until morning?', 'name it, then leave it here', 'candle'),
        ('Who made today a little lighter?', 'and what did they do?', 'cup'),
        ('What did today teach me about myself?', 'one honest line is enough', 'mirror'),
        ('How do I want tomorrow to feel?', 'choose one word', 'window'),
        ('Pick one and write three lines', 'save this for tonight', 'book')]),
    'klimt': (2, [
        ('5 prompts for the golden parts of your year', 'swipe before the year ends', 'desk'),
        ('Which day would I live again?', 'write where you were', 'calendar'),
        ('What did I finally say yes to?', 'big or very small', 'door'),
        ('What grew because I was patient?', 'look for the slow things', 'plant'),
        ('Which small habit was worth it?', 'the one you almost skipped', 'cup'),
        ('What do I want to carry into next year?', 'pick one thing only', 'heart'),
        ('Write one golden moment down', 'save this for New Year\'s Eve', 'book')]),
    'hokusai': (3, [
        ('5 prompts for when life comes in waves', 'swipe slowly', 'desk'),
        ('What feels bigger than it really is?', 'describe its real size', 'boat'),
        ('What can I let pass today?', 'not everything needs an answer', 'bird'),
        ('What keeps me steady?', 'a person, a place, a habit', 'house'),
        ('Where can I rest for ten minutes?', 'then go there', 'cup'),
        ('What did the last hard week teach me?', 'keep the lesson, not the weight', 'tree'),
        ('Breathe, then write one line', 'save this for a heavy day', 'book')]),
}


def one(a):
    name, i, n, t, note, m, total = a
    out = os.path.join(HERE, name)
    os.makedirs(out, exist_ok=True)
    masters.slide(i, t, note, os.path.join(out, f'slide_{n}.jpg'), m, n, total)


if __name__ == '__main__':
    jobs = []
    for name, (i, pages) in SETS.items():
        if len(sys.argv) < 2 or name in sys.argv[1:]:
            jobs += [(name, i, n + 1, *pg, len(pages)) for n, pg in enumerate(pages)]
            artist = masters.ARTISTS[i][0]
            os.makedirs(os.path.join(HERE, name), exist_ok=True)
            alts = [f'Slide {n + 1}. Digital art inspired by {artist}. Text: "{t}" and "{note}".' for n, (t, note, m) in enumerate(pages)]
            json.dump(alts, open(os.path.join(HERE, name, 'alt_text.json'), 'w'), indent=1, ensure_ascii=False)
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(one, jobs))
