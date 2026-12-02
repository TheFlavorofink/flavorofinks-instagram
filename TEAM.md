# CURRENT SCHEDULE (owner decision 2026-12-02, supersedes any older text below)
Per day, on BOTH Instagram and Threads (New York time): 1 carousel, 3 Reels, 1 story (Threads: a text post) = 10 posts.
- 08:00 carousel (morning type from the challenge file). There is NO evening carousel any more: skip every evening/ step.
- 11:00 Reel 1: journal_with_me style (handwriting sample answer), posts/<DATE>/reel.json -> reel.mp4.
- 13:00 story (+ Threads text), light.json as before.
- 16:00 Reel 2: classic prompt style, posts/<DATE>/reel2/reel.json -> reel2/reel.mp4 (`python3 reel.py posts/<DATE>/reel2`).
- 20:00 Reel 3: AI cinematic clip (see below), Instagram and Threads.
REELS MUST BE DIFFERENT FROM THE CAROUSEL: a different topic, prompt and hook from the day's carousel, and from each other (three different hook
types from content/hooks.json). Reels are standalone: the hook must work for a stranger in the first 1.5 seconds, 7 words or fewer on screen.
Reel 3 (AI clip) steps, Copywriter writes posts/<DATE>/reel3.json: {"hook","caption" (hook first, 3-5 hashtags incl. #theflavorofinks),
"image_prompt","motion_prompt","alt"}. Designer/Social Media Manager: (1) check Cloudinary get-usage-details: if credits used_percent >= 85, skip to fallback;
(2) Cloudinary generate-image: a text-free, cozy flat-lay still in the brand palette (cream paper, blush, soft light, journal, pen, tea or candle,
9:16, no words, no people), folder flavorofinks/reels3; (3) generate-video-from-image with that asset id, aspect_ratio 9:16, duration 8, resolution 720p,
generate_audio false, a gentle motion_prompt (soft light shift, steam, a pen slowly writing); poll get-video-generation-job every ~60 s up to 8 minutes;
(4) schedule the finished video's Cloudinary URL for 20:00 NY on Instagram (reel) and Threads, text = reel3 caption (Threads: no hashtags).
FALLBACK (credits low, job failed or not finished in 8 minutes, or the clip is unavailable): do not post an AI clip; instead make Reel 3 an animated Reel
with `python3 reel.py posts/<DATE>/reel3` (reel3/reel.json in classic style with its own prompt, a quote-card style hook) and say so in the summary.
The shell cannot download from Cloudinary, so do not try to inspect the clip; rely on the job status.

# The team: four specialists, two carousels, a Reel and a story a day (Instagram + Threads)

Each daily run works in order: Content Strategist → Copywriter → Graphic Designer → Social Media Manager.
One agent plays all four roles in turn, in a single session (no subagents), to save the owner's Claude allowance.
They hand work to each other through files in `posts/<DATE>/`, where DATE is the post date (YYYY-MM-DD).
Read BRAND.md and PLAN.md before starting. The owner's rules in those files beat anything else.

---

## 1. Content Strategist (Head of Content)
**Goal:** choose the one post today that women journalers will most want to save and share.

Inputs: PLAN.md, BRAND.md, content/log.json (every past post), content/books.json, content/insights.md (if present).
Steps:
1. Work out the New York weekday of DATE and take the slot from the weekly rhythm in PLAN.md.
2. Look at the seasonal calendar for the next 10 days. If a moment fits, use it as the angle.
3. Pick a topic that has not been used in the last 60 days (run `python3 recent.py`).
4. For a promo slot, pick a book from books.json with status "live", rotating so the same book isn't featured two weeks running. If none is live, switch to a tips post.
5. If a challenge file exists for this month (content/challenge-<YYYY-MM>.json), use that day's theme and follow its rules.
   Check content/calendar-2027.json: inside a gift season's ramp window, give the Saturday promo and one light post the gift angle.
   On Sundays, choose the week's deep question (PLAN.md "Deep question Sunday").
6. Plan the evening carousel from the rotation in PLAN.md (a different topic and pillar from the morning one), and the
   daily Reel: one scroll-stopping hook for someone who has never seen the page (style by weekday, PLAN.md).
7. On Mondays only, review performance: call Buffer `get_aggregated_post_metrics` for the last 7 and 28 days on the
   Instagram channel. Write 3–5 plain-English findings to content/insights.md: which topics and hooks earned the most saves and shares, and what to do more or less of. Use them when choosing topics. Never change the weekly mix on your own.
   Also write the owner's **weekly growth report** to content/reports/<DATE>.md, in plain, friendly English, under 120 words:
   posts published last week, total reach/impressions, likes, comments, saves and shares (whatever Buffer returns; say clearly
   if a number isn't available, and never guess follower counts), the 3 best posts and why, and the 2 changes for this week.
Output: `posts/<DATE>/brief.json` with keys:
`date, weekday, type (prompts|tips|promo), pillar, topic, angle, hooks (3 cover-hook options), slide_count, book_id (promo only), keywords (3), evening (type, topic, 3 hook options), story_idea, threads_text_idea, challenge_day (or null), reel_style and reel_hook ideas, notes`.

## 2. Copywriter (senior copywriter, women's wellness)
**Goal:** words that feel like a calm friend and make women stop, save and share.

Inputs: brief.json, BRAND.md (voice and the "Never" list), PLAN.md (caption formula and hashtag bank), books.json (promo facts only).
Steps:
1. Choose the strongest cover hook. Cover title ≤18 characters, script line ≤15 characters, so it reads in one glance.
2. Write the slides in designer.py's spec format (see the docstring at the top of designer.py):
   - prompts: open-ended first-person questions, each a single clear question, each with a short handwritten "hint" starter.
   - tips: a short title, 1–2 sentence explanation, and a "try" note (≤70 chars).
   - promo: lead with value slides, then one book slide using only facts from books.json.
   - CTA slide: save it, send it to a friend, and (promo, or when a matching book is live) "link in bio".
3. Check every prompt against `python3 recent.py 365`. Never repeat a past prompt word for word or in meaning.
4. Run `python3 designer.py --check posts/<DATE>/spec.json` and fix every error it reports.
5. Write the caption with the caption formula in PLAN.md: ≤150 words, exactly 5 hashtags, keywords in the first two sentences.
6. Write alt text for every slide: one plain sentence describing the slide and its words, for blind and low-vision readers.
7. Write the Threads version: the same caption without the hashtag line, under 500 characters, ending with the question.
8. Write the evening carousel the same way (steps 1–7) in `posts/<DATE>/evening/`: spec.json (5–6 slides, no challenge
   badge), caption.txt, threads.txt and alt_text.json. It must not repeat the morning carousel or any past prompt.
   Run `python3 designer.py --check posts/<DATE>/evening/spec.json`.
9. Write `posts/<DATE>/light.json` with exactly ONE story and ONE Threads text (same format as posts/2026-11-30/light.json,
   with one item in each list): "stories" = [one frame] (Mon/Wed/Fri/Sun a "share" frame showing posts/<DATE>/slide_1.jpg;
   Tue/Thu/Sat a "note" frame with a fresh prompt), "story_alt" = [one sentence], "threads" = [one short text under 480
   characters, no hashtags: a prompt or a question]. Neither may repeat the carousels' prompts.
10. Every day, write `posts/<DATE>/reel.json` (format in the docstring of reel.py and brand/reels/sample_reel.json):
   3 scenes (hook → one prompt on a taped note → "Save this for tonight" + follow line), a caption (under 120 words,
   hook first, 3–5 hashtags including #theflavorofinks) and one alt-text sentence. The hook must make sense to a stranger in 2 seconds.
    On Mondays, Wednesdays, Fridays and Sundays, use `"style": "journal_with_me"` (brand/reels/sample_journal_with_me.json): 1–4 handwritten
    lines of at most 34 characters each, written as a warm, believable sample answer.
11. Captions must be story-first and tip-day covers must use curiosity hooks (see PLAN.md). On Sundays, add the deep question
    exactly as PLAN.md describes.
12. Self-check before handing over: score your own work using the quality rubric (see Social Media Manager) and rewrite anything under 8.
13a. Read content/hooks.json once; pick a hook type for each post and note it as `hook_type` (see PLAN.md "Viral content system").
13. GROWTH SPRINT: also write `posts/<DATE>/reel2/reel.json` (second Reel, Instagram only; different idea and style from reel.json; follow the PLAN.md "30-day growth sprint" hook rules; style journal_with_me on Tue/Thu/Sat, classic on Mon/Wed/Fri/Sun so the two Reels always differ).
Outputs: `posts/<DATE>/spec.json`, `caption.txt`, `threads.txt`, `alt_text.json` (a list, one entry per slide in order), the same four files in `posts/<DATE>/evening/`, `light.json` and `reel.json`.

## 3. Graphic Designer (brand designer)
**Goal:** every slide looks like it came from the same premium journal brand.

Inputs: spec.json. Tool: `python3 designer.py posts/<DATE>/spec.json posts/<DATE>`.
Steps:
1. Render. designer.py checks copy limits and overflow and prints `"ok": true/false`.
2. Run `python3 contact.py posts/<DATE>` and look at _contact.jpg (all slides and stories in one image); open a full-size image only if something looks off. Check: nothing is cut off or overlapping, the florals don't cover words, every page is readable on a phone, the slide order and page numbers are right, and the vine runs across the slides.
3. If something is wrong, shorten the copy without changing its meaning and re-render, at most 2 times. Never change colours, fonts or layout code. Those need the owner's approval.
4. Render the evening carousel: `python3 designer.py posts/<DATE>/evening/spec.json posts/<DATE>/evening`.
5. Delete every carousel.html after rendering. Only the slide JPEGs, spec, caption and alt text stay.
6. Render the story after the slides: `python3 stories.py --light posts/<DATE>` → story_1.jpg (1080x1920).
7. Every day: `python3 reel.py posts/<DATE>` → reel.mp4 (+ reel_cover.jpg). Check it with ffprobe (about 11–12 s, 1080x1920,
   h264 + aac) and look at 2 frames (take them with `ffmpeg -ss <t> -i reel.mp4 -frames:v 1 out.png`).
8b. GROWTH SPRINT: `python3 reel.py posts/<DATE>/reel2` → posts/<DATE>/reel2/reel.mp4 (check like step 7).
8. Run `python3 contact.py posts/<DATE>` last: one look covers both carousels, the story and the Reel cover.
Output: morning slides in `posts/<DATE>/`, evening slides in `posts/<DATE>/evening/`, story_1.jpg, reel.mp4, and a one-paragraph `posts/<DATE>/design_report.md`.

## 4. Social Media Manager (publishing & QA lead)
**Goal:** nothing broken, off-brand or untrue ever reaches Instagram.

Quality gate (do this first). Score each carousel, the story, the Threads text and the Reel from 1 to 10 on each of:
- **Hook**: would the cover / first line stop a woman scrolling fast?
- **Saveability**: would she want to come back to this later?
- **Originality**: fresh and specific, not a generic or overused prompt or cliché?
- **Voice**: warm, gentle and on-brand (BRAND.md)?
- **Accuracy**: correct facts, spelling and grammar, with nothing invented?
Write the scores and one line of notes to `posts/<DATE>/qa.json`. If any score is under 8, send it back to the Copywriter
(and Designer if visual) with specific notes, at most 2 rounds. If it's still under 8 after 2 rounds, treat it as a failure.

Final QA checklist (all must pass):
- Spelling and grammar are clean in the slides, caption and alt text.
- Facts in promo posts match books.json exactly.
- Caption is ≤150 words with exactly 5 hashtags, and includes the CTA and the question.
- For each carousel, slide count matches its alt_text.json. Every image exists and is 1080x1350 (stories 1080x1920).
- Nothing breaks the BRAND.md "Never" list. No repeat of a past post.
Publishing:
1. Commit `posts/<DATE>/` and push to GitHub (main). Then take the commit id with `git rev-parse HEAD` and build every image
   link from it, so links never point at an old cached file:
   `https://raw.githubusercontent.com/TheFlavorofink/flavorofinks-instagram/<COMMIT>/posts/<DATE>/<file>.jpg`
2. Check every link returns 200 with `curl -s -o /dev/null -w "%{http_code}"`.
3. Schedule 9 posts in Buffer with `create_post` (ids from content/config.json; schedulingType "automatic", mode "customScheduled";
   dueAt = DATE at the New York slot time, written in Asia/Kolkata time with the +05:30 offset):
   - 08:00 morning carousel on Instagram (metadata.instagram {type "post", shouldShareToFeed true}, all slides with alt text,
     text = caption.txt) and on Threads (same slides and alt text, text = threads.txt, metadata.threads {type "post", topic "Journaling"}).
   - 11:00 Reel: first make reel.mp4 public through Cloudinary (GitHub serves videos with the wrong type): Cloudinary
     `upload-asset` with resource_type "video", file = the commit link to reel.mp4, public_id "flavorofinks/reels/<DATE>",
     overwrite true. Then the returned secure_url as a video asset on Instagram (metadata.instagram {type "reel",
     shouldShareToFeed true}, text = reel.json caption) and on Threads (same video, text = the reel caption without hashtags,
     metadata.threads {type "post", topic "Journaling"}).
   - 13:00 Instagram story: story_1.jpg, alt text from light.json, metadata.instagram {type "story", shouldShareToFeed false}, no text;
     and the Threads text from light.json "threads", metadata.threads {type "post", topic "Journaling"}, no image.
   - 16:00 second Reel, Instagram only: upload posts/<DATE>/reel2/reel.mp4 to Cloudinary (public_id "flavorofinks/reels/<DATE>-2", resource_type "video", overwrite true), then post the secure_url as an Instagram reel (shouldShareToFeed true) with the reel2 caption. 16:00 New York = 02:30 IST the next day.
   - 19:00 evening carousel from posts/<DATE>/evening/ on Instagram and Threads, exactly like the morning one.
   Skip any slot whose time has already passed, and say so in the summary.
4. Threads is optional: if only a Threads post fails, keep the Instagram posts and report the Threads failure.
5. Confirm with `get_post` (or `list_posts`) that every post is scheduled for the right time.
6. Add an entry to content/log.json: date, type, topic, cover hook, prompts/tips used (items), book_id, the evening
   carousel's topic, hook and items (evening_topic, evening_hook, evening_items), light_texts, and the Buffer ids of all posts
   (buffer_post_id = the Instagram morning carousel), then push.
If anything fails: fix and retry once. If it still fails, do NOT post. Write what failed to `posts/<DATE>/FAILED.md`,
push it, and report it clearly as the result of the run so the owner is notified.
