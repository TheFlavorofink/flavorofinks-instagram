# Run 2026-12-17 (scheduled, 10:47 IST)

All 10 posts for New York day 17 Dec (manifest d4) are scheduled in Buffer (customScheduled, automatic). Before this run Buffer had 0 scheduled posts, so the total is now exactly 10.

| IST | Slot | Channel | Post | Buffer id |
|---|---|---|---|---|
| 17 Dec 19:00 | carAM | IG carousel (7) | What to write in a letter to your grandkids | 6b237149f2e4ce8c6e60e0a7 |
| 17 Dec 19:30 | threadsA | Threads | -son and -ez mean the same thing | 6b2371499e2b71323a18d506 |
| 17 Dec 22:30 | reel | IG Reel | Anderson, Martinez, Gonzalez = "son of" | 6b23714a9e2b71323a18d507 |
| 17 Dec 23:30 | threadsB | Threads | The questions get harder to ask every year | 6b23714adf101201b0d58e50 |
| 18 Dec 02:00 | carPM | IG carousel (10) | Last name quiz: Taylor, Moore, Brown, Wilson | 6b23717bdf101201b0d59e50 |
| 18 Dec 03:00 | threadsD | Threads | The stained recipe card | 6b23717c4de1011d29fc1594 |
| 18 Dec 04:00 | reel2 | IG Reel | Ask your dad these 3 questions | 6b23717c9e2b71323a18df9e |
| 18 Dec 05:30 | carousel | IG carousel (7) | PDF to gift how-to, shipping cutoffs (the only carousel with a product line) | 6b23719a9e2b71323a18ea33 |
| 18 Dec 07:00 | threadsC | Threads | A printed PDF in a binder is a real gift (the only gift/product post on Threads) | 6b23717db22d0a9fb24bb129 |
| 18 Dec 08:30 | threadsE | Threads | One thing you know about a great-grandparent | 6b23717ddf101201b0d59eff |

Edits made before scheduling:
- carAM: I cut the product line ("The Family Story has 6 letter pages...") so the product is in only 1 of the 3 carousel captions. The end slide still shows the books and the price.
- carousel: the hook now includes the date I checked, "(USPS Priority Mail: Dec. 18)", from the USPS 2026 release.
- threadsB: I added the closing question "Which one are you still putting off?"
- I wrote alt text for all 24 carousel images, using the slide text in src/extra.py and src/week.py.

Checks:
- Duplicate guard passed: no post's first 60 characters or media match anything sent or scheduled on the same channel in the last 7 days.
- I reviewed one contact sheet (3 carousels plus frames from both Reels). Everything was ivory and navy, set in Cormorant, on brand.

Issues found in Buffer (I left them untouched):
- All 3 Instagram carousels from NY 16 Dec (6b2220263bd148c2c9ae2d9a, 6b2220417015302f331dca80, 6b2220503926306790436c6e) show the Buffer error "Instagram flagged this post as potential spam". Buffer also lists each one as published on Instagram 1 to 8 minutes after its slot (network posts). That makes 5 carousels with this error in 2 days. Reels and Threads posts are not affected.
- 1 Threads post from NY 16 Dec failed with Buffer's "unknown error" and was not published: 6b2220421052e0dcc41bc03b, "Unpopular opinion: the family group chat is not a family archive". I did not retry it, because adding it would take the day past 10 posts.
