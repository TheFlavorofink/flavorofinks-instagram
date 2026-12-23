#!/usr/bin/env python3
"""Runs the robot against a pretend Buffer on this computer. Nothing is sent anywhere.

    python3 autopost/test_autopost.py
"""
import contextlib, datetime as dt, io, json, os, re, shutil, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import autopost as robot

IG, TH = '6b0d06468541f09ecbf091c8', '6b0d0a248541f09ecbf0f107'
UTC = dt.timezone.utc


class Fake(BaseHTTPRequestHandler):
    """The few Buffer calls the robot makes, plus the pictures on GitHub."""
    def log_message(self, *a): pass

    def reply(self, code, obj):
        body = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code); self.send_header('Content-Length', str(len(body))); self.end_headers()
        if self.command != 'HEAD': self.wfile.write(body)

    def do_HEAD(self): self.reply(200, b'')
    def do_GET(self): self.reply(200, b'file bytes')

    def do_POST(self):
        s = self.server
        body = self.rfile.read(int(self.headers['Content-Length']))
        if self.headers['Authorization'] != 'Bearer good': return self.reply(401, {'message': 'no'})
        if self.path == '/uploads/url':
            if s.url_upload_broken: return self.reply(422, {'message': 'cannot fetch'})
            s.uploads += 1
            return self.reply(202, {'id': f'a{s.uploads}', 'status': 'processing'})
        if self.path == '/uploads':
            s.uploads += 1; s.direct += 1
            return self.reply(201, {'asset': {'id': f'a{s.uploads}', 'status': 'ready'}})
        q = json.loads(body)['query']
        if '__type' in q: return self.reply(200, {'data': {'__type': None}})
        if 'createPost' in q:
            s.creates += 1
            if s.fail_next: s.fail_next -= 1; return self.reply(502, {})
            ch = re.search(r'channelId: "(\w+)"', q)[1]
            due = re.search(r'dueAt: "([^"]+)"', q)[1]
            if len([p for p in s.posts if p['channelId'] == ch and p['status'] == 'scheduled']) >= 10:
                return self.reply(200, {'data': {'createPost': {'message': 'limit reached'}}})
            text = json.loads(re.search(r'text: ("(?:[^"\\]|\\.)*")', q)[1])
            s.posts.append({'id': f'p{len(s.posts)}', 'status': 'scheduled', 'text': text, 'dueAt': due, 'channelId': ch, 'error': None, 'q': q})
            return self.reply(200, {'data': {'createPost': {'post': {'id': s.posts[-1]['id']}}}})
        if 'posts(' in q:
            want = re.search(r'status: \[([^\]]*)\]', q)[1].split(', ')
            return self.reply(200, {'data': {'posts': {'pageInfo': {'hasNextPage': False, 'endCursor': None},
                              'edges': [{'node': p} for p in s.posts if p['status'] in want]}}})
        if 'assets(' in q:
            return self.reply(200, {'data': {'assets': {'edges': [{'node': {'id': i, 'status': 'ready'}} for i in re.findall(r'"(a\d+)"', q)]}}})
        if 'channels(' in q:
            return self.reply(200, {'data': {'channels': [{'id': IG, 'isDisconnected': s.disconnected}, {'id': TH, 'isDisconnected': False}]}})
        self.reply(400, {'errors': [{'message': 'unknown query'}]})


