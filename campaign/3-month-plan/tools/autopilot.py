#!/usr/bin/env python3
"""Free autopilot for the 3-month plan. Runs on GitHub Actions, so it keeps going without Claude.

    python3 campaign/3-month-plan/tools/autopilot.py [--dry-run] [--force] [--max-days N]

What it does each run:
  1. Waits until the start date (26 Dec 2026 IST) unless --force.
  2. Walks the plan days in date order. For a day that still has unscheduled posts it renders the
     slides and Reels (render_day.py) if the media is not on disk, then uploads the media to Buffer and
     creates each post with the exact slot time (customScheduled).
  3. Stops a channel as soon as Buffer refuses a post (free plan: 10 scheduled posts per channel),
     and never schedules more than 10 per channel itself.
  4. Writes each Buffer post id into the day's manifest.json and updates schedule.json, so a post is
     never created twice. The workflow then commits those small files.

Needs only the Python standard library plus Pillow and ffmpeg (for rendering). The Buffer key is read
from the environment variable BUFFER_API_KEY (a GitHub secret). Pinterest pins are not handled here.
"""
import os, sys, json, time, base64, argparse, datetime as dt, urllib.request, urllib.error
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan

PLAN = plan.PLAN
ROOT = os.path.abspath(os.path.join(PLAN, '..', '..'))
MEDIA = os.path.join(PLAN, 'media')
SCHED = os.path.join(PLAN, 'schedule.json')
LAST = os.path.join(PLAN, 'last-run.json')
IST = ZoneInfo('Asia/Kolkata')
UTC = dt.timezone.utc

API = os.environ.get('BUFFER_API_URL', 'https://api.buffer.com')
UPLOADS = os.environ.get('BUFFER_UPLOADS_URL', 'https://uploads.buffer.com')
ORG_ID = os.environ.get('BUFFER_ORG_ID', '6b0ca0bf557db36f8ba88725')
START = os.environ.get('AUTOPILOT_START', '2026-12-26')   # first IST date this job may post
LEAD_MIN = 20          # never schedule a slot closer than this to now
CAP = 10               # Buffer free plan: scheduled posts per channel
CHANNELS = plan.CHANNELS
KEY = os.environ.get('BUFFER_API_KEY', '').strip()


class BufferError(Exception):
    pass


# ---------- small helpers ----------

class E(str):
    """A GraphQL enum value (written without quotes)."""


def lit(v):
    """Python value -> GraphQL input literal."""
    if isinstance(v, E): return str(v)
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (int, float)): return json.dumps(v)
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return '[' + ', '.join(lit(x) for x in v) + ']'
    if isinstance(v, dict): return '{' + ', '.join(f'{k}: {lit(x)}' for k, x in v.items()) + '}'
    raise TypeError(f'cannot write {v!r} as GraphQL')


def http(url, data=None, headers=None, retry_5xx=True, tries=4):
    """POST with polite retries. 429 never consumed quota, so it is always safe to retry."""
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, headers=headers or {}, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            body = e.read()
            retry = e.code == 429 or (retry_5xx and e.code >= 500)
            if retry and attempt < tries - 1:
                time.sleep(min(int(e.headers.get('Retry-After') or 5 * (attempt + 1)), 120)); continue
            return e.code, body
        except urllib.error.URLError as e:
            if attempt < tries - 1: time.sleep(5 * (attempt + 1)); continue
            raise BufferError(f'network error: {e}')


def auth(extra=None):
    h = {'Authorization': 'Bearer ' + KEY}
    h.update(extra or {})
    return h


def gql(query, retry_5xx=True):
    st, body = http(API, json.dumps({'query': query}).encode(),
                    auth({'Content-Type': 'application/json'}), retry_5xx=retry_5xx)
    try:
        out = json.loads(body)
    except ValueError:
        raise BufferError(f'HTTP {st}: {body[:300]!r}')
    if out.get('errors'):
        raise BufferError('; '.join(f"{e.get('message')} [{(e.get('extensions') or {}).get('code')}]" for e in out['errors']))
    if st >= 400 or 'data' not in out:
        raise BufferError(f'HTTP {st}: {body[:300]!r}')
    return out['data']


