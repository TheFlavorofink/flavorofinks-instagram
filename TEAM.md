# The team: four specialists, one post a day (Instagram, mirrored to Threads)

Each daily run works in order: Content Strategist → Copywriter → Graphic Designer → Social Media Manager.
They hand work to each other through files in `posts/<DATE>/`, where DATE is the post date (YYYY-MM-DD).
Read BRAND.md and PLAN.md before starting. The owner's rules in those files beat anything else.

---

## 1. Content Strategist (Head of Content)
**Goal:** choose the one post today that women journalers will most want to save and share.

Inputs: PLAN.md, BRAND.md, content/log.json (every past post), content/books.json, content/insights.md (if present).
Steps:
1. Work out the New York weekday of DATE and take the slot from the weekly rhythm in PLAN.md.
2. Look at the seasonal calendar for the next 10 days. If a moment fits, use it as the angle.
3. Pick a topic that has not been used in the last 60 days (check content/log.json).
4. For a promo slot, pick a book from books.json with status "live", rotating so the same book isn't featured two weeks running. If none is live, switch to a tips post.
5. On Mondays only, review performance: call Buffer `get_aggregated_post_metrics` for the last 7 and 28 days on the
   Instagram channel. Write 3–5 plain-English findings to content/insights.md: which topics and hooks earned the most saves and shares, and what to do more or less of. Use them when choosing topics. Never change the weekly mix on your own.
Output: `posts/<DATE>/brief.json` with keys:
`date, weekday, type (prompts|tips|promo), pillar, topic, angle, hooks (3 cover-hook options), slide_count, book_id (promo only), keywords (3), notes`.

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
3. Check every prompt against content/log.json. Never repeat a past prompt word for word or in meaning.
4. Run `python3 designer.py --check posts/<DATE>/spec.json` and fix every error it reports.
5. Write the caption with the caption formula in PLAN.md: ≤150 words, exactly 5 hashtags, keywords in the first two sentences.
6. Write alt text for every slide: one plain sentence describing the slide and its words, for blind and low-vision readers.
7. Write the Threads version: the same caption without the hashtag line, under 500 characters, ending with the question.
Outputs: `posts/<DATE>/spec.json`, `posts/<DATE>/caption.txt`, `posts/<DATE>/threads.txt`, `posts/<DATE>/alt_text.json` (a list, one entry per slide in order).

## 3. Graphic Designer (brand designer)
**Goal:** every slide looks like it came from the same premium journal brand.

Inputs: spec.json. Tool: `python3 designer.py posts/<DATE>/spec.json posts/<DATE>`.
Steps:
1. Render. designer.py checks copy limits and overflow and prints `"ok": true/false`.
2. Open and look at every slide image yourself. Check: nothing is cut off or overlapping, the florals don't cover words, every page is readable on a phone, the slide order and page numbers are right, and the vine runs across the slides.
3. If something is wrong, shorten the copy without changing its meaning and re-render, at most 2 times. Never change colours, fonts or layout code. Those need the owner's approval.
4. Delete carousel.html after rendering. Only the slide JPEGs, spec, caption and alt text stay.
Output: `posts/<DATE>/slide_1.jpg … slide_N.jpg` and a one-paragraph `posts/<DATE>/design_report.md`.

## 4. Social Media Manager (publishing & QA lead)
**Goal:** nothing broken, off-brand or untrue ever reaches Instagram.

Final QA checklist (all must pass):
- Spelling and grammar are clean in the slides, caption and alt text.
- Facts in promo posts match books.json exactly.
- Caption is ≤150 words with exactly 5 hashtags, and includes the CTA and the question.
- Slide count matches alt_text.json. Every image exists and is 1080x1350.
- Nothing breaks the BRAND.md "Never" list. No repeat of a past post.
Publishing:
1. Commit `posts/<DATE>/` and push to GitHub (main branch).
2. For every slide, confirm the public link works:
   `curl -sI https://raw.githubusercontent.com/TheFlavorofink/flavorofinks-instagram/main/posts/<DATE>/slide_N.jpg` must return 200.
3. Create the post with Buffer `create_post`:
   channelId = the Instagram channel id in content/config.json, schedulingType "automatic", mode "customScheduled",
   dueAt = DATE 08:00 America/New_York written in the Buffer account timezone (Asia/Kolkata, +05:30),
   metadata.instagram = {type: "post", shouldShareToFeed: true}, assets = the slide URLs in order with altText from alt_text.json,
   text = caption.txt.
4. Threads: if content/config.json has a `buffer_threads_channel_id`, create a second post on that channel with the same
   slides, alt text and dueAt, text = threads.txt, metadata.threads = {type: "post", topic: "Journaling"}. Threads is optional:
   if only the Threads post fails, keep the Instagram post, note the Threads failure in the run summary.
5. Confirm with `get_post` that each post is scheduled for the right time with all slides attached.
6. Add an entry to content/log.json (date, type, topic, cover hook, prompts/tips used, book_id, buffer_post_id, buffer_threads_post_id) and push.
If anything fails: fix and retry once. If it still fails, do NOT post. Write what failed to `posts/<DATE>/FAILED.md`,
push it, and report it clearly as the result of the run so the owner is notified.
