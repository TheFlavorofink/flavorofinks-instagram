import sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, FONTS = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
IVORY=(246,241,231); NAVY=(30,42,58); BRASS=(180,154,103); BLUSH=(240,214,210)
PAPER=(252,249,242); INK=(38,52,78); LINE=(226,218,204)
def font(n,s,w=None):
    f=ImageFont.truetype(os.path.join(FONTS,n),s)
    if w:
        try:f.set_variation_by_axes([w])
        except Exception:pass
    return f
SERIF=lambda s,w=500:font("CormorantGaramond[wght].ttf",s,w)
ITAL=lambda s,w=500:font("CormorantGaramond-Italic[wght].ttf",s,w)
SANS=lambda s,w=400:font("Jost[wght].ttf",s,w)
HAND=lambda s,w=500:font("Caveat[wght].ttf",s,w)
def wrap(d,t,f,mw):
    out,cur=[], ""
    for w in t.split():
        x=(cur+" "+w).strip()
        if d.textlength(x,font=f)<=mw:cur=x
        else:out.append(cur);cur=w
    if cur:out.append(cur)
    return out
def ctext(d,y,t,f,fill,W,mw=900,g=1.2):
    for l in wrap(d,t,f,mw):
        d.text(((W-d.textlength(l,font=f))/2,y),l,font=f,fill=fill);y+=int(f.size*g)
    return y
def ltext(d,x,y,t,f,fill,mw,g=1.25):
    for l in wrap(d,t,f,mw):
        d.text((x,y),l,font=f,fill=fill);y+=int(f.size*g)
    return y
def kicker(d,x,y,t,fill=BRASS,center=None):
    f=SANS(24,500);k=" ".join(t.upper())
    if center: x=(center-d.textlength(k,font=f))/2
    d.text((x,y),k,font=f,fill=fill)
def footer(d,W,H,n,tot,fill=NAVY):
    f=SANS(22,400);d.text((60,H-70),"THE FLAVOR OF INKS",font=f,fill=fill)
    t=f"{n} / {tot}";d.text((W-60-d.textlength(t,font=f),H-70),t,font=f,fill=BRASS)
def shadow_paste(c,im,x,y,angle=0):
    im=im.convert("RGBA")
    if angle: im=im.rotate(angle,expand=True,resample=Image.BICUBIC)
    sh=Image.new("RGBA",(im.width+80,im.height+80),(0,0,0,0))
    a=im.split()[3]
    blk=Image.new("RGBA",im.size,(30,42,58,70));blk.putalpha(a.point(lambda v:70 if v else 0))
    sh.paste(blk,(40,48),blk);sh=sh.filter(ImageFilter.GaussianBlur(16))
    c.paste(sh,(x-40,y-40),sh);c.paste(im,(x,y),im)
def tag_card(w,h,name,meaning):
    card=Image.new("RGB",(w,h),PAPER);d=ImageDraw.Draw(card)
    d.ellipse([w-80,30,w-50,60],outline=BRASS,width=4)  # tag hole
    d.text((50,34),name,font=SERIF(72,600),fill=NAVY)
    d.line([(50,128),(w-50,128)],fill=LINE,width=2)
    ltext(d,50,146,meaning,HAND(52),INK,w-100,1.15)
    return card
W,H=1080,1350; tot=7; slides=[]
# 1 cover (blush)
c=Image.new("RGB",(W,H),BLUSH);d=ImageDraw.Draw(c)
kicker(d,70,110,"Before you sign the Christmas cards")
y=210
for t,f in [("Your last name",SERIF(108,500)),("was once",SERIF(108,500)),("somebody's job.",ITAL(108,500))]:
    d.text((70,y),t,font=f,fill=NAVY);y+=118
y=ltext(d,70,y+30,"Or somebody's dad. Or the place they lived. Find yours.",ITAL(48),NAVY,900,1.2)
card=tag_card(560,280,"Smith","the metalworker")
shadow_paste(c,card,420,880,angle=-4)
d.text((70,H-150),"Swipe to find yours →",font=SANS(28,400),fill=NAVY)
footer(d,W,H,1,tot);slides.append(c)
groups=[
 ("It was their job",[("Smith","worked metal, from Old English “smitan”"),("Miller","ran the mill, grinding grain into flour")]),
 ("Son of John (and friends)",[("Johnson & Jones","both mean “son of John”. Jones is the Welsh form"),("Davis","son of David, a Welsh tradition")]),
 ("Son of…",[("Rodriguez","son of Rodrigo"),("Martinez","son of Martin"),("Hernandez","son of Hernando")]),
 ("More names from fathers",[("Gonzalez","son of Gonzalo"),("Anderson","son of Andrew"),("Williams","from William, “resolute protector”")]),
 ("Named for how they looked or lived",[("Brown","likely brown hair, eyes or clothes"),("Moore","lived near a moor, or had a darker complexion")]),
]
for i,(head,items) in enumerate(groups,2):
    c=Image.new("RGB",(W,H),IVORY);d=ImageDraw.Draw(c)
    kicker(d,0,110,head,center=W)
    n=len(items); ch=260 if n==3 else 300; gap=40
    y=230 if n==3 else 290
    for j,(nm,mn) in enumerate(items):
        card=tag_card(880,ch,nm,mn)
        shadow_paste(c,card,100,y,angle=random.Random(i*10+j).choice([-2,-1,1,2]))
        y+=ch+gap+(10 if n==3 else 30)
    ctext(d,H-190,"Send this to someone who shares your name.",ITAL(40),NAVY,W)
    footer(d,W,H,i,tot);slides.append(c)
