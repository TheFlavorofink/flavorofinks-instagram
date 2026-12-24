#!/usr/bin/env python3
"""Fills Buffer from the dated folders in this repository. Runs on GitHub, without Claude.

    python3 autopost/autopost.py practice    look at everything, send nothing
    python3 autopost/autopost.py run         fill Buffer, but only if SWITCH.txt says ON

Each run reads what Buffer already holds, then adds the carousels, Reels and Threads texts of the next few
days (settings.json: days_ahead) at the times in days/DATE/times.txt. A post is skipped when posted.json
or Buffer itself already has it, so nothing goes out twice. Only the Python standard library is needed.
The Buffer key comes from the environment variable BUFFER_API_KEY (a GitHub secret) and is never printed.
"""
import base64, datetime as dt, io, json, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request, zipfile
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
API = os.environ.get('BUFFER_API_URL', 'https://api.buffer.com')
UPLOADS = os.environ.get('BUFFER_UPLOADS_URL', 'https://uploads.buffer.com')
KEY = os.environ.get('BUFFER_API_KEY', '').strip()
WAIT = float(os.environ.get('AUTOPOST_WAIT', '1'))      # tests set 0 so that retries do not pause
LEAD = dt.timedelta(minutes=20)                          # never schedule closer than this to now
UTC = dt.timezone.utc


class Problem(Exception):
    """One post could not be scheduled. The next run tries it again."""


class Stop(Exception):
    """Nothing can be scheduled at all, for example because the key is wrong."""


# ---------- files ----------

def path(*parts):
    return os.path.join(HERE, *parts)


def read(*parts):
    with open(path(*parts), encoding='utf-8') as f:
        return f.read().strip()


def write(name, text):
    with open(path(name), 'w', encoding='utf-8') as f:
        f.write(text)


def fingerprint(text):
    return re.sub(r'\W+', ' ', text).strip().lower()[:80]


def threads_posts(text):
    """[[post, reply, ...], ...] from threads.txt."""
    posts = [p for p in re.split(r'^=== .*$', text, flags=re.M) if p.strip()]
    return [[t.strip() for t in re.split(r'^--- .*$', p, flags=re.M) if t.strip()] for p in posts]


def numbers(kind, times):
    """[1, 2, 3] when times.txt has the lines "carousel:", "carousel 2:" and "carousel 3:". A day without the line has no such post."""
    return ([1] if kind in times else []) + sorted(int(k.split()[1]) for k in times if re.fullmatch(kind + r' \d+', k))


