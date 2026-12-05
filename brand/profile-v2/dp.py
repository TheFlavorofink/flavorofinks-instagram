import cairosvg
OUT="/mnt/project-files/profile-kit/dp"
IV="#F6F1E7"; NV="#1E2A3A"; NV2="#2A3A50"
BRASS='''<linearGradient id="brass" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#D9C08A"/><stop offset="0.45" stop-color="#B49A67"/><stop offset="0.7" stop-color="#E4CF9C"/><stop offset="1" stop-color="#9C8152"/></linearGradient>'''
def wrap(defs, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080"><defs>{BRASS}{defs}</defs>{body}</svg>'
def save(n, svg): cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{OUT}/{n}.png", output_width=1080, output_height=1080)

# Option 1: Nib & family tree. A brass nib pointing up; from its tip an ivory family tree grows.
nib_tree = wrap('<radialGradient id="bg" cx="0.5" cy="0.42" r="0.7"><stop offset="0" stop-color="#2A3A50"/><stop offset="1" stop-color="#17202D"/></radialGradient>', f'''
<rect width="1080" height="1080" fill="url(#bg)"/>
<circle cx="540" cy="540" r="455" fill="none" stroke="url(#brass)" stroke-width="5"/>
<path d="M540 520 L650 700 Q662 735 645 770 L600 830 L480 830 L435 770 Q418 735 430 700 Z" fill="url(#brass)"/>
<rect x="470" y="825" width="140" height="48" rx="8" fill="url(#brass)"/>
<line x1="540" y1="535" x2="540" y2="745" stroke="#1B2533" stroke-width="9" stroke-linecap="round"/>
<circle cx="540" cy="755" r="20" fill="#1B2533"/>
<g stroke="{IV}" stroke-width="11" stroke-linecap="round" fill="none">
<path d="M540 520 L540 250"/>
<path d="M540 420 Q470 390 420 330"/><path d="M540 400 Q610 370 660 310"/>
<path d="M540 330 Q495 300 470 255"/><path d="M540 320 Q585 290 610 245"/>
</g>
<g fill="{IV}">
<circle cx="540" cy="225" r="34"/><circle cx="410" cy="312" r="30"/><circle cx="672" cy="292" r="30"/>
<circle cx="462" cy="235" r="26"/><circle cx="620" cy="226" r="26"/>
</g>''')
save("dp-1-nib-tree", nib_tree)

# Option 2: Classic FI monogram, navy on ivory, brass double ring, ink drop as a small accent.
mono = wrap('', f'''
<rect width="1080" height="1080" fill="{IV}"/>
<circle cx="540" cy="540" r="455" fill="none" stroke="url(#brass)" stroke-width="7"/>
<circle cx="540" cy="540" r="430" fill="none" stroke="url(#brass)" stroke-width="2"/>
<text x="540" y="655" text-anchor="middle" font-family="Cormorant Garamond" font-weight="600" font-size="440" fill="{NV}" letter-spacing="4">FI</text>
<line x1="395" y1="720" x2="500" y2="720" stroke="url(#brass)" stroke-width="3"/>
<line x1="580" y1="720" x2="685" y2="720" stroke="url(#brass)" stroke-width="3"/>
<path d="M540 690 C 526 716, 518 730, 518 744 a22 22 0 0 0 44 0 C 562 730, 554 716, 540 690 Z" fill="url(#brass)"/>
<text x="540" y="830" text-anchor="middle" font-family="Cormorant Garamond" font-weight="600" font-size="40" letter-spacing="16" fill="{NV}">EST. INK</text>''')
# drop the EST. INK line: it isn't a real fact
mono = mono.replace('<text x="540" y="830" text-anchor="middle" font-family="Cormorant Garamond" font-weight="600" font-size="40" letter-spacing="16" fill="#1E2A3A">EST. INK</text>','')
save("dp-2-fi-monogram", mono)

# Option 3: Ink drop on an open book. Navy disc, large ivory drop, brass open book beneath.
drop = wrap('<radialGradient id="bg3" cx="0.5" cy="0.4" r="0.75"><stop offset="0" stop-color="#26354A"/><stop offset="1" stop-color="#172030"/></radialGradient>', f'''
<rect width="1080" height="1080" fill="url(#bg3)"/>
<circle cx="540" cy="540" r="455" fill="none" stroke="url(#brass)" stroke-width="5"/>
<path d="M540 170 C 460 310, 360 410, 360 545 a180 180 0 0 0 360 0 C 720 410, 620 310, 540 170 Z" fill="{IV}"/>
<path d="M450 550 a90 90 0 0 0 90 90" fill="none" stroke="url(#brass)" stroke-width="16" stroke-linecap="round"/>
<path d="M300 790 Q420 745 540 785 Q660 745 780 790 L780 840 Q660 800 540 840 Q420 800 300 840 Z" fill="url(#brass)"/>
<line x1="540" y1="785" x2="540" y2="840" stroke="#172030" stroke-width="6"/>''')
save("dp-3-ink-drop", drop)
