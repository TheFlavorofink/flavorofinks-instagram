from PIL import Image, ImageDraw
import sys
D="/mnt/project-files/profile-kit"
def circ(im, size):
    w,h=im.size; s=min(w,h); im=im.crop(((w-s)//2,(h-s)//2,(w+s)//2,(h+s)//2)).resize((size,size))
    m=Image.new("L",(size,size),0); ImageDraw.Draw(m).ellipse((0,0,size,size),fill=255)
    out=Image.new("RGBA",(size,size)); out.paste(im,(0,0),m); return out
keys=["start-here","surnames","inside","prompts","gifting","faq"]
sheet=Image.new("RGB",(1400,900),"#FFFFFF")
for i,p in enumerate(["profile-photo-monogram-ivory","profile-photo-monogram-navy","profile-photo-nib-ivory"]):
    sheet.paste(circ(Image.open(f"{D}/{p}.png").convert("RGB"),300),(60+i*440,30),circ(Image.open(f"{D}/{p}.png").convert("RGB"),300))
for r,t in enumerate(["ivory","navy"]):
    for i,k in enumerate(keys):
        c=circ(Image.open(f"{D}/highlight-{k}-{t}.png").convert("RGB"),180)
        sheet.paste(c,(60+i*220,380+r*250),c)
sheet.save(f"{D}/profile-kit-preview.png")
