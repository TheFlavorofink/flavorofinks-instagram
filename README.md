# The same 90 days, in the watercolour look with drawn people

23 December 2026 to 22 March 2027. The hooks, slide texts, captions, Stories, Threads and Reel scripts are the same as in the museum version. Only the pictures and lettering changed.

**Nothing here is scheduled or published. It waits for your approval.**

## The look
- Ivory paper, script headlines, handwritten notes, loose washes in navy, blue, blush, sage and gold.
- Watercolour drawings of people of many ages and skin tones, with an object that fits the day's topic.
- One wavy ink line runs under every slide.
- Reels begin as pen drawings and fill with colour while the voice speaks.
- The real journal covers and pages stay on the days about your journals.

## What is where
- `2026-12` to `2027-03`: one folder per day with Carousel, Reel, Story, caption, Threads and checklist.
- `Content-Calendar`: the calendar and tracker. File names are the same in both versions, so it works for both.
- `LICENCES.md`: where the drawings, fonts, voice and music come from.
- The guides, templates and highlight covers are in the museum version, in the project folder `content-upgrade-90`. They show the museum look.

## Where the files are kept
- Text and code: `campaign/upgrade-90/` on the main branch. This look is in `campaign/upgrade-90/people/`.
- Pictures and videos: branch `media/upgrade-90-people`, and the project folder `content-upgrade-90-people`.
- Museum version: branch `media/upgrade-90`, and the project folder `content-upgrade-90`.

## Change a post
1. Text: edit `campaign/upgrade-90/content/days_*.txt`. Picture: edit the day's line in `people/scenes.txt`.
2. In `people/`: `node raster.js NODE_MODULES RAW` (needs the npm packages react-peeps 0.1.10 and react-open-doodles 1.0.5), `python3 props.py`, `python3 assets.py`, `python3 scenes.py N`.
3. `python3 render.py N`, `python3 stories.py N`, `python3 reel.py N`, then `python3 package.py MUSEUM_FOLDER`.