def preflight():
    """Read-only check that the key works and sees the organisation."""
    data = gql('query { account { organizations { id } } }')
    orgs = [o['id'] for o in data['account']['organizations']]
    if ORG_ID not in orgs:
        raise BufferError(f'organisation {ORG_ID} not visible to this key (sees {orgs})')
    return orgs


def describe_schema():
    """Read-only: print the createPost input fields Buffer really offers, and flag names this script relies on."""
    want = {'CreatePost input': {'text', 'channelId', 'schedulingType', 'mode', 'dueAt', 'assets', 'metadata'}}
    try:
        tname = lambda t: (t.get('name') or tname(t['ofType'])) if t else None
        node = '{ name kind ofType { name kind ofType { name kind ofType { name } } } }'
        d = gql('query { __schema { mutationType { fields { name args { name type %s } } } } }' % node)
        f = next(x for x in d['__schema']['mutationType']['fields'] if x['name'] == 'createPost')
        itype = tname(next(a for a in f['args'] if a['name'] == 'input')['type'])

        def fields(name):
            r = gql('query { __type(name: %s) { inputFields { name type %s } } }' % (lit(name), node))['__type']
            return {x['name']: tname(x['type']) for x in (r or {}).get('inputFields', [])}
        top = fields(itype); print(f'schema {itype}:', sorted(top))
        miss = want['CreatePost input'] - set(top)
        meta = fields(top.get('metadata', ''))
        print('schema metadata:', sorted(meta))
        for svc, need in (('instagram', {'type', 'shouldShareToFeed'}), ('threads', {'type'})):
            sub = fields(meta.get(svc, '')); print(f'schema metadata.{svc}:', sorted(sub))
            miss |= {f'{svc}.{n}' for n in need - set(sub)}
        print('SCHEMA CHECK:', 'all expected fields exist' if not miss else f'MISSING {sorted(miss)}')
    except Exception as e:
        print('schema check skipped:', e)


def upload(path):
    """Upload one file with Buffer's tus endpoint (one request). Returns the asset id."""
    data = open(path, 'rb').read()
    b64 = lambda s: base64.b64encode(s.encode()).decode()
    name = os.path.relpath(path, MEDIA).replace(os.sep, '_')
    st, body = http(UPLOADS + '/uploads', data, auth({
        'Tus-Resumable': '1.0.0', 'Content-Type': 'application/offset+octet-stream',
        'Upload-Length': str(len(data)),
        'Upload-Metadata': f'filename {b64(name)},organizationId {b64(ORG_ID)}'}), retry_5xx=False)
    if st not in (200, 201):
        raise BufferError(f'upload of {name} failed: HTTP {st} {body[:300]!r}')
    j = json.loads(body)
    a = j.get('asset', j)
    return a['id'], a.get('status', 'ready')


def wait_ready(ids):
    """Poll the assets query (5 s, then doubling, max 60 s) until every asset is ready."""
    left, delay = set(ids), 5
    for _ in range(9):
        time.sleep(delay); delay = min(delay * 2, 60)
        data = gql('query { assets(input: {organizationId: %s, ids: %s}) { edges { node { id status } } } }'
                   % (lit(ORG_ID), lit(sorted(left))))
        for e in data['assets']['edges']:
            n = e['node']
            if n['status'] == 'ready': left.discard(n['id'])
            elif n['status'] == 'failed': raise BufferError(f"asset {n['id']} failed processing")
        if not left: return
    raise BufferError(f'assets still processing: {sorted(left)}')


def due_utc(slot):
    return dt.datetime.fromisoformat(slot).astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%S.000Z')


def build_input(post, asset_ids, channel_id):
    inp = {'text': post['caption'], 'channelId': channel_id, 'schedulingType': E('automatic'),
           'mode': E('customScheduled'), 'dueAt': due_utc(post['slot'])}
    t = post['type']
    if t == 'carousel':
        alts = post.get('alt_text') or []
        inp['assets'] = [{'image': ({'id': i, 'metadata': {'altText': alts[n]}} if n < len(alts) and alts[n] else {'id': i})}
                         for n, i in enumerate(asset_ids)]
        inp['metadata'] = {'instagram': {'type': E('post'), 'shouldShareToFeed': True}}
    elif t == 'reel':
        inp['assets'] = [{'video': {'id': asset_ids[0], 'metadata': {'thumbnailOffset': int(post.get('thumbnail_offset_ms', 1200))}}}]
        inp['metadata'] = {'instagram': {'type': E('reel'), 'shouldShareToFeed': True}}
    elif t == 'threads_text':
        inp['metadata'] = {'threads': {'type': E('post')}}
    else:
        raise BufferError(f'unknown post type {t}')
    return inp


