import glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/home/claude/fonts/'
def f(name,size): return ImageFont.truetype(F+name,size)
PF=lambda s:f('playfair-display-latin-400-normal.ttf',s)
PFB=lambda s:f('playfair-display-latin-600-normal.ttf',s)
PFI=lambda s:f('playfair-display-latin-400-italic.ttf',s)
MS=lambda s:f('montserrat-latin-500-normal.ttf',s)
MSB=lambda s:f('montserrat-latin-600-normal.ttf',s)
CV=lambda s:f('caveat-latin-500-normal.ttf',s)
CVB=lambda s:f('caveat-latin-700-normal.ttf',s)
IV=(247,241,230); IV2=(239,230,214); NV=(31,42,68); BL=(240,214,207); BL2=(228,188,180); GD=(176,141,87); MUT=(104,110,128)
OUT='/home/claude/build/out/'
COV=sorted(glob.glob('/home/claude/build/covers/*.png'))
NAMES=['Smith','Williams','Johnson','Brown','Jones','Garcia','Miller','Davis','Rodriguez','Martinez','Anderson','Gonzalez','Hernandez','Jackson','Lopez','Martin','Moore','Taylor','Thomas','Wilson']
SRC='/mnt/project-files/family-story-campaign/'

def wrap(d,text,font,maxw):
    lines=[]
    for para in text.split('\n'):
        w=''
        for word in para.split(' '):
            t=(w+' '+word).strip()
            if d.textlength(t,font=font)<=maxw: w=t
            else: lines.append(w); w=word
        lines.append(w)
    return lines
def ctext(d,y,text,font,fill,W,maxw=None,gap=1.25):
    maxw=maxw or W-160
    for ln in wrap(d,text,font,maxw):
        tw=d.textlength(ln,font=font); d.text(((W-tw)/2,y),ln,font=font,fill=fill)
        y+=int(font.size*gap)
    return y
def frame(d,W,H,col=GD,m=36):
    d.rectangle((m,m,W-m,H-m),outline=col,width=2)
def footer(d,W,H,col=GD,n=None):
    t='THE FLAVOR OF INKS'; fnt=MS(22)
    sp=' '.join(t)  # tracking
    tw=d.textlength(sp,font=fnt); d.text(((W-tw)/2,H-90),sp,font=fnt,fill=col)
    if n: d.text((W-130,H-90),n,font=MS(22),fill=col)
def shadow_paste(bg,im,xy,blur=18,off=(0,14),alpha=70):
    sh=Image.new('RGBA',(im.width+blur*4,im.height+blur*4),(0,0,0,0))
    ImageDraw.Draw(sh).rectangle((blur*2,blur*2,blur*2+im.width,blur*2+im.height),fill=(20,20,30,alpha))
    sh=sh.filter(ImageFilter.GaussianBlur(blur))
    bg.paste(sh,(xy[0]-blur*2+off[0],xy[1]-blur*2+off[1]),sh)
    bg.paste(im.convert('RGB'),xy)
def cover(i,h):
    im=Image.open(COV[i]).convert('RGB'); w=int(im.width*h/im.height); return im.resize((w,h),Image.LANCZOS)
