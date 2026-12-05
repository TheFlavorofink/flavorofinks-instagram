import cairosvg, html
OUT="/mnt/project-files/profile-kit/start-here"
IV="#F6F1E7"; NV="#1E2A3A"; BR="#B49A67"; SG="#7D8B74"; CH="#333333"
def wrap(t, n):
    words=t.split(); lines=[]; cur=""
    for w in words:
        if len(cur)+len(w)+1>n and cur: lines.append(cur); cur=w
        else: cur=(cur+" "+w).strip()
    lines.append(cur); return lines
def slide(i, kicker, head, body, dark=False):
    bg,fg,sub=(NV,IV,"#D9D2C3") if dark else (IV,NV,CH)
    hl=wrap(head,18); bl=wrap(body,34) if body else []
    y0=640-len(hl)*40
    h="".join(f'<text x="120" y="{y0+k*112}" font-family="Cormorant Garamond" font-weight="500" font-size="96" fill="{fg}">{html.escape(l)}</text>' for k,l in enumerate(hl))
    by=y0+len(hl)*112+70
    b="".join(f'<text x="120" y="{by+k*58}" font-family="Cormorant Garamond" font-size="44" fill="{sub}">{html.escape(l)}</text>' for k,l in enumerate(bl))
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1350">
<rect width="1080" height="1350" fill="{bg}"/>
<rect x="50" y="50" width="980" height="1250" fill="none" stroke="{BR}" stroke-width="2"/>
<text x="120" y="200" font-family="Cormorant Garamond" font-weight="600" font-size="34" letter-spacing="8" fill="{BR}">{html.escape(kicker)}</text>
<line x1="120" y1="230" x2="260" y2="230" stroke="{BR}" stroke-width="2"/>
{h}{b}
<text x="120" y="1210" font-family="Cormorant Garamond" font-weight="600" font-size="30" letter-spacing="6" fill="{fg}">THE FLAVOR OF INKS</text>
<text x="960" y="1210" text-anchor="end" font-family="Cormorant Garamond" font-size="30" fill="{BR}">{i} / 6</text>
</svg>'''
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{OUT}/start-here-{i}.png", output_width=1080, output_height=1350)
S=[("START HERE","Your family's story deserves more than a voice note.","Swipe to see what we make and why.",True),
("WHY IT MATTERS","Family stories fade when nobody writes them down.","The sayings, the recipes, the way someone laughed. Held in memory for a while, and then gone.",False),
("WHAT WE MAKE","Handwritten journals for the stories worth keeping.","A gentle page for your own days, and a family journal for everyone else's.",False),
("THE FAMILY LEGACY COLLECTION","20 journals, each built around a family surname.","Is your family name one of them? Find out through the link in bio.",False),
("EVERY DAY HERE","A gentle prompt, every day.","Daily journal prompts and the 31 Days of Gentle Journaling series, all on this page.",False),
("STAY A WHILE","A question a day worth asking someone you love.","Follow, and save this post so you can find your way back.",True)]
for n,(k,h,b,d) in enumerate(S,1): slide(n,k,h,b,d)