def create_post(inp):
    q = ('mutation { createPost(input: %s) { ... on PostActionSuccess { post { id } } '
         '... on MutationError { message } } }' % lit(inp))
    res = gql(q, retry_5xx=False)['createPost']       # never retry a create on a server error: it could double-post
    if res.get('post'): return res['post']['id']
    raise BufferError(res.get('message') or f'unexpected reply {res}')


# ---------- plan state ----------

def load_json(p, default=None):
    return json.load(open(p)) if os.path.exists(p) else default


def save_json(p, obj):
    json.dump(obj, open(p, 'w'), indent=1, ensure_ascii=False)


def manifest_path(date):
    return os.path.join(MEDIA, date, 'manifest.json')


def slot_dt(post):
    return dt.datetime.fromisoformat(post['slot']).astimezone(UTC)


def render(date, days):
    """Render a day; keep any Buffer ids that an earlier manifest already holds."""
    import render_day
    old = load_json(manifest_path(date))
    render_day.render(date, days)
    if old:
        man = load_json(manifest_path(date))
        by_key = {p['key']: p for p in old['posts']}
        for p in man['posts']:
            o = by_key.get(p['key'])
            if o:
                for k in ('buffer_post_id', 'skipped', 'buffer_error'):
                    if o.get(k): p[k] = o[k]
        save_json(manifest_path(date), man)