def grid(bg,x0,y0,cols,ch,gapx,gapy,idx=range(20)):
    for k,i in enumerate(idx):
        c=cover(i,ch); x=x0+(k%cols)*(c.width+gapx); y=y0+(k//cols)*(ch+gapy); shadow_paste(bg,c,(x,y),blur=6,off=(0,5),alpha=60)

# ---------- C: shipping carousel ----------
def ship():
    W,H=1080,1350; d0=OUT+'C-shipping/'; os.makedirs(d0,exist_ok=True)
    S=[]
    # 1
    im=Image.new('RGB',(W,H),BL); d=ImageDraw.Draw(im); frame(d,W,H,NV)
    d.text((W/2,200),'MISSED THE SHIPPING CUTOFF?',font=MSB(30),fill=NV,anchor='mm')
    y=ctext(d,300,'Shipping closes\nThursday.',PFB(104),NV,W)
    y=ctext(d,y+40,'This gift doesn’t need a truck.',PFI(54),NV,W)
    c=cover(1,430); shadow_paste(im,c,((W-c.width)//2,y+60))
    footer(d,W,H,NV,'1/7'); S.append(im)
    steps=[('1','Tonight','Download your family’s book. It arrives in your inbox in seconds.'),
           ('2','Tomorrow','Print it at home, or take the file to any print shop.'),
           ('3','This week','Slip it into a binder, add a ribbon, write their name on the tag.'),
           ('4','Christmas morning','Grandma starts on the family tree before the coffee is poured.')]
    imgs=['carousel-1-look-inside-wilson/02.png','carousel-1-look-inside-wilson/03.png','carousel-1-look-inside-wilson/06.png','carousel-1-look-inside-wilson/05.png']
    for k,(n,when,txt) in enumerate(steps):
        im=Image.new('RGB',(W,H),IV); d=ImageDraw.Draw(im); frame(d,W,H)
        d.text((110,140),'STEP '+n,font=MSB(28),fill=GD)
        d.text((110,190),when,font=PFB(78),fill=NV)
        yy=310
        for ln in wrap(d,txt,PF(40),W-220): d.text((110,yy),ln,font=PF(40),fill=MUT); yy+=54
        if k==0:
            # simple 'download' visual: cover on blush card
            d.rounded_rectangle((110,yy+50,W-110,H-150),radius=28,fill=BL)
            c=cover(6,560); shadow_paste(im,c,((W-c.width)//2,yy+90))
            d.text((W/2,H-190),'PDF · 150 pages · 8.25 × 11 in',font=MS(28),fill=NV,anchor='mm')
        else:
            p=Image.open(SRC+imgs[k]).convert('RGB').crop((90,320,990,1220)).resize((760,760),Image.LANCZOS)
            shadow_paste(im,p,((W-760)//2,yy+40))
        footer(d,W,H,GD,f'{k+2}/7'); S.append(im)
    # 6 grid
    im=Image.new('RGB',(W,H),IV); d=ImageDraw.Draw(im); frame(d,W,H)
    ctext(d,120,'20 family names',PFB(72),NV,W)
    ctext(d,215,'Find yours.',PFI(44),MUT,W)
    grid(im,130,330,5,200,30,24)
    footer(d,W,H,GD,'6/7'); S.append(im)
    # 7 price
    im=Image.new('RGB',(W,H),NV); d=ImageDraw.Draw(im); frame(d,W,H,GD)
    d.text((W/2,330),'THE FAMILY STORY',font=MSB(32),fill=BL,anchor='mm')
    ctext(d,400,'$14.99',PFB(150),IV,W)
    ctext(d,600,'printable PDF · no shipping · no subscription',MS(32),BL,W)
    ctext(d,720,'Print at home or at a print shop.\nWrap it by the weekend.',PFI(50),IV,W)
    ctext(d,1010,'Click the link in the bio',MSB(34),BL,W)
    footer(d,W,H,GD,'7/7'); S.append(im)
    for i,s in enumerate(S): s.save(d0+f'{i+1:02d}.jpg',quality=93)

# ---------- D: Family Wrapped ----------
def wrapped():
    W,H=1080,1350; d0=OUT+'D-wrapped/'; os.makedirs(d0,exist_ok=True); S=[]
    im=Image.new('RGB',(W,H),NV); d=ImageDraw.Draw(im)
    for i,(c,r) in enumerate([(BL,330),(BL2,250),(GD,170)]):
        d.ellipse((W-200-r,140-r+i*20,W-200+r,140+r+i*20),fill=c)
    d.text((90,560),'YOUR FAMILY’S',font=MSB(44),fill=BL)
    d.text((86,610),'2026',font=PFB(260),fill=IV)
    d.text((90,900),'Wrapped',font=PFI(130),fill=BL)
    d.text((92,1110),'Fill it in. Screenshot it. Send it to the group chat.',font=MS(30),fill=IV)
    footer(d,W,H,GD); S.append(im)
    prompts=[('#1','Top dish of 2026','The one everyone asked for seconds of.',BL,NV),
             ('#2','Most retold story','You’ve all heard it. You’ll hear it again on the 25th.',IV,NV),
             ('#3','Loudest laugh','The person you could hear from the other room.',NV,IV),
             ('#4','Tradition we kept','Even the strange one. Especially the strange one.',BL2,NV),
             ('#5','Someone we missed','The empty chair. Write their name here.',IV,NV)]
    for k,(n,t,sub,bg,fg) in enumerate(prompts):
        im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
        d.text((90,150),n,font=PFB(150),fill=GD if bg!=NV else BL)
        d.text((90,360),t,font=PFB(84),fill=fg)
        yy=480
        for ln in wrap(d,sub,PFI(42),W-180): d.text((90,yy),ln,font=PFI(42),fill=fg if bg!=NV else BL); yy+=58
        # handwriting line
        for j in range(3):
            y=820+j*130; d.line((90,y,W-90,y),fill=GD if bg!=NV else BL,width=3)
        d.text((95,700),'write it here:',font=CV(54),fill=MUT if bg!=NV else BL2)
        footer(d,W,H,GD if bg!=NV else BL,f'{k+2}/7'); S.append(im)
    im=Image.new('RGB',(W,H),IV); d=ImageDraw.Draw(im); frame(d,W,H)
    ctext(d,140,'Write it down\nbefore 2027 does.',PFB(78),NV,W)
    c1=cover(0,470); c2=cover(1,470); c3=cover(7,470)
    shadow_paste(im,c1,(150,420)); shadow_paste(im,c3,(W-150-c3.width,420)); shadow_paste(im,c2,((W-c2.width)//2,390))
    ctext(d,940,'The Family Story has room for all of it:\nrecipes, stories, photos, letters and a four-generation tree.',PF(34),MUT,W,maxw=860)
    ctext(d,1110,'Click the link in the bio',MSB(32),NV,W)
    footer(d,W,H,GD,'7/7'); S.append(im)
    for i,s in enumerate(S): s.save(d0+f'{i+1:02d}.jpg',quality=93)

# ---------- E: tree ----------
def tree():
    W,H=1080,1350; im=Image.new('RGB',(W,H),IV); d=ImageDraw.Draw(im); frame(d,W,H)
    ctext(d,95,'My kind of Christmas tree',PFB(66),NV,W)
    ctext(d,185,'Find your family on it.',PFI(40),MUT,W)
    # tree triangle outline + garland
    top=(W//2,300); bl=(140,1150); br=(W-140,1150)
    d.polygon([top,bl,br],fill=(236,228,212))
    d.line([top,bl],fill=NV,width=4); d.line([top,br],fill=NV,width=4); d.line([bl,br],fill=NV,width=4)
    d.rectangle((W//2-45,1150,W//2+45,1215),fill=NV)
    # star (blush)
    import math
    pts=[]
    for i in range(10):
        r=48 if i%2==0 else 20; a=-math.pi/2+i*math.pi/5; pts.append((top[0]+r*math.cos(a),top[1]-10+r*math.sin(a)))
    d.polygon(pts,fill=BL2,outline=GD)
    rows=[1,2,3,4,5,5]; ch=[118,118,118,118,118,118]
    k=0; y=360
    for r,hh in zip(rows,ch):
        cw=int(hh*0.7); gap=22; tot=r*cw+(r-1)*gap; x=(W-tot)//2
        # garland
        d.arc((x-60,y-40,x+tot+60,y+hh*0.5),20,160,fill=BL2,width=4)
        for j in range(r):
            if k>=20: break
            c=cover(k,hh); xx=x+j*(cw+gap)
            d.line((xx+cw//2,y-14,xx+cw//2,y),fill=GD,width=2); d.ellipse((xx+cw//2-6,y-22,xx+cw//2+6,y-10),outline=GD,width=2)
            shadow_paste(im,c,(xx,y),blur=4,off=(0,4),alpha=60); k+=1
        y+=hh+28
    ctext(d,1235,'20 FAMILY NAMES · THE FAMILY STORY · $14.99 PDF',MS(24),NV,W)
    im.save(OUT+'E-tree.jpg',quality=94)
    return k

# ---------- F: story ----------
def story():
    W,H=1080,1920; im=Image.new('RGB',(W,H),BL); d=ImageDraw.Draw(im)
    ctext(d,230,'Is your last name\none of our 20?',PFB(84),NV,W)
    grid(im,150,520,5,210,37,28)
    d.rounded_rectangle((140,1580,W-140,1760),radius=30,fill=IV)
    ctext(d,1600,'Shipping closes Thursday.\nThe PDF arrives in seconds.',PF(40),NV,W)
    ctext(d,1800,'Link in bio ↑',MSB(34),NV,W)
    im.save(OUT+'F-story.jpg',quality=94)

# ---------- Reel stills ----------
def reel_stills():
    W,H=1080,1920; d0=OUT+'reel-stills/'; os.makedirs(d0,exist_ok=True)
    def card(bg,lines,name):
        im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); y=lines[0]
        for t,fnt,col in lines[1:]: y=ctext(d,y,t,fnt,col,W,maxw=880)+30
        im.save(d0+name+'.jpg',quality=94); return im
    # Reel A
    card(IV,[760,('idk what to get Grandma\nfor Christmas…',CVB(110),NV)],'A0')
    pages=[('carousel-1-look-inside-wilson/03.png','our family tree'),('carousel-1-look-inside-wilson/05.png','her recipes, written down'),('carousel-1-look-inside-wilson/04.png','her love story'),('carousel-1-look-inside-wilson/06.png','letters to the grandkids')]
    for i,(p,lab) in enumerate(pages):
        im=Image.new('RGB',(W,H),IV if i%2==0 else BL); d=ImageDraw.Draw(im)
        pg=Image.open(SRC+p).convert('RGB').crop((150,280,930,1210)); pg=pg.resize((900,int(900*pg.height/pg.width)),Image.LANCZOS)
        shadow_paste(im,pg,((W-900)//2,520))
        ctext(d,300,lab,CVB(92),NV,W)
        im.save(d0+f'A{i+1}.jpg',quality=94)
    im=Image.new('RGB',(W,H),NV); d=ImageDraw.Draw(im)
    y=ctext(d,330,'so I’m giving her\n150 pages\nto fill with us.',PFB(92),IV,W)
    grid(im,150,y+60,5,210,37,28,idx=range(10))
    ctext(d,1640,'The Family Story · 20 family names',MS(34),BL,W)
    ctext(d,1700,'Link in bio',MSB(34),BL,W)
    im.save(d0+'A5.jpg',quality=94)
    # Reel B
    im=Image.new('RGB',(W,H),BL); d=ImageDraw.Draw(im)
    ctext(d,560,'A study I just made up:',MSB(50),NV,W)
    ctext(d,680,'100% of grandmas\ncry by page 3.',PFB(108),NV,W)
    im.save(d0+'B0.jpg',quality=94)
    pg=Image.open(SRC+'carousel-1-look-inside-wilson/06.png').convert('RGB').crop((150,280,930,1210)); pg=pg.resize((960,int(960*pg.height/pg.width)),Image.LANCZOS)
    im=Image.new('RGB',(W,H),IV); d=ImageDraw.Draw(im); shadow_paste(im,pg,(60,420))
    ctext(d,180,'(page 3: the letters)',CV(70),MUT,W)
    im.save(d0+'B1.jpg',quality=94)
    im2=im.copy(); d=ImageDraw.Draw(im2)
    d.rounded_rectangle((150,1520,W-150,1780),radius=24,fill=(255,252,246))
    ctext(d,1545,'Dear Grandma,\nI never told you…',CVB(86),NV,W)
    im2.save(d0+'B2.jpg',quality=94)
    im=Image.new('RGB',(W,H),IV); d=ImageDraw.Draw(im)
    y=ctext(d,300,'The Family Story',PFB(96),NV,W)
    y=ctext(d,y+10,'tree · recipes · photos · letters',MS(36),MUT,W)
    c=cover(1,760); shadow_paste(im,c,((W-c.width)//2,y+80))
    ctext(d,1500,'20 family names · $14.99 printable PDF',MS(36),NV,W)
    ctext(d,1580,'Link in bio',MSB(38),NV,W)
    im.save(d0+'B3.jpg',quality=94)

ship(); wrapped(); print('tree',tree()); story(); reel_stills()
