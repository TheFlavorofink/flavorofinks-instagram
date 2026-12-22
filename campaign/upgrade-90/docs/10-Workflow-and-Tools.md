# Working on a small budget

| Tool | For | Cost | Limits | Commercial use | On a phone |
|---|---|---|---|---|---|
| Buffer | Scheduling posts and Reels | Free plan | 10 waiting posts per channel. No Story stickers | Yes | Yes, easy |
| Instagram app | Stories with stickers, replies, Insights | Free | By hand | Yes. Business accounts should use Instagram's Sound Collection or their own music | Yes |
| Meta Business Suite | Second way to schedule | Free | Fewer helpers than Buffer | Yes | Yes |
| Canva | Quick changes | Free plan | Some pictures need Pro | Yes, except for Pro items without Pro | Yes |
| Smithsonian Open Access | Paintings | Free | Choose works marked CC0 | Yes | Yes |
| Google Fonts | The three fonts | Free | None that matter here | Yes | Needs a computer or Canva |
| Kokoro | The voice in the Reels | Free | Needs a computer. Claude runs it | Yes, Apache 2.0 | No |
| This repository | Every file and template | Free | Large files sit on their own branch | Yours | Through the GitHub app |

Plans and limits change, so check them before you pay for anything.

## The weekly routine
1. **Sunday, 20 minutes.** Write last week's numbers in the tracker.
2. **Sunday, 15 minutes.** Look at the next seven days. Tell Claude what to change.
3. **Every second day, 5 minutes.** Fill Buffer up again. It holds 10 posts per channel, which is five days of one carousel and one Reel.
4. **Daily, 20 minutes.** Story, replies, five good comments.
5. **Once a month.** Copy the best posts to a folder called "Repeat".

## To change a post
Edit the text in `content/days_XX-XX.txt`, then run `python3 build/render.py 12` for day 12. The format is explained in `content/README.md`. Or ask Claude: "change slide 3 of day 12 to ...".