def files_ok(post):
    return all(os.path.exists(os.path.join(ROOT, f)) for f in post.get('files', []))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true', help='render and print, change nothing in Buffer or in the repo files')
    ap.add_argument('--force', action='store_true', help=f'ignore the start date ({START})')
    ap.add_argument('--max-days', type=int, default=4, help='most plan days to touch in one run')
    ap.add_argument('--now', help='pretend it is this ISO time (testing)')
    a = ap.parse_args()

    now = dt.datetime.fromisoformat(a.now).astimezone(UTC) if a.now else dt.datetime.now(UTC)
    today_ist = now.astimezone(IST).date().isoformat()
    log = {'run_at': now.isoformat(timespec='seconds'), 'dry_run': a.dry_run, 'scheduled': [], 'skipped': [], 'errors': []}
    print(f'autopilot: now {now:%Y-%m-%d %H:%M} UTC ({today_ist} IST), start {START}, dry_run={a.dry_run}')

    if today_ist < START and not a.force:
        print(f'Waiting: this job starts on {START} (IST). Your Claude daily task still covers the days before.')
        if a.dry_run and KEY:
            print('Key check:', 'OK, sees', preflight()); describe_schema()
        return 0

    days = plan.parse_all()
    errs = plan.validate(days)
    if errs:
        print('\n'.join(errs)); return 1

    if not a.dry_run:
        if not KEY:
            print('ERROR: BUFFER_API_KEY is empty. Add your Buffer API key as a GitHub secret named BUFFER_API_KEY.')
            return 1
        try:
            print('Buffer key OK, organisation visible:', preflight())
        except BufferError as e:
            print('ERROR: Buffer preflight failed:', e); return 1
    elif KEY:
        print('Key check (read-only):', 'OK, sees', preflight()); describe_schema()

    sched = load_json(SCHED, {'note': 'Per New York day: render + Buffer status.', 'days': {}})
    sched.setdefault('days', {})
    lead = now + dt.timedelta(minutes=LEAD_MIN)

    # how many posts each channel already holds in the future (from our own manifests)
    held = {c: 0 for c in CHANNELS}
    for d in sorted(days):
        m = load_json(manifest_path(d))
        for p in (m or {}).get('posts', []):
            if p.get('buffer_post_id') and slot_dt(p) > now: held[p['channel']] += 1
    print('held in Buffer from the plan:', {k: v for k, v in held.items() if k != 'pinterest'})
    blocked = set()
    touched = 0

    for date in sorted(days):
        if touched >= a.max_days or {'instagram', 'threads'} <= blocked: break
        m = load_json(manifest_path(date))
        posts = m['posts'] if m else None
        # posts of this day that still need Buffer and whose slot has not passed
        if posts is not None:
            for p in posts:
                if not p.get('buffer_post_id') and not p.get('skipped') and slot_dt(p) < lead:
                    p['skipped'] = 'slot passed'; log['skipped'].append(f"{date} {p['key']} slot passed")
            todo = [p for p in posts if not p.get('buffer_post_id') and not p.get('skipped')]
            if not todo:
                if m and not a.dry_run: save_json(manifest_path(date), m)
                continue
        # day not rendered yet: is any of its slots still in the future?
        elif dt.datetime.fromisoformat(date + 'T08:30:00+05:30').astimezone(UTC) + dt.timedelta(days=1) < lead:
            continue

        need = {p['channel'] for p in (posts or []) if not p.get('buffer_post_id') and not p.get('skipped')} or {'instagram', 'threads'}
        if all(c in blocked or held.get(c, 0) >= CAP for c in need):
            print(f'{date}: channels are full, nothing to queue yet'); break
        touched += 1
        if posts is None or any(not files_ok(p) for p in posts if not p.get('buffer_post_id') and not p.get('skipped')):
            print(f'rendering {date} ...'); render(date, days)
            m = load_json(manifest_path(date)); posts = m['posts']
            for p in posts:
                if not p.get('buffer_post_id') and not p.get('skipped') and slot_dt(p) < lead:
                    p['skipped'] = 'slot passed'; log['skipped'].append(f"{date} {p['key']} slot passed")

        for p in sorted(posts, key=lambda x: x['slot']):
            if p.get('buffer_post_id') or p.get('skipped'): continue
            ch = p['channel']
            if ch in blocked: continue
            if held[ch] >= CAP:
                blocked.add(ch); print(f'{ch}: already holds {CAP} scheduled, stopping this channel'); continue
            tag = f"{date} {p['key']} ({ch}, {p['slot']})"
            if a.dry_run:
                inp = build_input(p, [f'asset{n}' for n in range(max(1, len(p.get('files', []))))], m['channels'][ch])
                print('DRY RUN would schedule', tag, '|', len(p.get('files', [])), 'file(s) |', p['caption'][:60].replace('\n', ' '))
                held[ch] += 1; continue
            try:
                ids, pending = [], []
                for f in p.get('files', []):
                    aid, status = upload(os.path.join(ROOT, f)); ids.append(aid)
                    if status != 'ready': pending.append(aid)
                if pending: wait_ready(pending)
                pid = create_post(build_input(p, ids, m['channels'][ch]))
            except (BufferError, OSError, KeyError, ValueError) as e:
                p['buffer_error'] = str(e)[:300]; log['errors'].append(f'{tag}: {e}')
                blocked.add(ch); print('STOP', ch, '-', tag, '-', e)
                save_json(manifest_path(date), m); continue
            p['buffer_post_id'] = pid; p.pop('buffer_error', None); held[ch] += 1
            log['scheduled'].append(tag); print('scheduled', tag, '->', pid)
            save_json(manifest_path(date), m)

        if not a.dry_run:
            save_json(manifest_path(date), m)
            c = lambda ch: sum(1 for p in posts if p['channel'] == ch and p.get('buffer_post_id'))
            sched['days'].setdefault(date, {}).update({
                'rendered': True, 'instagram_scheduled': c('instagram'), 'threads_scheduled': c('threads'),
                'manifest': os.path.relpath(manifest_path(date), ROOT), 'scheduled_on': today_ist})

    if not a.dry_run:
        save_json(SCHED, sched)
        save_json(LAST, log)
    print(f"done: {len(log['scheduled'])} scheduled, {len(log['skipped'])} skipped, {len(log['errors'])} error(s)")
    # a refused post because the queue is full is normal; anything else should show up as a failed run
    real = [e for e in log['errors'] if 'limit' not in e.lower() and 'queue' not in e.lower() and 'maximum' not in e.lower()]
    return 1 if real else 0


if __name__ == '__main__':
    sys.exit(main())
