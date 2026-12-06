# CURRENT SCHEDULE (owner decision 2026-12-06, supersedes any older text below)
The owner split Buffer's 10 daily posts: 4 for this journaling autopilot, 6 for the Family Story surname-book campaign (run by hand from the project's campaign thread, not by this runbook).
Autopilot per day, on BOTH Instagram and Threads: 1 carousel + 1 Reel = 4 posts. New York times:
- 07:30 carousel (the challenge file's Day N/31), automatic. IST 18:00.
- 09:00 Reel 1 ("Journal with me"), automatic on both apps. IST 19:30.
- Reel 2, Reel 3 and the 18:00 story + Threads text are PAUSED (owner decision 2026-12-06). Do not make or schedule them.
- Campaign slots, NOT for the autopilot (New York): 11:00 Reel, 12:00 Threads text, 13:00 carousel, 16:00 Reel, 18:00 story, 19:00 Threads text.
- Buffer free plan holds at most 10 scheduled posts: the autopilot schedules only its 4 for one day, never further ahead, and never deletes campaign posts.
The Reel rules below now apply to Reel 1 only (Reel 2 and Reel 3 are paused).
REELS ARE STOCK-FOOTAGE REELS, NOT carousel-to-video. Each Reel is a real free video clip edited to our niche. They must differ from the carousel and from each other:
different topic, prompt, hook type (content/hooks.json) and clip.
  Reel 1 = "Journal with me / write this tonight": a clip of hands writing, tea, candle, cozy desk + a prompt.
  Reel 2 = relatable or storytime text-on-video ("POV", "things nobody tells you", a tiny story) with a strong hook.
  Reel 3 = FAMILY LEGACY MEMORY: a clip of an older woman's hands, an old photo album, a family table, a kitchen, or a family walking;
    text = one question to ask a mother/father/grandparent, or a memory to preserve ("Questions to ask your mum before it's too late").
    Do NOT mention or show The Family Story books and do not imply a link yet; only the idea of recording family memories. Never use real people's names.
Copywriter writes posts/<DATE>/reels.json: a list of 3 objects {"n","pexels_query","hook" (7 words or fewer),"lines" (1-3 short on-screen lines, each under 40 chars),
"cta" (under 30 chars, e.g. "Save this for tonight"),"caption" (hook first, under 120 words, 3-5 hashtags incl. #theflavorofinks),"alt","hook_type"}.
Finding and editing clips (Social Media Manager; no shell downloads possible, everything runs in Cloudinary):
 1. Find a clip: WebSearch with allowed_domains ["pexels.com"], query = pexels_query. Choose a page whose result says portrait 9:16 (or 16:9 only if the subject is centred), 6 seconds or longer,
    no visible text, logos, brand names or watermark. The Pexels licence is free for commercial use with no attribution. Take the numeric id at the end of the page URL. Never use clips from any other site.
 2. Ingest: Cloudinary upload-asset, resource_type "video", file "https://www.pexels.com/download/video/<ID>/", public_id "flavorofinks/stock/pexels_<ID>", overwrite false.
    Reuse an id already in content/stock_used.json only after 14 days; append each id used there.
 3. Edit with Cloudinary transform-asset (resourceType "video"); it returns the derived secure_url, which is the final video. Pattern (percent-encode text; a comma is %252C, a slash %252F, ? %253F):
    so_<start>,eo_<end>/c_fill,w_1080,h_1920/e_saturation:-12/e_brightness:-18/l_text:Georgia_76_bold_center:<HOOK>,co_white,w_900,c_fit/fl_layer_apply,g_center,y_-250,so_0,du_3/l_text:Georgia_60_center:<LINE>,co_white,w_880,c_fit/fl_layer_apply,g_center,y_0,so_3,du_4/l_text:Georgia_56_bold_center:<CTA>,co_white,w_880,c_fit/fl_layer_apply,g_center,y_250,so_7,du_3/l_audio:flavorofinks:music:track_NN/fl_layer_apply,so_0,du_9/q_auto/f_mp4
    NN = the track number (01-08): use a different track for each of the 3 Reels, and none used in the previous day's Reels (read content/log.json "music_tracks"; record today's as "music_tracks"). Optional faster cut (tested): after the first clip's `so_0,eo_4/c_fill,w_1080,h_1920`, add a second clip with `l_video:flavorofinks:stock:pexels_<ID2>/so_0,eo_4/c_fill,w_1080,h_1920/fl_layer_apply/fl_splice` (ingest ID2 first); then the e_saturation, text and audio layers follow. Use it for Reel 2. Total length 9-12 seconds, motion from the first frame, text on screen from second 0, and the final line should make people save or send. Total length 9-10 seconds (so_ 0 or a later start, eo_ about 10). The result must be width 1080, height 1920 and under 20 MB; if not, fix and retry once. Use one text layer per line with the timing so_ shifted for each line.
 4. Schedule: Instagram reel (schedulingType "automatic", mode "customScheduled", metadata.instagram {type "reel", shouldShareToFeed true}), text = caption; Threads: automatic, same video, caption without hashtags.
FALLBACK per Reel (no usable clip, ingest or edit failed after one retry): make that Reel the animated style with `python3 reel.py` (posts/<DATE>, posts/<DATE>/reel2, posts/<DATE>/reel3 with their own reel.json) and post it automatically on both apps; say so in the summary.
The old AI-clip Reel is retired. Family Legacy content now: Reel 3, plus the story and Threads text on 4 days a week; the carousel stays the daily challenge.
The Family Story books are now promoted by the separate campaign (6 slots above). The autopilot itself still does not promote a Family Story book.

# Content plan

## Daily schedule (from 2 Dec 2026: 4 posts a day on Instagram and 4 on Threads)
All times are New York time (America/New_York); the run converts them to Buffer's +05:30 (India) time.
| Slot (NY) | Instagram | Threads | Who it reaches |
|---|---|---|---|
| 08:00 | **Morning carousel** (the main post: challenge day / weekly rhythm) | Same carousel | US morning, UK lunchtime |
| 11:00 | **Reel** | Same Reel as a video post | US late morning, UK afternoon |
| 13:00 | **Story** | **Text post** (a short prompt or question) | US lunchtime, UK evening |
| 19:00 | **Evening carousel** (see rotation below) | Same carousel | US evening, Australia late morning |
- The daily run starts mid-morning India time and schedules all 8 posts for that New York date in one go.
- Buffer's free plan holds at most 10 scheduled posts at once; one day is 8, so never schedule further ahead.
- The story alternates: Mon/Wed/Fri/Sun a "share" frame pointing to the morning carousel; Tue/Thu/Sat a "note" frame with a fresh prompt.

## Evening carousel rotation (posts/<DATE>/evening/)
A second, lighter carousel (5–6 slides) that never repeats the morning one. Same brand look; no challenge badge.
| Day | Evening carousel |
|---|---|
| Monday | Journaling tips: one small how-to |
| Tuesday | Prompts on a different pillar from the morning |
| Wednesday | Journal ideas: lists, layouts and things to write about |
| Thursday | Prompts: gratitude or self-kindness |
| Friday | Tips: habits and making journaling stick |
| Saturday | Family stories: questions to ask your mum, dad or grandparents (value first; may mention The Family Story on the last slide) |
| Sunday | Weekly reset: 4–5 short prompts to close the week |
Selling stays rare: never more than 1 in 4 posts a week may sell.

## Reels (every day, 11:00 New York, Instagram and Threads)
- About 11–12 seconds, with original soft music made by reel.py. Two styles:
  - **Tuesday, Thursday and Saturday: classic** (hook scene, then a prompt on a taped note, then "save this / follow").
  - **Monday, Wednesday, Friday and Sunday: "Journal with me"** (`"style": "journal_with_me"`): a hook, then a handwritten
    sample answer appearing line by line under the prompt, then "your turn". See brand/reels/sample_journal_with_me.json.
- Reels are for reaching new people: the hook must work for someone who has never seen the page.

## Deep question Sunday
- Every Sunday, one prompt is posed as **the deep question of the week** for answers in the comments.
- It is the morning carousel's last prompt slide (labelled "This week's deep question"), the caption's closing question,
  and the Sunday Threads text.
- Deep means personal and meaningful but safe to answer in public, for example
  "If you could keep one ordinary day from this year forever, which would it be?" Never about trauma, health or loss.

## Gift seasons (content/calendar-2027.json)
- From each season's ramp_start to its date, the Saturday promo features the matching books, and the Saturday evening
  carousel uses the gift angle. Never more than 1 in 4 posts may sell. In December 2026, the challenge file already covers this.

## Monthly challenges (active challenge files in content/)
- If content/challenge-<YYYY-MM>.json exists for the post's month, follow its day themes and rules. They override the topic choice,
  never the weekly post type. December 2026: "31 Days of Gentle Journaling" (#31gentledays).

## Weekly rhythm (by the New York weekday of the post date)
| Day | Post type | Pillar |
|---|---|---|
| Monday | Prompts | Monday reset: intentions, fresh starts, gentle planning |
| Tuesday | Tips | How to journal: starting, habits, methods, beating the blank page |
| Wednesday | Prompts | Self-love & confidence |
| Thursday | Tips | Journal ideas: layouts, lists, trackers, creative techniques |
| Friday | Prompts | Gratitude & joy |
| Saturday | Book promo | One book from content/books.json, shown as a gift or a treat |
| Sunday | Prompts | Weekly reflection & rest |

Mix: 4 prompt posts, 2 tip posts, 1 promo a week. Change the mix only with the owner's OK.
If no book in content/books.json is ready (status "live" with an Amazon link and a cover image), Saturday becomes a tips post.

## Hooks on tip days
- Tip-day covers use curiosity hooks that promise an answer, e.g. "Why most people quit journaling by week two",
  "The 2-minute journal habit that actually sticks", "Stop writing 'dear diary'. Try this instead". Always deliver
  the answer inside the carousel, with no clickbait and no fear or shame.

## Slide recipes
- **Prompts:** cover + 5 prompts + closing CTA slide = 7 slides.
- **Tips:** cover + 4–5 tips (each with a short taped "try this" note) + CTA = 6–7 slides.
- **Promo:** cover + 1 book slide + 2–3 prompts or tips from the book's theme (value first) + CTA = 5–6 slides.
  The book slide is never the cover. Lead with value, then show the book.

## Seasonal calendar (use the next 10 days when choosing angles)
- Late Dec: year-end reflection, rest, holidays, New Year's Eve intentions. Promote New Year journals.
- Jan: fresh starts, word of the year, gentle goals (anti-hustle). Promote New Year journals.
- Early Feb: self-love, Galentine's (Feb 13), Valentine's (Feb 14). Promote women's journals and the couples journal.
- Mar 8: International Women's Day. Mothering Sunday (UK, March) and Mother's Day (US/CA/AU, 2nd Sunday of May): promote The Family Story as a gift.
- Father's Day (3rd Sunday of June in US/UK/CA; September in AU): Family Story gift angle.
- Aug–Sep: back-to-routine, autumn reset.
- Oct: Canadian Thanksgiving (2nd Monday). Nov: US Thanksgiving (4th Thursday), gratitude month, start of gift season.
- Check exact dates with a quick web search when a date matters.

## Topic bank (starting ideas; never repeat a topic within 60 days or a prompt ever)
Prompts: ending the year softly · word of the year · letting go · who I'm becoming · tiny joys ·
morning pages for busy women · confidence after a hard week · boundaries that protect my peace ·
being my own best friend · little wins this week · what rest looks like for me · friendships I'm grateful for ·
the woman I was 5 years ago · slowing down Sunday · my comfort list · body kindness (no weight/diet talk) ·
dreams I've put on hold · what home means · the lessons my mother/grandmother taught me · seasons of change ·
career without burnout · creativity I miss · forgiveness · courage in small steps · a love letter to future me.
Tips: how to start journaling · 5-minute journaling · what to write when you don't know what to write ·
gratitude lists that don't feel forced · journaling before bed · morning vs evening journaling ·
how to keep a journal habit · journal ideas for a new notebook · list journaling · letters you'll never send ·
mood tracking with colours · memory keeping · prompts for when you feel stuck · how to journal for a calmer mind (no medical claims) ·
journaling with a cup of tea ritual · how to use a guided journal · reading journal ideas · travel journal ideas · recipe memory journal ideas.

## Caption formula (written by the Copywriter)
1. **Story first.** Open with a 2–3 line moment she recognises, written in the second person ("You finally sit down
   at 10pm. The house is quiet. Your mind isn't."). Specific, sensory and ordinary; never dramatic or sad.
2. Then the hook plus the main search keyword, e.g. "Here are 5 journal prompts to end the year softly 🌸", and one
   keyword-rich sentence (journal prompts / journaling for women / self-care journaling / guided journal).
   Instagram search reads captions, so keep the keywords within the first four lines.
3. 1–3 short warm lines about why this matters.
4. Call to action: "Save this for tonight and send it to a friend who journals." Promo posts add "Find it on Amazon, link in bio."
5. A question to invite comments, e.g. "Which prompt are you starting with? 1–5 👇"
6. Exactly 5 hashtags: #theflavorofinks + 2 niche + 2 topic tags.
- Keep the caption under 150 words. Instagram allows 5 hashtags at most.

## Hashtag bank
Niche: #journalprompts #journalingforwomen #journaling #journalingprompts #guidedjournal #journalinspo #journalingtips #journalideas
Topic: #selfcarejournal #selflovejournal #gratitudejournal #reflectionjournal #newyearjournal #morningpages #slowliving #intentionalliving #familyhistory #giftsforher
Always: #theflavorofinks


## 30-day growth sprint (owner-approved 2026-12-02): Reels-heavy organic
Goal: grow from under 50 followers as fast as honestly possible. Reels reach non-followers, so they carry the growth.
- TWO Reels a day: Reel 1 at 11:00 New York (Instagram + Threads), Reel 2 at 16:00 New York (Instagram only, saved in
  posts/<DATE>/reel2/ with its own reel.json; build with `python3 reel.py posts/<DATE>/reel2`). Reel 2 is a different
  idea and style from Reel 1, built to be sent to a friend ("send this to the friend who needs it").
- Reel hook rules: the first 1.5 seconds must stop a stranger. On-screen hook of 7 words or fewer, about the viewer
  ("If you've never journaled, start here", "Write this when you can't sleep", "3 prompts for a heavy heart").
  Never start with the brand name. One idea per Reel. Last scene asks for a save or a share, then follow.
- Rotate 4 hook types across the week: relatable feeling, simple how-to, "send this to someone who...", before/after (blank page to filled page).
- Carousels: curiosity cover (numbers, "stop doing X"), a share line on the last slide, caption ends with one easy question.
- Monday report also lists: followers gained, best 3 posts by reach, best hook type, and what to repeat next week.
- Owner daily habit (not automated): 15 minutes of genuine comments on 10 big journaling / women's wellness accounts, and reply to every comment.


## Viral content system (owner-approved 2026-12-02; stays in the journaling-for-women niche)
Content pillars (rotate; never the same pillar twice in a row in the same slot):
1. Gentle prompts (the challenge and the 5-prompt carousels). 2. Relatable "this is me" moments. 3. Self-worth and starting again.
4. Thought-provoking questions for comments. 5. Journal-with-me and page reveals (soothing, visual). 6. Seasonal rituals (December, New Year, Sundays).
7. Tiny stories and letters (e.g. "a letter to the woman who is always strong"). 8. Honest behind-the-scenes of the brand (only real facts; no
fake sales, reviews or numbers).
Mix: at least 70% pillars 1-7 for value, feeling and participation; selling only when a live book exists in content/books.json.
Hooks: pick a hook TYPE from content/hooks.json each day (read it once), write a fresh hook in that mechanism, and record `hook_type`
for each post in content/log.json. Reel 1 and Reel 2 must use different hook types.
Sharing: write so sharing feels natural ("send this to the friend who looks after everyone"). Never "comment YES to go viral" and never fake
urgency, fake testimonials, fake numbers or follow-for-follow tricks. No buying followers, pods or bots.
Testing lab (weekly): the Monday report compares hook types, Reel styles (classic vs journal_with_me), Reel 1 vs Reel 2, and carousel types by
reach, shares, saves and follows (use Buffer get_aggregated_post_metrics if available, otherwise say "metrics needed from owner"), names the
top 3 and bottom 3 posts, explains why, and sets next week's: stop / continue / scale, with 5 fresh variations of the best mechanism.
If the first 7 days are weak (little reach beyond followers), change hooks and first frames before changing the topic.

## Algorithm rules (see content/playbook.md; read it once per run)
- Optimise for watch time, sends and saves. Every caption: main keyword in the first sentence, ONE easy question or send-line at the end, at most 5 hashtags (1-2 broad, 1-2 medium, 1 niche, always #theflavorofinks), alt text on every image.
- Every Reel: movement and on-screen hook from the first second, delivers exactly what the hook promises, readable on mute, 9-12 s.
- Carousels: 7-9 slides (9 only if designer.py --check passes), cover hook plus a last slide that asks the reader to send it to a specific friend.
- Monday report adds: 3-second retention or skip rate, average watch time, sends and saves per post, non-follower share of reach, best and weakest time slot, and whether to trim one daily Reel slot.
