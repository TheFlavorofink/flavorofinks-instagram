import cairosvg, os
OUT="/mnt/project-files/profile-kit"
IV="#F6F1E7"; NV="#1E2A3A"; BR="#B49A67"; SG="#7D8B74"
def save(name, svg, w, h):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{OUT}/{name}.png", output_width=w, output_height=h)

# ---------- Profile monograms (1080x1080; IG crops to circle) ----------
def mono(bg, fg, ring, inner):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080">
<rect width="1080" height="1080" fill="{bg}"/>
<circle cx="540" cy="540" r="470" fill="none" stroke="{ring}" stroke-width="6"/>
<circle cx="540" cy="540" r="450" fill="none" stroke="{ring}" stroke-width="2"/>
{inner}
</svg>'''
fi_text = lambda fg, ac: f'''
<text x="540" y="640" text-anchor="middle" font-family="Cormorant Garamond" font-weight="500" font-size="380" fill="{fg}" letter-spacing="6">FI</text>
<path d="M540 735 C 528 760, 522 772, 522 784 a18 18 0 0 0 36 0 C 558 772, 552 760, 540 735 Z" fill="{ac}"/>
<line x1="400" y1="700" x2="680" y2="700" stroke="{ac}" stroke-width="3"/>'''
save("profile-photo-monogram-ivory", mono(IV,NV,BR,fi_text(NV,BR)),1080,1080)
save("profile-photo-monogram-navy", mono(NV,IV,BR,fi_text(IV,BR)),1080,1080)

nib = lambda fg, ac: f'''
<g fill="none" stroke="{fg}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round">
<path d="M540 230 L640 430 L600 560 L540 600 L480 560 L440 430 Z"/>
<line x1="540" y1="430" x2="540" y2="600"/>
<circle cx="540" cy="430" r="22"/>
</g>
<path d="M540 660 C 515 712, 500 740, 500 768 a40 40 0 0 0 80 0 C 580 740, 565 712, 540 660 Z" fill="{ac}"/>
<text x="540" y="870" text-anchor="middle" font-family="Cormorant Garamond" font-weight="500" font-size="50" letter-spacing="8" fill="{fg}">FLAVOR OF INKS</text>'''
save("profile-photo-nib-ivory", mono(IV,NV,BR,nib(NV,BR)),1080,1080)

# ---------- Highlight icons (drawn in a 200x200 box) ----------
S='fill="none" stroke="{c}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"'
icons = {
"start-here": '''<path d="M20 60 Q60 45 100 62 Q140 45 180 60 L180 150 Q140 135 100 152 Q60 135 20 150 Z" {S}/>
<line x1="100" y1="62" x2="100" y2="152" {S}/>
<path d="M40 80 Q65 72 85 82 M40 100 Q65 92 85 102 M115 82 Q135 72 160 80 M115 102 Q135 92 160 100" {S}/>''',
"surnames": '''<line x1="100" y1="175" x2="100" y2="105" {S}/>
<path d="M100 130 L65 100 M100 120 L135 92 M100 105 L100 70" {S}/>
<circle cx="100" cy="52" r="20" {S}/><circle cx="55" cy="88" r="16" {S}/><circle cx="145" cy="80" r="16" {S}/>
<line x1="70" y1="175" x2="130" y2="175" {S}/>''',
"inside": '''<path d="M100 20 L140 100 L124 150 L100 165 L76 150 L60 100 Z" {S}/>
<line x1="100" y1="100" x2="100" y2="165" {S}/><circle cx="100" cy="100" r="8" {S}/>
<path d="M60 185 Q100 172 140 185" {S}/>''',
"prompts": '''<rect x="75" y="85" width="50" height="90" rx="3" {S}/>
<line x1="100" y1="85" x2="100" y2="68" {S}/>
<path d="M100 22 C 85 45, 82 55, 88 62 a14 14 0 0 0 24 0 C 118 55, 115 45, 100 22 Z" {S}/>
<line x1="60" y1="175" x2="140" y2="175" {S}/>''',
"gifting": '''<rect x="35" y="80" width="130" height="95" rx="3" {S}/>
<rect x="28" y="62" width="144" height="22" rx="3" {S}/>
<line x1="100" y1="62" x2="100" y2="175" {S}/>
<path d="M100 62 C 80 30, 50 40, 62 58 C 70 66, 90 64, 100 62 C 110 64, 130 66, 138 58 C 150 40, 120 30, 100 62" {S}/>''',
"faq": '''<circle cx="100" cy="100" r="72" {S}/>
<path d="M75 80 a25 25 0 1 1 38 21 c-9 6 -13 11 -13 22" {S}/>
<circle cx="100" cy="145" r="3" fill="{c}" stroke="none"/>''',
}
def cover(key, bg, fg, ring):
    inner = icons[key].replace("{S}", S).replace("{c}", fg)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920">
<rect width="1080" height="1920" fill="{bg}"/>
<circle cx="540" cy="960" r="290" fill="none" stroke="{ring}" stroke-width="4"/>
<g transform="translate(540 960) scale(2.3) translate(-100 -100)">{inner}</g>
</svg>'''
for k in icons:
    save(f"highlight-{k}-ivory", cover(k, IV, NV, BR), 1080, 1920)
    save(f"highlight-{k}-navy", cover(k, NV, IV, BR), 1080, 1920)
print(sorted(os.listdir(OUT)))