def load_day(date, cfg):
    """All posts of one date, sorted by time. Raises Problem when a file is missing or breaks a limit."""
    try:
        times = dict(re.findall(r'^([\w ]+?): *(.+?) *$', read('days', date, 'times.txt'), re.M))
        zone = ZoneInfo(cfg['timezone'])
        at = lambda hm: dt.datetime.combine(dt.date.fromisoformat(date), dt.time.fromisoformat(hm.strip()), zone).astimezone(UTC)
        posts = []
        if not any(k in times for k in ('carousel', 'reel', 'threads')): raise Problem(f'{date}: times.txt has no posting times')
        if cfg['post_carousel']:
            for n in numbers('carousel', times):                   # 1 is carousel.txt with slide-1.jpg, 2 is carousel-2.txt with c2-slide-1.jpg
                more, pictures = ('', 'slide') if n == 1 else (f'-{n}', f'c{n}-slide')
                alts = read('days', date, f'alt-text{more}.txt').splitlines()
                posts.append({'key': f'carousel{more}', 'kind': 'carousel', 'channel': 'instagram', 'at': at(times[f'carousel{more}'.replace('-', ' ')]), 'alts': alts,
                              'text': read('days', date, f'carousel{more}.txt'), 'files': [f'{pictures}-{i + 1}.jpg' for i in range(len(alts))]})
        if cfg['post_reel']:
            for n in numbers('reel', times):
                more = '' if n == 1 else f'-{n}'; name = f'reel{more}'.replace('-', ' ')
                posts.append({'key': f'reel{more}', 'kind': 'reel', 'channel': 'instagram', 'at': at(times[name]), 'files': [f'reel{more}.mp4'],
                              'cover_ms': int(float(times[f'{name} cover second']) * 1000), 'text': read('days', date, f'reel{more}.txt')})
        if cfg['post_threads'] and 'threads' in times:
            texts, slots = threads_posts(read('days', date, 'threads.txt')), times['threads'].split(',')
            if len(slots) < len(texts): raise Problem(f'{date}: threads.txt has {len(texts)} posts but times.txt has {len(slots)} times')
            posts += [{'key': f'threads-{i + 1}', 'kind': 'threads', 'channel': 'threads', 'at': at(slots[i]), 'files': [], 'text': t[0], 'chain': t}
                      for i, t in enumerate(texts)]
    except (OSError, KeyError, ValueError) as e:
        raise Problem(f'{date}: cannot read the day folder ({type(e).__name__}: {e})')
    for p in posts:
        where = f"{date} {p['key']}"
        if not p['text']: raise Problem(f'{where}: the text is empty')
        if p['channel'] == 'instagram':
            if len(p['text']) > 2200: raise Problem(f'{where}: the caption is longer than 2,200 characters')
            if len(re.findall(r'#\w+', p['text'])) > 5: raise Problem(f'{where}: more than 5 hashtags')
            if len(p['files']) > 10: raise Problem(f'{where}: more than 10 slides')
        elif any(len(t) > 500 for t in p['chain']): raise Problem(f'{where}: a Threads text is longer than 500 characters')
    return sorted(posts, key=lambda p: p['at'])


# ---------- Buffer ----------

class E(str):
    """A GraphQL enum value (written without quotes)."""


def lit(v):
    if isinstance(v, E): return str(v)
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (int, float)): return json.dumps(v)
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return '[' + ', '.join(map(lit, v)) + ']'
    return '{' + ', '.join(f'{k}: {lit(x)}' for k, x in v.items()) + '}'


def http(url, data=None, headers=None, method='POST', repeat=True):
    """(status, body). Waits and repeats when Buffer says "too many requests", and after server or
    network errors only if `repeat`, because repeating a create could post twice."""
    for attempt in range(4):
        last = attempt == 3
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data, headers or {}, method=method), timeout=180) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            body = e.read()
            if last or not (e.code == 429 or (repeat and e.code >= 500)): return e.code, body
            wait = int(e.headers.get('Retry-After') or 5 * 3 ** attempt)
            if wait > 180: return e.code, body
        except OSError as e:
            if last or not repeat: raise Problem(f'no answer from {url.split("/")[2]}: {e}')
            wait = 5 * 3 ** attempt
        time.sleep(wait * WAIT)


def headers(**extra):
    return {'Authorization': 'Bearer ' + KEY, **{k.replace('_', '-'): v for k, v in extra.items()}}


def gql(query, repeat=True):
    status, body = http(API, json.dumps({'query': query}).encode(), headers(Content_Type='application/json'), repeat=repeat)
    if status in (401, 403): raise Stop('Buffer refused the key. It may be wrong or expired. Make a new key in Buffer and save it in GitHub again.')
    try: out = json.loads(body)
    except ValueError: raise Problem(f'Buffer answered HTTP {status}')
    if out.get('errors') or not out.get('data'):
        raise Problem('Buffer said: ' + ('; '.join(e.get('message', '?') for e in out.get('errors') or []) or f'HTTP {status}'))
    return out['data']


