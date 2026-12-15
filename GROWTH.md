# Growth plan, from 14 Dec 2026 (owner handed full control to Claude on 13 Dec 2026)

This file overrides PLAN.md and TEAM.md for what gets posted. BRAND.md still rules the look.

## Why the change
Buffer stats 4 to 13 Dec: about 100 posts, almost all with 0 likes, 0 comments, 0 shares; Reels 0 to 6 views.
The account posted ~10 a day across two different niches (women's journaling prompts + family history books),
often the same caption on Instagram and Threads at the same minute. That reads as spam and confuses who the account is for.

## The new rules
- ONE niche: family history and family names (The Family Story, plus Mom & Dad books). Journaling-prompt posts are paused.
- 10 posts a day (owner's rule, 15 Dec 2026): Instagram 5 = 2 Reels + 3 carousels; Threads 5 = written text posts only
  (no images, photos or Reels on Threads). No Instagram Stories until the account has 100 followers.
  Buffer free plan caps scheduled posts at 10, so each daily run schedules exactly one New York day (10 posts).
- Three repeating series, all built to be SENT to someone:
  A. "What your last name means" (Reels, one surname trio per day; carousels on name types). Ends "Send this to a [Name]".
  B. "Ask them before it's too late" (question carousels for Grandma, Grandpa, parents, four generations).
  C. "No-ship gift" until 24 Dec (print-at-home how-to, shipping cutoffs). From 26 Dec: "Fill it in together" / New Year family interview.
- Ads stay a small share: the product appears on the last slide and in one caption line; at most 1 of the 5 Threads posts a day mentions it;
  at most 1 of the 3 daily carousels is a product carousel (e.g. "what's inside").
- Series D (from 15 Dec): "Write it down" how-tos (start a family tree, label photos, recipe cards, legacy letters) and last-name quizzes.
- Captions: hook with keyword first, one useful line, price line (PDF $14.99; hardcover on Amazon only Smith, Williams, Brown, Johnson),
  "Click the link in the bio.", then "Send this to ...", max 5 hashtags, never "#1" style numbers.
- Never the same text on Instagram and Threads. No invented facts or numbers. Surname meanings only from the sources listed in
  campaign/growth-week-2026-12-14/src/week.py (FamilySearch, HowStuffWorks, FamilyEducation, Fort Lewis College); say "debated" where it is.

## Daily slots (New York day D, Buffer times in Asia/Kolkata) - 10 a day from 15 Dec 2026
| Slot | Channel | New York | Buffer (IST) |
|---|---|---|---|
| carAM | Instagram carousel | 08:30 D | 19:00 D |
| threadsA | Threads text | 09:00 D | 19:30 D |
| reel | Instagram Reel | 12:00 D | 22:30 D |
| threadsB | Threads text | 13:00 D | 23:30 D |
| carPM | Instagram carousel | 15:30 D | 02:00 D+1 |
| threadsD | Threads text | 16:30 D | 03:00 D+1 |
| reel2 | Instagram Reel | 17:30 D | 04:00 D+1 |
| carousel | Instagram carousel | 19:00 D | 05:30 D+1 |
| threadsC | Threads text | 20:30 D | 07:00 D+1 |
| threadsE | Threads text | 22:00 D | 08:30 D+1 |

All 10 of a day fall between 19:00 IST and 08:30 IST next morning, so when the daily run fires at 10:47 IST the previous
day is fully sent and the 10-post Buffer cap is free for the next day.

## Week 1 (NY 14 to 20 Dec) is already built
campaign/growth-week-2026-12-14/manifest.json lists all posts (35 original + 29 extras added 15 Dec by src/extra.py and
src/manifest_extra.py) with text, dueAt, media and Buffer status. The NY 15 Dec carAM slot was already past and has no post.
Original Reel videos are already uploaded to Buffer (buffer_asset_id); reel2 videos: upload video_url with Buffer upload_asset (url).
Carousel images: upload each image_urls entry with Buffer upload_asset (url).

## Daily run (scheduled task, 10:47 IST)
1. Competitor check (owner's standing rule): ~5 searches on family-history / memory-keeping accounts (Storyworth, Remento,
   genealogy creators): hooks, formats, hashtags. Notes with links in posts/DATE/competitors.md. Use them to tweak today's hooks only.
2. Buffer list_posts: scheduled/draft/sending/error, and sent for the last 7 days. Count scheduled (cap 10).
3. For every manifest post with dueAt from now until 10:30 IST tomorrow (that is, today's IST date 19:00 to tomorrow 08:30, one NY day) that is not yet scheduled: if it is a draft, edit_post
   saveToDraft false + mode customScheduled + its dueAt; if not created, create it with customScheduled. Never exceed 10
   scheduled; drop nothing silently. Skip any whose dueAt has passed. Update manifest buffer_status/buffer_post_id and push.
4. Duplicate guard: no post whose first 60 letters or media match a post sent or scheduled in the last 7 days on that channel.
5. After 20 Dec: build the next day's 10 posts (IG 2 Reels + 3 carousels, Threads 5 text-only) in the same series with src/week.py and src/extra.py as the templates (new hooks, new surname
   angles, series C switches to after-Christmas), add them to a new manifest, push, then schedule as above.
6. Monday: add a short weekly report (followers if visible, views, likes, shares, best post) from Buffer metrics.
