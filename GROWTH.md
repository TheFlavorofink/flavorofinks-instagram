# Growth plan, from 14 Dec 2026 (owner handed full control to Claude on 13 Dec 2026)

This file overrides PLAN.md and TEAM.md for what gets posted. BRAND.md still rules the look.

## Why the change
Buffer stats 4 to 13 Dec: about 100 posts, almost all with 0 likes, 0 comments, 0 shares; Reels 0 to 6 views.
The account posted ~10 a day across two different niches (women's journaling prompts + family history books),
often the same caption on Instagram and Threads at the same minute. That reads as spam and confuses who the account is for.

## The new rules
- ONE niche: family history and family names (The Family Story, plus Mom & Dad books). Journaling-prompt posts are paused.
- 5 posts a day: Instagram 1 Reel + 1 carousel, Threads 3 text posts. No Instagram Stories until the account has 100 followers.
- Three repeating series, all built to be SENT to someone:
  A. "What your last name means" (Reels, one surname trio per day; carousels on name types). Ends "Send this to a [Name]".
  B. "Ask them before it's too late" (question carousels for Grandma, Grandpa, parents, four generations).
  C. "No-ship gift" until 24 Dec (print-at-home how-to, shipping cutoffs). From 26 Dec: "Fill it in together" / New Year family interview.
- Ads stay a small share: the product appears on the last slide and in one caption line; at most 1 Threads post in 3 mentions it.
- Captions: hook with keyword first, one useful line, price line (PDF $14.99; hardcover on Amazon only Smith, Williams, Brown, Johnson),
  "Click the link in the bio.", then "Send this to ...", max 5 hashtags, never "#1" style numbers.
- Never the same text on Instagram and Threads. No invented facts or numbers. Surname meanings only from the sources listed in
  campaign/growth-week-2026-12-14/src/week.py (FamilySearch, HowStuffWorks, FamilyEducation, Fort Lewis College); say "debated" where it is.

## Daily slots (New York day D, Buffer times in Asia/Kolkata)
| Slot | New York | Buffer (IST) |
|---|---|---|
| Threads A | 09:00 D | 19:30 D |
| Instagram Reel | 12:00 D | 22:30 D |
| Threads B | 13:00 D | 23:30 D |
| Instagram carousel | 19:00 D | 05:30 D+1 |
| Threads C | 20:30 D | 07:00 D+1 |

## Week 1 (NY 14 to 20 Dec) is already built
campaign/growth-week-2026-12-14/manifest.json lists all 35 posts with text, dueAt, media and Buffer status.
Reel videos are already uploaded to Buffer (buffer_asset_id). Carousel images: upload each image_urls entry with Buffer upload_asset (url).

## Daily run (scheduled task, 10:47 IST)
1. Competitor check (owner's standing rule): ~5 searches on family-history / memory-keeping accounts (Storyworth, Remento,
   genealogy creators): hooks, formats, hashtags. Notes with links in posts/DATE/competitors.md. Use them to tweak today's hooks only.
2. Buffer list_posts: scheduled/draft/sending/error, and sent for the last 7 days. Count scheduled (cap 10).
3. For every manifest post with dueAt in the next 44 hours that is not yet scheduled: if it is a draft, edit_post
   saveToDraft false + mode customScheduled + its dueAt; if not created, create it with customScheduled. Never exceed 10
   scheduled; drop nothing silently. Skip any whose dueAt has passed. Update manifest buffer_status/buffer_post_id and push.
4. Duplicate guard: no post whose first 60 letters or media match a post sent or scheduled in the last 7 days on that channel.
5. After 20 Dec: build the next day's 5 posts in the same series with src/week.py as the template (new hooks, new surname
   angles, series C switches to after-Christmas), add them to a new manifest, push, then schedule as above.
6. Monday: add a short weekly report (followers if visible, views, likes, shares, best post) from Buffer metrics.