def buffer_channels(cfg):
    """Stops when the key cannot see the organisation or a needed channel is disconnected."""
    org = cfg['buffer_organization_id']
    got = {c['id']: c for c in gql('query { channels(input: {organizationId: %s}) { id isDisconnected } }' % lit(org))['channels']}
    for name in ('instagram', 'threads'):
        c = got.get(cfg[f'{name}_channel_id'])
        if not c: raise Stop(f'This Buffer key cannot see your {name.title()} channel.')
        if c['isDisconnected']: raise Stop(f'{name.title()} is disconnected in Buffer. Open Buffer and reconnect it.')


def buffer_posts(cfg, statuses, most=300):
    """Newest first. Every status is asked for by name, so drafts are never counted."""
    found, after = [], ''
    while len(found) < most:
        d = gql('query { posts(first: 100%s, input: {organizationId: %s, sort: [{field: dueAt, direction: desc}], '
                'filter: {status: %s, channelIds: %s}}) { pageInfo { hasNextPage endCursor } '
                'edges { node { id status text dueAt channelId error { message } } } } }'
                % (after, lit(cfg['buffer_organization_id']), lit([E(s) for s in statuses]),
                   lit([cfg['instagram_channel_id'], cfg['threads_channel_id']])))['posts']
        found += [e['node'] for e in d['edges'] or []]
        if not d['pageInfo']['hasNextPage']: break
        after = ', after: ' + lit(d['pageInfo']['endCursor'])
    return found


def check_fields():
    """Read only: asks Buffer whether it still offers every field that create() fills in."""
    def fields(name):
        kind = '{ name ofType { name ofType { name ofType { name } } } }'
        t = gql('query { __type(name: %s) { inputFields { name type %s } } }' % (lit(name), kind))['__type']
        def base(x): return x['name'] or base(x['ofType'])
        return {f['name']: base(f['type']) for f in (t or {}).get('inputFields') or []}
    top = fields('CreatePostInput')
    if not top: return 'Buffer does not list its fields, so they were not compared.'
    meta, asset = fields(top.get('metadata', '')), fields(top.get('assets', ''))
    image, video = fields(asset.get('image', '')), fields(asset.get('video', ''))
    need = [(top, 'text channelId schedulingType mode dueAt assets metadata'), (fields(meta.get('instagram', '')), 'type shouldShareToFeed'),
            (fields(meta.get('threads', '')), 'type thread'), (image, 'id metadata'), (fields(image.get('metadata', '')), 'altText'),
            (video, 'id metadata'), (fields(video.get('metadata', '')), 'thumbnailOffset')]
    missing = [n for have, names in need for n in names.split() if n not in have]
    if missing: raise Problem('Buffer no longer offers these fields: ' + ', '.join(missing))
    return 'Buffer offers every field the robot uses.'


def media_url(cfg, date, name):
    return f"{cfg['media_url']}/{date}/{name}"


def upload(cfg, date, name):
    """Asks Buffer to fetch the file from GitHub. If that fails, sends the file itself."""
    url, org, filename = media_url(cfg, date, name), cfg['buffer_organization_id'], f'{date}-{name}'
    status, body = http(UPLOADS + '/uploads/url', json.dumps({'url': url, 'metadata': {'filename': filename, 'organizationId': org}}).encode(),
                        headers(Content_Type='application/json', Prefer='wait=60'))
    if status in (401, 403) and b'scope' in body.lower(): raise Stop('The Buffer key may not upload files. Make a new key with every permission ticked.')
    if status not in (200, 201, 202):
        got, data = http(url, method='GET')
        if got != 200: raise Problem(f'{filename} is missing on GitHub (HTTP {got})')
        b64 = lambda s: base64.b64encode(s.encode()).decode()
        status, body = http(UPLOADS + '/uploads', data, headers(
            Tus_Resumable='1.0.0', Content_Type='application/offset+octet-stream', Upload_Length=str(len(data)),
            Upload_Metadata=f'filename {b64(filename)},organizationId {b64(org)}'))
        if status not in (200, 201): raise Problem(f'Buffer did not accept {filename} (HTTP {status})')
    asset = json.loads(body); asset = asset.get('asset', asset)
    return asset['id'], asset.get('status', 'ready') == 'ready'