# 7 close
c=Image.new("RGB",(W,H),IVORY);d=ImageDraw.Draw(c)
kicker(d,0,150,"The part nobody wrote down",center=W)
y=ctext(d,250,"The meaning is where your name starts.",SERIF(80,500),NAVY,W,900,1.1)
y=ctext(d,y+20,"The stories after it are the part your family still has to write.",ITAL(50),NAVY,W,880,1.2)
note=Image.new("RGB",(820,420),PAPER);nd=ImageDraw.Draw(note)
for yy in range(120,400,72):nd.line([(40,yy),(780,yy)],fill=LINE,width=2)
ltext(nd,60,40,"The Family Story: one book for each of 20 family names. Tree, recipes, letters, photos.",HAND(54),INK,700,1.3)
shadow_paste(c,note,130,y+60,angle=-2)
ctext(d,H-200,"Printable PDF $14.99 · Hardcover for Smith, Williams, Brown, Johnson",SANS(28,400),NAVY,W,960)
footer(d,W,H,7,tot);slides.append(c)
for i,s in enumerate(slides,1): s.save(os.path.join(OUT,f"surnames-{i:02d}.jpg"),quality=92)

# ===== Recipe Reel frames 1080x1920 =====
SW,SH=1080,1920
def recipe_card():
    w,h=900,620
    card=Image.new("RGB",(w,h),PAPER);d=ImageDraw.Draw(card)
    d.rectangle([0,0,w,90],fill=BLUSH)
    d.text((40,18),"Recipe from the kitchen of",font=ITAL(44),fill=NAVY)
    d.text((40,110),"Grandma's Sunday rolls",font=HAND(70,600),fill=INK)
    for yy in range(296,h-30,66):d.line([(40,yy),(w-40,yy)],fill=LINE,width=2)
    lines=["flour, \"enough\"","a bit of sugar","butter, \"you'll know\"","knead till it feels right"]
    y=236
    for t in lines: d.text((60,y+6),t,font=HAND(54),fill=INK); y+=66
    return card
rc=recipe_card()
def rframe(name,top,sub=None,card=True,bg=IVORY):
    c=Image.new("RGB",(SW,SH),bg);d=ImageDraw.Draw(c)
    y=ctext(d,300,top,SERIF(96,500),NAVY,SW,940,1.12)
    if sub: y=ctext(d,y+10,sub,ITAL(60),BRASS,SW,920,1.2)
    if card: shadow_paste(c,rc,90,820,angle=-3)
    f=SANS(26,400);t="THE FLAVOR OF INKS"
    d.text(((SW-d.textlength(t,font=f))/2,SH-230),t,font=f,fill=NAVY)
    c.save(os.path.join(OUT,f"recipe-{name}.png"))
rframe("01","Grandma's recipe said","“a bit of this.”")
rframe("02","No measurements.","No card.")
rframe("03","Just her.",None)
rframe("04","Ask her this Christmas.","Write it down in her words.")
c=Image.new("RGB",(SW,SH),BLUSH);d=ImageDraw.Draw(c)
y=ctext(d,520,"A link breaks.",SERIF(110,500),NAVY,SW,940,1.1)
y=ctext(d,y+10,"Her handwriting doesn't.",ITAL(96,500),NAVY,SW,940,1.1)
y=ctext(d,y+80,"7 recipe cards in every Family Story book",SANS(40,400),NAVY,SW,900,1.3)
y=ctext(d,y+20,"Send this to whoever gets the recipe next.",ITAL(54),NAVY,SW,900,1.3)
f=SANS(26,400);t="THE FLAVOR OF INKS"
d.text(((SW-d.textlength(t,font=f))/2,SH-230),t,font=f,fill=NAVY)
c.save(os.path.join(OUT,"recipe-05.png"))
print("ok")
