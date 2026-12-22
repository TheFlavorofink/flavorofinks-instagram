# How the text files work

Each day starts with `# number | category | format | visual | scene | audience | goal`.

| Start of line | What it is |
|---|---|
| `H:` | The chosen hook, used on the cover |
| `h:` | Two other hooks to test |
| `~` | Small line under the hook |
| `T:` | Slide with a thought: headline, then text after the bar |
| `P:` | Prompt slide: question, then a nudge |
| `M:` | Myth, then truth |
| `V:` | Two choices |
| `L:` | List: title, then items split by `;` |
| `X:` | Handwritten example |
| `Q:` | Quote |
| `B:` | Journal photo slide |
| `C:` | Last slide |
| `cap:` | Caption style, then paragraphs split by `//` |
| `st:` | Story: sticker type, question, options, follow-up, closing line |
| `th:` | Threads: main post, starter, question, follow-up |
| `rl:` | Reel: visual style, then six lines split by `/` |

Formats: A emotional, B educational, C interview, D self-discovery, E myth and reality, F product, G interactive.

Change a line, then run `python3 build/render.py 12` for day 12.