def upload_all(cfg, date, names):
    done = [upload(cfg, date, n) for n in names]
    waiting, pause = {i for i, ready in done if not ready}, 5
    for _ in range(8):
        if not waiting: break
        time.sleep(pause * WAIT); pause = min(pause * 2, 60)
        d = gql('query { assets(input: {organizationId: %s, ids: %s}) { edges { node { id status } } } }'
                % (lit(cfg['buffer_organization_id']), lit(sorted(waiting))))
        for e in d['assets']['edges']:
            if e['node']['status'] == 'failed': raise Problem(f'Buffer could not process a file of {date}')
            if e['node']['status'] == 'ready': waiting.discard(e['node']['id'])
    if waiting: raise Problem(f'Buffer is still processing the files of {date}')
    return [i for i, _ in done]


def create(cfg, post, assets):
    inp = {'text': post['text'], 'channelId': cfg[f"{post['channel']}_channel_id"], 'schedulingType': E('automatic'),
           'mode': E('customScheduled'), 'dueAt': post['at'].strftime('%Y-%m-%dT%H:%M:%S.000Z')}
    if post['kind'] == 'carousel':
        inp['assets'] = [{'image': {'id': a, 'metadata': {'altText': alt}}} for a, alt in zip(assets, post['alts'])]
        inp['metadata'] = {'instagram': {'type': E('post'), 'shouldShareToFeed': True}}
    elif post['kind'] == 'reel':
        inp['assets'] = [{'video': {'id': assets[0], 'metadata': {'thumbnailOffset': post['cover_ms']}}}]
        inp['metadata'] = {'instagram': {'type': E('reel'), 'shouldShareToFeed': True}}
    else:
        inp['metadata'] = {'threads': {'type': E('post')}}
        if len(post['chain']) > 1: inp['metadata']['threads']['thread'] = [{'text': t} for t in post['chain']]
    r = gql('mutation { createPost(input: %s) { ... on PostActionSuccess { post { id } } ... on MutationError { message } } }'
            % lit(inp), repeat=False)['createPost']
    if not r.get('post'): raise Problem('Buffer said: ' + (r.get('message') or 'no reason given'))
    return r['post']['id']


# ---------- videos from packs ----------

def git(*words, cwd=HERE, **more):
    r = subprocess.run(['git', *words], cwd=cwd, capture_output=True, text=True, **more)
    if r.returncode: raise Problem(f'git {next(w for w in words if w[0] != "-" and "=" not in w)} did not work: {r.stderr.strip()[-200:]}')
    return r.stdout.strip()


