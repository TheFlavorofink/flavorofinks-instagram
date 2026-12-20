# 3-month journaling plan: 21 Dec 2026 to 20 Mar 2027

Personal journaling content only (owner's rule of 18 Dec 2026): prompts, gratitude, habits, New Year,
self-reflection. No books, book titles, surnames, family-history angles, shop links, prices or
"link in bio". Threads posts are text only (15 Dec 2026). Look: ivory and navy, Cormorant Garamond /
Jost / Caveat, brass frame, blush only as an accent, never burgundy.

## What a day holds (New York day D, times IST = Buffer account timezone)

| IST slot | post |
|---|---|
| D 19:00 | Instagram carousel A (8 slides, 1080x1350) |
| D 19:30 | Threads text A |
| D 22:30 | Instagram Reel A (1080x1920, ~15 s silent text Reel) |
| D 23:30 | Threads text B |
| D+1 02:00 | Instagram carousel B |
| D+1 03:00 | Threads text C |
| D+1 04:00 | Instagram Reel B |
| D+1 05:30 | Instagram carousel C |
| D+1 07:00 | Threads text D |
| D+1 08:30 | Threads text E |

Plus 3 Pinterest pins a day (1000x1500), one made from each carousel, with title, description and board
("journal prompts" for prompt lists and fill-in pages, "journaling" for how-tos).

## Files

- `weeks/wNN-YYYY-MM-DD.txt`: all the writing, 13 weeks, one block per day (format in `tools/plan.py`).
- `tools/plan.py`: loads and checks the plan (3 carousels, 2 Reels, 5 Threads a day; no duplicate
  Threads posts or caption hooks; banned words such as surnames, Gumroad, Amazon, link in bio).
  Builds captions with rotating calls to action and 3 or 4 rotating hashtags.
  `python3 campaign/3-month-plan/tools/plan.py` prints the date range and any problems.
- `tools/render_day.py DATE ...`: renders that day's slides, Reels, pins and `_contact.jpg` into
  `media/DATE/`, plus `media/DATE/manifest.json` (slots, captions, alt text, files, pins,
  `buffer_post_id`).
- `schedule.json`: one line per day: rendered, scheduled, Buffer ids.

Media is rendered a day or two ahead by the daily autopilot (about 5 MB a day), not all at once,
so the repository stays small.

## Buffer limits

Buffer's free plan allows 10 scheduled posts per channel (Buffer FAQ, checked 20 Dec 2026), so
Instagram and Threads can each hold about two days ahead. The daily run tops each channel back up to
10 from this plan. Pinterest can hold 10 pins once Buffer shows the boards.