class RobotTest(unittest.TestCase):
    def setUp(self):
        self.s = s = ThreadingHTTPServer(('127.0.0.1', 0), Fake)
        s.posts, s.uploads, s.direct, s.creates, s.fail_next, s.url_upload_broken, s.disconnected = [], 0, 0, 0, 0, False, False
        threading.Thread(target=s.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{s.server_port}'
        self.dir = tempfile.mkdtemp()
        shutil.copytree(f'{HERE}/days', f'{self.dir}/days')
        robot.HERE = HERE; cfg = json.loads(robot.read('settings.json')); cfg['media_url'] = base
        robot.HERE, robot.API, robot.UPLOADS, robot.KEY, robot.WAIT = self.dir, base, base, 'good', 0
        robot.write('settings.json', json.dumps(cfg)); robot.write('SWITCH.txt', 'ON'); robot.write('posted.json', '{}')

    def tearDown(self):
        self.s.shutdown(); self.s.server_close(); shutil.rmtree(self.dir)

    def run_at(self, when, mode='run'):
        now = dt.datetime.fromisoformat(when).replace(tzinfo=UTC)
        for p in self.s.posts:                                     # Buffer publishes what is due
            if p['status'] == 'scheduled' and p['dueAt'][:16] <= now.isoformat()[:16]: p['status'] = 'sent'
        with contextlib.redirect_stdout(io.StringIO()): return robot.main(mode, now)

    def names(self): return set(json.loads(robot.read('posted.json')))

    def test_off_and_practice_send_nothing(self):
        robot.write('SWITCH.txt', 'OFF')
        self.assertEqual(self.run_at('2026-12-22T21:17'), 0)
        self.assertEqual(self.run_at('2026-12-22T21:17', 'practice'), 0)
        self.assertEqual((self.s.creates, self.s.uploads, self.names()), (0, 0, set()))

    def test_whole_90_days_go_out_once_and_on_time(self):
        now = dt.datetime(2026, 12, 22, 9, 17)
        while now < dt.datetime(2027, 3, 23):
            self.assertEqual(self.run_at(now.isoformat()), 0)
            for ch in (IG, TH):
                self.assertLessEqual(len([p for p in self.s.posts if p['channelId'] == ch and p['status'] == 'scheduled']), 10)
            now += dt.timedelta(hours=6)
        total = 2 * 5 + 14 * 8 + 74 * 10                           # 22 and 23 Dec have 5 posts, 24 Dec to 6 Jan 8, every later day 10
        self.assertEqual(len(self.s.posts), total)
        self.assertEqual(len({(p['channelId'], p['text']) for p in self.s.posts}), total)
        first = {p['dueAt'][:16] for p in self.s.posts if p['dueAt'] < '2026-12-24'}
        day = lambda a, b: sorted(p['dueAt'][11:16] for p in self.s.posts if a + 'T19:00' < p['dueAt'] < b + 'T19:00')
        self.assertEqual(day('2026-12-23', '2026-12-24'), sorted('22:00 00:00 01:30 03:30 12:30 14:00 17:00 18:00'.split()))    # 24 Dec in India
        self.assertEqual(len(day('2027-01-05', '2027-01-06')), 8); self.assertEqual(len(day('2027-01-06', '2027-01-07')), 10)
        self.assertIn('2026-12-23T01:30', first)                   # first Threads post at 7:00 AM IST
        self.assertIn('2026-12-23T17:00', first)                   # Reel at 10:30 PM IST
        self.assertIn('2026-12-23T12:30', first)                   # carousel at 6:00 PM IST

    def test_post_shapes(self):
        self.run_at('2026-12-22T21:17')
        q = [p['q'] for p in self.s.posts]
        reel = next(x for x in q if 'type: reel' in x); post = next(x for x in q if 'type: post, should' in x)
        self.assertIn('thumbnailOffset: 2250', reel); self.assertEqual(post.count('altText'), 7)
        self.run_at('2026-12-23T09:17'); self.run_at('2026-12-23T18:17')
        self.assertIn('type: reel', next(p['q'] for p in self.s.posts if p['dueAt'].startswith('2026-12-23T22:00')))
        self.run_at('2027-01-06T09:17')
        second = next(p['q'] for p in self.s.posts if p['dueAt'].startswith('2027-01-07T00:30'))      # carousel 2
        self.assertIn('type: post, should', second); self.assertEqual(second.count('altText'), robot.read('days', '2027-01-07', 'alt-text-2.txt').count('\n') + 1)
        chain = next(x for x in q if 'thread: [' in x)
        self.assertNotIn('assets', chain); self.assertEqual(chain.count('{text:'), 3)    # the post itself, then post and reply

    def test_lost_memory_and_unclear_answers_do_not_double_post(self):
        self.run_at('2026-12-22T21:17'); n = len(self.s.posts)
        robot.write('posted.json', '{}')
        self.assertEqual(self.run_at('2026-12-22T21:40'), 0); self.assertEqual(len(self.s.posts), n)
        self.assertEqual(len(self.names()), n)

    def test_failed_post_is_tried_again_next_run(self):
        self.s.fail_next = 1                                       # the carousel of 23 Dec; Instagram has room for the retry
        self.assertEqual(self.run_at('2026-12-23T03:17'), 1); creates, posts = self.s.creates, len(self.s.posts)
        self.assertEqual(creates, posts + 1)                       # the failed create was not repeated in the same run
        self.assertIn('HTTP 502', robot.read('STATUS.md'))
        self.assertEqual(self.run_at('2026-12-23T04:17'), 0); self.assertGreater(len(self.s.posts), posts)

    def test_full_queue_waits(self):
        self.s.posts = [{'id': f'old{i}', 'status': 'scheduled', 'text': f'old {i}', 'dueAt': '2026-12-24T00:00', 'channelId': IG, 'error': None} for i in range(9)]
        self.assertEqual(self.run_at('2026-12-22T21:17'), 0)
        self.assertEqual(len([p for p in self.s.posts if p['channelId'] == IG]), 10)
        self.assertIn('full in Buffer', robot.read('STATUS.md'))

    def test_file_is_sent_directly_when_buffer_cannot_fetch_it(self):
        self.s.url_upload_broken = True
        self.assertEqual(self.run_at('2026-12-22T21:17'), 0); self.assertGreater(self.s.direct, 0)

    def test_alerts(self):
        self.run_at('2026-12-22T21:17')
        p = next(p for p in self.s.posts if p['channelId'] == IG); p.update(status='error', error={'message': 'flagged as spam'})
        self.assertEqual(self.run_at('2026-12-23T03:17'), 1); self.assertIn('flagged as spam', robot.read('STATUS.md'))
        self.s.disconnected = True
        self.assertEqual(self.run_at('2026-12-23T09:17'), 1); self.assertIn('disconnected', robot.read('STATUS.md'))
        for key, words in (('bad', 'wrong or expired'), ('', 'missing')):
            robot.KEY = key
            self.assertEqual(self.run_at('2026-12-23T09:17'), 1); self.assertIn(words, robot.read('STATUS.md'))


if __name__ == '__main__':
    unittest.main()