def bring_home(report):
    """Puts the videos named in videos.json on the branch post-media, once.

    videos.json: {"moved": {"2027-04-01/reel.mp4": "blob id"},                                  videos GitHub already has, for a new date
                  "packs": {"address of a zip": {"001.mp4": ["2027-01-01/reel-2.mp4", "blob id"]}}}    videos still in a pack
    The blob id is git's fingerprint of a video. It shows whether GitHub already has exactly this video in this place,
    and whether a copy from a pack is undamaged."""
    if not os.path.exists(path('videos.json')): return
    plan = json.loads(read('videos.json'))
    top = git('rev-parse', '--show-toplevel', cwd=HERE)                 # git shows and takes paths from the top folder of the repository
    run = lambda *words, **more: git(*words, cwd=top, **more)
    steps = [('', {b: (p, b) for p, b in plan.get('moved', {}).items()})] + list(plan.get('packs', {}).items())
    for url, files in steps:
        name = url.rsplit('/', 1)[-1] or 'the earlier Reels'
        run('fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', 'post-media')
        tip = run('rev-parse', 'FETCH_HEAD')
        have = {l.split('\t', 1)[1]: l.split()[2] for l in run('ls-tree', '-r', tip).splitlines()}
        missing = {v: (place, blob) for v, (place, blob) in files.items() if have.get(place) != blob}
        if not missing: continue
        with tempfile.TemporaryDirectory() as tmp:
            index, one = dict(os.environ, GIT_INDEX_FILE=os.path.join(tmp, 'index')), os.path.join(tmp, 'v.mp4')
            run('read-tree', tip, env=index)
            if url:
                status, data = http(url, method='GET')
                if status != 200: raise Problem(f'the video pack {name} could not be opened (HTTP {status})')
                pack = zipfile.ZipFile(io.BytesIO(data))
            for video, (place, blob) in missing.items():
                if url:
                    with open(one, 'wb') as f: f.write(pack.read(video))
                    if run('hash-object', '-w', '--no-filters', one) != blob: raise Problem(f'{video} in the pack {name} is damaged')
                elif blob not in have.values(): raise Problem(f'the earlier Reel for {place} is not on GitHub')
                run('update-index', '--add', '--cacheinfo', f'100644,{blob},{place}', env=index)
            tree = run('write-tree', '--missing-ok', env=index)
        commit = run('-c', 'user.name=posting-robot', '-c', 'user.email=posting-robot@users.noreply.github.com',
                     'commit-tree', tree, '-p', tip, '-m', f'{len(missing)} videos from {name}')
        run('push', '-q', 'origin', f'{commit}:refs/heads/post-media')
        report['notes'].append(f'{len(missing)} videos were put on the branch post-media ({name}).')


# ---------- the run ----------

def fill(cfg, now, practice, posted, report):
    """Schedules what is missing. Fills report['added'], ['problems'] and ['waiting']."""
    zone = ZoneInfo(cfg['timezone'])
    dates = sorted(d for d in os.listdir(path('days')) if re.fullmatch(r'\d{4}-\d\d-\d\d', d))
    today = now.astimezone(zone).date()
    window = [d for d in dates if today <= dt.date.fromisoformat(d) <= today + dt.timedelta(days=cfg['days_ahead'])]
    if not dates or dates[-1] <= (today + dt.timedelta(days=7)).isoformat():
        report['notes'].append(f"The stored content ends on {dates[-1] if dates else 'no date'}. New day folders are needed after that.")

    known, held = {}, {'instagram': 0, 'threads': 0}
    if KEY:
        buffer_channels(cfg)
        names = {cfg['instagram_channel_id']: 'instagram', cfg['threads_channel_id']: 'threads'}
        live = buffer_posts(cfg, ['scheduled', 'sending'])
        recent = buffer_posts(cfg, ['sent', 'error'], most=100)
        for p in live + recent: known.setdefault((names[p['channelId']], fingerprint(p['text'])), p['id'])
        for p in live: held[names[p['channelId']]] += 1
        ours = {v: k for k, v in posted.items()}
        since = (now - dt.timedelta(days=2)).isoformat()
        for p in recent:
            if p['status'] == 'error' and p['id'] in ours and (p['dueAt'] or '') > since:
                report['problems'].append(f"{ours[p['id']]} was not published. {(p.get('error') or {}).get('message', '')}".strip())

    closed, failures = set(), {'instagram': 0, 'threads': 0}
    for date in window:
        try: day = load_day(date, cfg)
        except Problem as e:
            report['problems'].append(str(e)); continue
        for post in day:
            name, ch = f"{date} {post['key']}", post['channel']
            when = post['at'].astimezone(zone).strftime('%a %d %b, %H:%M')
            if name in posted: continue
            if post['at'] < now + LEAD: continue                  # its time has passed, so it is left out
            same = known.get((ch, fingerprint(post['text'])))
            if same:
                if not practice: posted[name] = same
                continue
            if ch in closed: continue
            if held[ch] + failures[ch] >= cfg['buffer_max_waiting_per_channel']:
                closed.add(ch); report['notes'].append(f'{ch.title()} is full in Buffer for now. The rest follows when there is room.'); continue
            try:
                if practice:
                    for f in post['files']:
                        got, _ = http(media_url(cfg, date, f), method='HEAD')
                        if got != 200: raise Problem(f'{f} is missing on GitHub (HTTP {got})')
                else:
                    posted[name] = create(cfg, post, upload_all(cfg, date, post['files']))
                    write('posted.json', json.dumps(posted, indent=1) + '\n')      # saved at once, in case the run is cut off
                held[ch] += 1
                known[(ch, fingerprint(post['text']))] = name
                report['added'].append(f'{when}: {name}')
            except Problem as e:
                report['problems'].append(f'{name}: {e}')
                failures[ch] += 1                                  # the next run tries again, so its place in Buffer stays free
                if failures[ch] == 2: closed.add(ch)
    report['waiting'] = held


