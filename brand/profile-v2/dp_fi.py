import cairosvg
IV="#F6F1E7"; NV="#1E2A3A"
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080"><defs>
<linearGradient id="brass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#D9C08A"/><stop offset="0.45" stop-color="#B49A67"/><stop offset="0.7" stop-color="#E4CF9C"/><stop offset="1" stop-color="#9C8152"/></linearGradient></defs>
<rect width="1080" height="1080" fill="{IV}"/>
<circle cx="540" cy="540" r="455" fill="none" stroke="url(#brass)" stroke-width="7"/>
<circle cx="540" cy="540" r="430" fill="none" stroke="url(#brass)" stroke-width="2"/>
<text x="540" y="690" text-anchor="middle" font-family="Cormorant Garamond" font-weight="600" font-size="460" fill="{NV}" letter-spacing="4">FI</text>
</svg>'''
cairosvg.svg2png(bytestring=svg.encode(), write_to="/mnt/project-files/profile-kit/dp/dp-fi-final.png", output_width=1080, output_height=1080)
