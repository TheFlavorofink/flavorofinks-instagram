# Run 2026-12-18 (scheduled, 10:47 IST)

All 10 posts for New York day 18 Dec (manifest d5) are scheduled in Buffer (customScheduled, automatic). Buffer had 0 scheduled posts before this run; it now has exactly 10.

| IST | Slot | Channel | Post | Buffer id |
|---|---|---|---|---|
| 18 Dec 19:00 | carAM | IG carousel (7) | How to label old family photos | 6b24c32e9ad967ec1ef30a0c |
| 18 Dec 19:30 | threadsA | Threads | Lopez = "son of Lope", Latin lupus, wolf | 6b24c32e1944729d88af2969 |
| 18 Dec 22:30 | reel | IG Reel | Lopez, Hernandez, Jackson meanings | 6b24c32f4487d8c96923b754 |
| 18 Dec 23:30 | threadsB | Threads | Ask your mom what she wanted to be at ten | 6b24c32f9ad967ec1ef30a0e |
| 19 Dec 02:00 | carPM | IG carousel (7) | What's inside a family history book (the only product carousel) | 6b24c32f9ad967ec1ef30a0f |
| 19 Dec 03:00 | threadsD | Threads | Label the back of your photos | 6b24c3424487d8c96923b879 |
| 19 Dec 04:00 | reel2 | IG Reel | How to interview your family at Christmas dinner | 6b24c3429ad967ec1ef30ce4 |
| 19 Dec 05:30 | carousel | IG carousel (8) | Questions for your parents, from before they were Mom and Dad | 6b24c343c0c7ba1de17b373d |
| 19 Dec 07:00 | threadsC | Threads | Things you can't buy back later | 6b24c3439ad967ec1ef30ce5 |
| 19 Dec 08:30 | threadsE | Threads | What did your grandparents call each other? | 6b24c3434487d8c96923b884 |

Edits made before scheduling:
- carAM: cut the product line ("The Family Story has 20 photo spaces...") so only 1 of the 3 carousel captions mentions the product. The end slide still shows the books and price.
- carousel: cut "Number 4 is the one people tell us they wish they had asked sooner" (an unsupported claim) and the product paragraph. Replaced with "You've heard the stories about you. Start with number 4: what were they scared of the year you were born?" (matches the slide text).
- threadsA: "Lopez comes from the Latin word for wolf" was loose. It now reads: Lopez means "son of Lope", and Lope comes from Latin lupus, wolf (the source line in src/week.py).
- Wrote alt text for all 22 carousel images, from the slide text in src/extra.py and src/week.py (stored in manifest alt_text).
- Product mentions today: 1 of 3 carousels, 0 of 5 Threads posts.

Checks:
- Duplicate guard passed: no first-60-character or media match against anything sent or open on the same channel in the last 7 days.
- One contact sheet (3 carousels + 6 frames from each Reel): ivory/navy, Cormorant, on brand.
- Reel asset 6b1ef0f975ca88f1d01cbb7b is still ready in Buffer. reel2 was uploaded fresh as 6b24c2d8f99fd2bd79834369.

Found in Buffer (left untouched):
- Five of yesterday's posts were published at 02:12 IST on 18 Dec, all within a minute, instead of at their slots (03:00 to 08:30 IST). They were threadsD, reel2, the shipping-cutoff carousel, threadsC and threadsE. Buffer marks them "sharedNow: true", which means someone pressed Share now on them. This routine never uses shareNow, and no scheduled task on the account runs at that time.
- The shipping-cutoff carousel (6b23719a9e2b71323a18ea33) still shows "Instagram flagged this post as potential spam" in Buffer. A matching network post (6b24b40a7fcb0131eeecd2a6, 20:42 UTC) shows it did publish. This is the same pattern seen on earlier carousels.
