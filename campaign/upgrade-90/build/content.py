"""Reads content/days_*.txt into one record per day. Format is explained in content/README.md."""
import glob, os, re, datetime as dt
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START = dt.date(2026, 12, 23)
FORMATS = dict(A='Emotional storytelling', B='Educational', C='Interview questions', D='Self-discovery',
               E='Myth and reality', F='Product storytelling', G='Interactive')

def load():
    days = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'content', 'days_*.txt'))):
        for block in re.split(r'(?m)^# ', open(f, encoding='utf8').read())[1:]:
            lines = [l for l in block.strip().split('\n') if l.strip()]
            n, cat, fmt, style, scene, aud, obj = [x.strip() for x in lines[0].split('|')]
            d = dict(n=int(n), cat=cat, fmt=fmt, scene=scene, audience=aud, objective=obj, alts=[], slides=[])
            d['date'] = START + dt.timedelta(days=int(n) - 1)
            for l in lines[1:]:
                key, _, val = l.partition(' ')
                p = [x.strip() for x in val.split('|')]
                if key == 'H:': d['hook'] = val.strip()
                elif key == 'h:': d['alts'].append(val.strip())
                elif key == '~': d['sub'] = val.strip()
                elif key in ('T:', 'P:', 'M:', 'V:', 'Q:', 'L:', 'X:', 'B:', 'C:'): d['slides'].append((key[0], p))
                elif key == 'cap:': d['capstyle'] = p[0]; d['caption'] = [x.strip() for x in p[1].split('//')]
                elif key == 'st:': d['story'] = p
                elif key == 'th:': d['threads'] = p
                elif key == 'rl:': d['reelstyle'] = p[0]; d['reel'] = [x.strip() for x in p[1].split(' / ')]
                else: raise SystemExit(f'day {n}: cannot read line: {l[:60]}')
            days[d['n']] = d
    return days
