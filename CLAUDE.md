# Daily run: The Flavor of Inks Instagram autopilot

This repository publishes 4 posts a day to Instagram @theflavorofinks and to Threads through Buffer:
the daily carousel at 08:00 New York time plus 3 light posts (Instagram stories, Threads texts) at 03:00, 13:00 and 20:00,
and an Instagram Reel at 11:00 on Mondays, Wednesdays and Fridays. Monthly challenge files in content/ set the daily themes.
When a run is started with "Run today's Instagram post", follow this runbook.

1. `bash setup.sh` installs the brand fonts. Then work out DATE, today's date in America/New_York (YYYY-MM-DD).
   If `posts/<DATE>/` already holds a `buffer_post_id` entry in content/log.json, stop: today's post is already scheduled.
   If `posts/<DATE>/` already has finished slides, caption and alt text that passed QA, skip ahead to the Social Media Manager.
2. Run the four specialists **in order**, each as its own subagent. Give each one its full section of TEAM.md plus
   BRAND.md and PLAN.md, and tell it the DATE. Wait for each to finish before starting the next.
   1. Content Strategist → posts/<DATE>/brief.json
   2. Copywriter → spec.json, caption.txt, threads.txt, alt_text.json, light.json (+ reel.json on Reel days)
   3. Graphic Designer → slide_N.jpg, story_N.jpg (+ reel.mp4 on Reel days), design_report.md
   4. Social Media Manager → quality gate (qa.json, every score ≥ 8), QA, push to GitHub, schedule all posts in Buffer (see TEAM.md), log
3. Owner rules: never change BRAND.md, the weekly mix, colours, fonts or layout code without the owner's approval.
   If a step fails after one retry, do not post. Write posts/<DATE>/FAILED.md, push it, and end the run with a clear
   one-line failure summary.
4. End every run with a two-line summary: what was scheduled (topic and time), or what failed.
   On Mondays, add the weekly growth report (content/reports/<DATE>.md) after the summary so the owner gets it in the notification.

Git: commit to `main` with a short message and push with `git -c push.negotiate=true push origin main`.
Buffer: organization and Instagram channel ids are in content/config.json. Never guess ids.
