# Posting robot

Posts the stored content to Instagram and Threads through Buffer. It runs on GitHub's computers, so it needs neither
Claude nor your phone.

**This folder → robot (4 times a day) → Buffer (next 3 days) → Instagram and Threads**

## Every day it posts (India time)

From 24 December 2026 (owner decision): 3 Reels and 1 carousel on Instagram.

- Reels at 3:30 AM, 6 AM and 10:30 PM.
  - 1 January to 31 March 2027: the 270 new Reels (list, captions and credits in `campaign/reels-2027/`).
  - 1 April to 17 June 2027: the earlier Reels.
- One carousel at the time in that day's `times.txt` and 5 text posts on Threads (5:30 AM, 7 AM, 9 AM, 7:30 PM and
  11:30 PM), until 21 March 2027. After that the day folders have Reels only.
- Stories are not posted by the robot, because their stickers can only be added in the Instagram app. The pictures are
  `story-1.jpg` to `story-3.jpg` in the day's folder on the branch `post-media`.

## Switch it on or off

GitHub > **Actions** > **Posting robot** > **Run workflow** > choose, then press the green button:

| Choice | What happens |
|---|---|
| Practice (send nothing) | Checks all days and shows what it would add to Buffer |
| Turn ON | Starts posting and keeps going every day |
| Turn OFF | Adds nothing more. Posts already waiting in Buffer still go out, unless you delete them in Buffer |
| Fill Buffer now | Does the next run right away (only when it is ON) |

Editing `SWITCH.txt` to `ON` or `OFF` does the same.

## One-time setup

1. Open <https://publish.buffer.com/settings/api>, tab **Personal Access**, **+ New Key**. Leave every permission ticked and
   choose **1 year**. Press **Generate API Key**, then **Copy key**.
2. Open <https://github.com/TheFlavorofink/flavorofinks-instagram/settings/secrets/actions/new>. Name: `BUFFER_API_KEY`.
   Secret: paste the key. Press **Add secret**. Never put the key in a file or a chat, because this repository is public.
3. Run **Practice**, then **Turn ON**.

## Where things are

- `days/DATE/` has the words: `carousel.txt`, `reel.txt`, `threads.txt`, `alt-text.txt` and `times.txt`. Edit them on GitHub
  any time before the robot has added that day to Buffer (3 days before). After that, edit the post in Buffer.
- Extra posts of the same day: `carousel-2.txt` with `alt-text-2.txt`, `carousel-3.txt` with `alt-text-3.txt`, `reel-2.txt`,
  and posts 4 and 5 in `threads.txt`. The robot posts them when `times.txt` has the lines `carousel 2:`, `carousel 3:` and
  `reel 2:`. A day without the line `carousel:` or `threads:` simply has no such post. Put `# ` in front of a line to switch that post off, and take the `# ` away to switch it on again. The extra
  carousels of 24 December to 6 January are off this way (a test: carousels reached almost nobody). To keep them off for
  longer, do the same in later days before 4 January, because the robot works 3 days ahead.
- Branch `post-media`, folder `DATE/` has `slide-1.jpg` and so on, `reel.mp4` and the Story pictures. The extra posts use
  `c2-slide-1.jpg`, `c3-slide-1.jpg` `reel-2.mp4` and `reel-3.mp4`.
- `videos.json` says where the new videos are stored. The robot copies them to `post-media` once and then leaves them alone.
- To skip a day, delete its folder in `days/`. To add a day, add both folders with the same file names.
- `STATUS.md` shows the last run. `posted.json` is the robot's memory. Do not edit it.
- `settings.json`: how many days ahead, and which kinds of posts are on.

## Safety

- It never goes over Buffer's free limit of 10 waiting posts per channel.
- It checks both its own memory and Buffer before adding a post, so nothing goes out twice.
- A failed post is tried again in the next run. If its time has passed, it is left out.
- When something is wrong, it opens an issue called "Posting robot needs your help", and GitHub tells you by email.
- The older jobs no longer post to Instagram or Threads: `autopilot.yml` has no schedule, and the daily Claude task only
  does Pinterest.

The stored content runs from 22 December 2026 to 21 March 2027. (On 22 December the posts first planned for 21 March were moved to 22 December, and the last day, 22 March, to 21 March. Do not rebuild those two folders with build_days.py.) The robot warns you 7 days before it ends.

For developers: `python3 autopost/test_autopost.py` runs everything against a pretend Buffer.
`build_days.py` made the day folders from the output of `campaign/upgrade-90/people/`.
`campaign/upgrade-90/extra/` made the 5 extra posts a day.