def status_page(cfg, now, report):
    zone = ZoneInfo(cfg['timezone'])
    line = lambda xs, none: '\n'.join(f'- {x}' for x in xs) if xs else f'- {none}'
    return (f"# Posting robot\n\nLast run: {now.astimezone(zone):%A %d %B %Y, %H:%M} ({cfg['timezone']} time)\n\n"
            f"## Problems\n\n{line(report['problems'], 'None')}\n\n"
            f"## Added to Buffer in this run\n\n{line(report['added'], 'Nothing new was needed')}\n\n"
            f"## Notes\n\n" + line(report['notes'] + [f'Waiting in Buffer: Instagram {report["waiting"]["instagram"]}, '
                                                      f'Threads {report["waiting"]["threads"]}'], '') + '\n')


def main(mode, now=None):
    now = now or dt.datetime.now(UTC)
    cfg, practice = json.loads(read('settings.json')), mode == 'practice'
    if not practice and read('SWITCH.txt').upper() != 'ON':
        print('The switch is OFF. Nothing was sent.'); return 0
    posted = json.loads(read('posted.json'))
    report = {'added': [], 'problems': [], 'notes': [], 'waiting': {'instagram': 0, 'threads': 0}}
    try:
        if not KEY:
            if not practice: raise Stop('The Buffer key is missing. Save it in GitHub as a secret named BUFFER_API_KEY.')
            report['notes'].append('No Buffer key is saved in GitHub yet, so the real queue was not checked.')
        if practice:                                               # look at every stored day, not only the next ones
            for d in sorted(os.listdir(path('days'))):
                try: load_day(d, cfg)
                except Problem as e: report['problems'].append(str(e))
        if not practice: bring_home(report)
        fill(cfg, now, practice, posted, report)
        if practice and KEY: report['notes'].append('The Buffer key works. ' + check_fields())
    except (Stop, Problem) as e:
        report['problems'].append(str(e))
    report['problems'] = list(dict.fromkeys(report['problems']))
    page = status_page(cfg, now, report)
    if practice:
        page = page.replace('# Posting robot', '# Practice run: nothing was sent', 1).replace('Added to Buffer in this run', 'Would be added to Buffer')
    else:
        write('posted.json', json.dumps(posted, indent=1) + '\n'); write('STATUS.md', page)
    print(page)
    if os.environ.get('GITHUB_ACTIONS'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f: f.write(page)
        flat = lambda xs: ' | '.join(xs).replace('%', '%25').replace('\n', ' ')
        print(f"::notice title=Posting robot::{mode}: {len(report['added'])} posts, {len(report['problems'])} problems. "
              f"Buffer would hold {report['waiting']['instagram']} Instagram and {report['waiting']['threads']} Threads posts. {flat(report['notes'])}")
        if report['problems']: print(f"::error title=Posting robot::{flat(report['problems'])}")
    return 1 if report['problems'] else 0


if __name__ == '__main__':
    if sys.argv[1:] not in (['practice'], ['run']): sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
