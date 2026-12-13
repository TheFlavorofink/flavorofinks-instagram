import os, glob, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/home/claude/flavorofinks-instagram/fonts/'
def CG(s,w='SemiBold'):
    f=ImageFont.truetype(FD+'CormorantGaramond[wght].ttf',s); f.set_variation_by_name(w); return f
def CGI(s,w='Medium Italic'):
    f=ImageFont.truetype(FD+'CormorantGaramond-Italic[wght].ttf',s); f.set_variation_by_name(w); return f
def JO(s,w='Medium'):
    f=ImageFont.truetype(FD+'Jost[wght].ttf',s); f.set_variation_by_name(w); return f
def CV(s,w='Bold'):
    f=ImageFont.truetype(FD+'Caveat[wght].ttf',s); f.set_variation_by_name(w); return f
IV=(246,241,231); SA=(230,220,203); NV=(30,42,58); SG=(125,139,116); BR=(180,154,103); BL=(235,210,204); CH=(51,51,51); MUT=(98,104,116)
COV='/home/claude/build/covers/'
OUT='/home/claude/build/week/'; os.makedirs(OUT,exist_ok=True)
def cover(n,h):
    im=Image.open(COV+n+'.png').convert('RGB'); return im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
def wrap(d,t,f,mw):
    out=[]
    for p in t.split('\n'):
        w=''
        for word in p.split(' '):
            x=(w+' '+word).strip()
            if d.textlength(x,font=f)<=mw: w=x
            else: out.append(w); w=word
        out.append(w)
    return out
def ct(d,y,t,f,fill,W,mw=None,gap=1.18,x0=None):
    mw=mw or W-200
    for ln in wrap(d,t,f,mw):
        tw=d.textlength(ln,font=f)
        d.text(((W-tw)/2 if x0 is None else x0,y),ln,font=f,fill=fill); y+=int(f.size*gap)
    return y
def frame(d,W,H,c=BR,m=40):
    d.rectangle((m,m,W-m,H-m),outline=c,width=2); d.rectangle((m+10,m+10,W-m-10,H-m-10),outline=c,width=1)
def foot(d,W,H,c=BR,n=None):
    f=JO(20); t='T H E   F L A V O R   O F   I N K S'; d.text(((W-d.textlength(t,font=f))/2,H-100),t,font=f,fill=c)
    if n: d.text((W-150,H-100),n,font=JO(22),fill=c)
def label(d,y,t,c,W,s=26):
    f=JO(s,'Medium'); t=' '.join(t.upper()); d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def shadow(bg,im,xy,blur=14,off=(0,12),a=80):
    sh=Image.new('RGBA',(im.width+blur*4,im.height+blur*4),(0,0,0,0))
    ImageDraw.Draw(sh).rectangle((blur*2,blur*2,blur*2+im.width,blur*2+im.height),fill=(15,20,30,a))
    sh=sh.filter(ImageFilter.GaussianBlur(blur)); bg.paste(sh,(xy[0]-blur*2+off[0],xy[1]-blur*2+off[1]),sh); bg.paste(im,xy)
def rule(d,y,W,c=BR,w=120):
    d.line((W/2-w,y,W/2-14,y),fill=c,width=2); d.line((W/2+14,y,W/2+w,y),fill=c,width=2)
    d.polygon([(W/2,y-7),(W/2+7,y),(W/2,y+7),(W/2-7,y)],outline=c)

MEAN={
'Smith':('a job','someone who worked metal. From Old English smitan, "to strike."'),
'Johnson':("a father's name",'"son of John." John means "God is gracious."'),
'Williams':("a father's name",'from William, a Germanic name meaning "resolute protector."'),
'Brown':('a nickname','someone known for brown hair, eyes or clothing.'),
'Jones':("a father's name",'the Welsh form of "John\'s son."'),
'Garcia':('an old Basque name','from the Basque region of Spain. It is often read as "bear," though the origin is debated.'),
'Miller':('a job','the person who ground the village grain at the mill.'),
'Davis':("a father's name",'"son of David," from the Welsh tradition.'),
'Rodriguez':("a father's name",'"son of Rodrigo," a Germanic name tied to fame and renown.'),
'Martinez':("a father's name",'"son of Martin." Martin traces back to Mars.'),
'Anderson':("a father's name",'"son of Andrew," with Scandinavian and Scottish roots.'),
'Gonzalez':("a father's name",'"son of Gonzalo," a name with Visigothic roots.'),
'Hernandez':("a father's name",'"son of Hernando" (Fernando), often read as "bold voyager."'),
'Jackson':("a father's name",'"son of Jack," and Jack came from John.'),
'Lopez':("a father's name",'"son of Lope," from the Latin lupus: wolf.'),
'Martin':('a Roman god','from Martinus, "of Mars," the Roman god of war.'),
'Moore':('a place','someone who lived near a moor or marshland.'),
'Taylor':('a job','a tailor, the person who cut and sewed the clothes.'),
'Thomas':('a word','from an Aramaic word meaning "twin."'),
'Wilson':("a father's name",'"son of Will."'),
}
SHORT={'Smith':'metalworker','Johnson':'son of John','Williams':'son of William, "resolute protector"','Brown':'brown hair, eyes or clothing','Jones':"John's son (Welsh)",'Garcia':'Basque roots, often read as "bear"','Miller':'ground the grain at the mill','Davis':'son of David (Welsh)','Rodriguez':'son of Rodrigo','Martinez':'son of Martin','Anderson':'son of Andrew','Gonzalez':'son of Gonzalo','Hernandez':'son of Hernando','Jackson':'son of Jack','Lopez':'son of Lope, "wolf"','Martin':'of Mars, god of war','Moore':'lived near a moor','Taylor':'cut and sewed clothes','Thomas':'"twin"','Wilson':'son of Will'}

# ------------- REEL FRAMES -------------
RW,RH=1080,1920
def reel_frames(key,hook,sub,names,end):
    d0=OUT+f'reel-{key}/'; os.makedirs(d0,exist_ok=True); fr=[]
    im=Image.new('RGB',(RW,RH),NV); d=ImageDraw.Draw(im); frame(d,RW,RH)
    y=ct(d,640,hook,CG(104,'Bold'),IV,RW,mw=900,gap=1.08)
    ct(d,y+50,sub,CGI(54),BL,RW,mw=860)
    p=d0+'0.jpg'; im.save(p,quality=93); fr.append((p,2.6))
    for i,n in enumerate(names):
        kind,m=MEAN[n]
        bg=IV if i%2==0 else SA
        im=Image.new('RGB',(RW,RH),bg); d=ImageDraw.Draw(im); frame(d,RW,RH)
        label(d,220,'if your last name is',BR,RW,28)
        ct(d,280,n,CG(150,'Bold'),NV,RW)
        c=cover(n,700); shadow(im,c,((RW-c.width)//2,520))
        label(d,1300,'it started as '+kind,SG,RW,26)
        ct(d,1360,m,CGI(60),NV,RW,mw=860,gap=1.12)
        p=d0+f'{i+1}.jpg'; im.save(p,quality=93); fr.append((p,3.4))
    im=Image.new('RGB',(RW,RH),NV); d=ImageDraw.Draw(im); frame(d,RW,RH)
    y=ct(d,560,end,CG(96,'Bold'),IV,RW,mw=900,gap=1.1)
    rule(d,y+50,RW)
    y=ct(d,y+110,'Every name above has its own family history book: a four-generation tree, recipe cards, photo pages and letters.',CGI(48),BL,RW,mw=840)
    xs=[cover(n,330) for n in names]; tot=sum(c.width for c in xs)+40*(len(xs)-1); x=(RW-tot)//2
    for c in xs: shadow(im,c,(x,y+60)); x+=c.width+40
    label(d,y+470,'the family story · link in bio',BR,RW,26)
    p=d0+f'{len(names)+1}.jpg'; im.save(p,quality=93); fr.append((p,3.6))
    return fr

REELS={
 'd1':('The 3 most common last names in America.','Here is what they meant before they were names.',['Smith','Johnson','Williams'],'Send this to a Smith, a Johnson or a Williams.'),
 'd2':('POV: you find out what your last name actually means.','Brown, Jones, Garcia.',['Brown','Jones','Garcia'],'Send this to a Brown, a Jones or a Garcia.'),
 'd3':("Your great-great-grandfather's job might be hiding in your name.",'Or his father\'s name.',['Miller','Davis','Rodriguez'],'Send this to a Miller, a Davis or a Rodriguez.'),
 'd4':('-son and -ez mean the same thing.','Anderson, Martinez, Gonzalez: three ways to say "son of."',['Anderson','Martinez','Gonzalez'],'Send this to an Anderson, a Martinez or a Gonzalez.'),
 'd5':('One of these last names comes from a wolf.','Hernandez, Jackson, Lopez.',['Hernandez','Jackson','Lopez'],'Send this to a Hernandez, a Jackson or a Lopez.'),
 'd6':('Guess which last name comes from a Roman god.','Martin, Moore, Taylor.',['Martin','Moore','Taylor'],'Send this to a Martin, a Moore or a Taylor.'),
 'd7':('If your last name is Thomas, someone in your family was a twin.','At least, that is what the word meant.',['Thomas','Wilson'],'Send this to a Thomas or a Wilson.'),
}
reel_out={k:reel_frames(k,*v) for k,v in REELS.items()}

# ------------- CAROUSELS -------------
W,H=1080,1350
def save(S,key):
    d0=OUT+f'car-{key}/'; os.makedirs(d0,exist_ok=True)
    for i,s in enumerate(S): s.save(d0+f'{i+1:02d}.jpg',quality=93)
def hook_slide(top,big,small,bg=IV,fg=NV,n=None,covers=None):
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); frame(d,W,H,BR)
    label(d,170,top,BR,W,26)
    y=ct(d,240,big,CG(96,'Bold'),fg,W,mw=880,gap=1.06)
    rule(d,y+40,W,BR)
    y=ct(d,y+90,small,CGI(46),fg if bg!=NV else BL,W,mw=820)
    if covers:
        xs=[cover(n,330) for n in covers]; tot=sum(c.width for c in xs)+34*(len(xs)-1); x=(W-tot)//2
        for c in xs: shadow(im,c,(x,max(y+50,840))); x+=c.width+34
    else:
        ct(d,H-260,'keep swiping',CV(56),BR,W)
    foot(d,W,H,BR,n); return im
def q_slide(num,q,note,bg,n):
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); frame(d,W,H,BR)
    d.text((120,150),f'{num:02d}',font=CG(120,'Bold'),fill=BR)
    y=300
    for ln in wrap(d,q,CG(72,'Bold'),W-240): d.text((120,y),ln,font=CG(72,'Bold'),fill=NV); y+=82
    y+=20
    for ln in wrap(d,note,CGI(42),W-240): d.text((120,y),ln,font=CGI(42),fill=MUT); y+=52
    ly=max(y+80,860)
    d.text((124,ly-80),'their answer:',font=CV(52),fill=SG)
    for j in range(3): d.line((120,ly+j*110,W-120,ly+j*110),fill=BR,width=2)
    foot(d,W,H,BR,n); return im
def end_slide(big,small,cov,line2,bg=NV,n=None):
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); frame(d,W,H,BR)
    y=ct(d,150,big,CG(80,'Bold'),IV,W,mw=860,gap=1.08)
    y=ct(d,y+30,small,CGI(44),BL,W,mw=820)
    xs=[cover(c,380) for c in cov]; tot=sum(c.width for c in xs)+30*(len(xs)-1); x=(W-tot)//2
    for c in xs: shadow(im,c,(x,y+50)); x+=c.width+30
    y=y+50+380+60
    ct(d,y,line2,JO(28),BL,W,mw=860,gap=1.4)
    label(d,H-190,'click the link in the bio',IV,W,26)
    foot(d,W,H,BR,n); return im

def questions(key,top,big,small,qs,endbig,endsmall,cov,line2):
    N=len(qs)+2; S=[hook_slide(top,big,small,n=f'1/{N}')]
    for i,(q,nt) in enumerate(qs): S.append(q_slide(i+1,q,nt,IV if i%2==0 else SA,f'{i+2}/{N}'))
    S.append(end_slide(endbig,endsmall,cov,line2,n=f'{N}/{N}')); save(S,key)

questions('d1','before the dishes are done','7 questions to ask Grandma this Christmas','Ask one at the table. Write the answer down before anyone clears the plates.',
 [('What did Christmas morning look like when you were eight?','Start here. Everyone has an answer.'),
  ('Who taught you to cook, and what did they always say?','The recipe is good. The saying is better.'),
  ('What was the first thing you bought with your own money?','Ask how much it cost. Then ask how long it took to save.'),
  ('How did you meet Grandpa? The real version.','Not the one she tells at weddings.'),
  ('What is one family rule you broke?','This is where the laughing starts.'),
  ('Which song takes you straight back to being young?','Play it for her afterwards.'),
  ('What do you want us to remember about you?','Ask it last. Be ready to listen.')],
 'Voice notes get lost.\nPaper stays.','The Family Story has a page for every one of these answers.',['Smith','Garcia','Williams'],'20 family names · $14.99 printable PDF\nHardcover on Amazon for Smith, Williams, Brown and Johnson')

questions('d3','he will talk if you ask the right one','7 questions to ask Grandpa before New Year','Most grandpas say "nothing much happened." Then you ask question four.',
 [('What was your first job, and what did it pay?','Write the number down. Then compare it to today.'),
  ('What car did you learn to drive in?','Ask who taught him, too.'),
  ('Who was your best friend at fifteen?','And where are they now?'),
  ('What did your dad do for work?','This is how you meet your great-grandfather.'),
  ('What is the bravest thing you ever did?','He will say "nothing." Wait.'),
  ('What advice would you give me at my age?','Write it exactly how he says it.'),
  ('What should our family never forget?','Ask it last.')],
 'His handwriting\nbelongs in it too.','Ask him to write one answer in the book himself.',['Miller','Brown','Davis'],'20 family names · $14.99 printable PDF\nHardcover on Amazon for Smith, Williams, Brown and Johnson')

questions('d5','before they were mom and dad','6 questions to ask your parents while they are home for Christmas','You have heard the stories about you. Ask for the ones from before you.',
 [('What did you want to be when you were ten?','Then ask what changed.'),
  ('Where was your first apartment?','Ask what the rent was and who lived next door.'),
  ('What did your first date look like?','Their first date, not yours.'),
  ('What were you scared of the year I was born?','You will learn more from this one than any other.'),
  ('Which song from your teens do you still know by heart?','Ask them to sing it. Film it.'),
  ('What do you wish you had asked your parents?','Then ask them the answer, if they know it.')],
 'Write it down\nbefore 2027.','A family history book keeps their answers next to Grandma\'s and yours.',['Johnson','Hernandez','Taylor'],'The Family Story: 20 family names · $14.99 printable PDF\nAlso in our bio: The Woman Behind the Word Mom and The Man Behind the Word Dad')

questions('d7','christmas is in five days','4 generations at one table: ask each one a single question','Four questions. Four answers. One page you will keep forever.',
 [('Great-grandparents: "What do you remember about your grandparents?"','Ask the oldest person at the table. It reaches back the furthest.'),
  ('Grandparents: "What was Christmas like when you were a kid?"','Write down the food, the gifts and who was there.'),
  ('Parents: "Which tradition did you start on purpose?"','Every family has one someone chose. Find out who.'),
  ('Kids: "What do you hope our family still does in 30 years?"','Read it back to them when they are grown.')],
 'Four generations.\nOne family tree.','The Family Story opens with a four-generation tree and a maternal and paternal tree.',['Williams','Jones','Martinez'],'20 family names · $14.99 printable PDF\nHardcover on Amazon for Smith, Williams, Brown and Johnson')

# d2: meanings of all 20
def meanings():
    order=['Smith','Johnson','Williams','Brown','Jones','Garcia','Miller','Davis','Rodriguez','Martinez','Anderson','Gonzalez','Hernandez','Jackson','Lopez','Martin','Moore','Taylor','Thomas','Wilson']
    S=[hook_slide('20 of america\'s most common last names','What your last name meant before it was a name','Find yours. Send it to the cousin who thinks they know everything.',n='1/7',covers=['Smith','Johnson','Williams'])]
    for k in range(5):
        im=Image.new('RGB',(W,H),IV if k%2==0 else SA); d=ImageDraw.Draw(im); frame(d,W,H,BR)
        y=150
        for n in order[k*4:k*4+4]:
            c=cover(n,220); shadow(im,c,(120,y),blur=8,off=(0,6),a=70)
            d.text((300,y+30),n,font=CG(70,'Bold'),fill=NV)
            yy=y+115
            for ln in wrap(d,SHORT[n],CGI(44),W-420): d.text((300,yy),ln,font=CGI(44),fill=MUT); yy+=50
            y+=265
        foot(d,W,H,BR,f'{k+2}/7'); S.append(im)
    S.append(end_slide('Your name has a story.\nSo does your family.','Write the rest of it down: tree, recipes, photos and letters.',['Taylor','Lopez','Thomas'],'Meanings: FamilySearch, HowStuffWorks and FamilyEducation surname guides.\nSome origins are debated.\n20 family names · $14.99 printable PDF',n='7/7'))
    save(S,'d2')
meanings()

# d4: PDF to gift how-to
def howto():
    steps=[('Print','Print it at home, or email the file to a print shop and pick it up the same week.'),
           ('Bind','A ring binder, a disc binder, or ask the print shop for spiral binding.'),
           ('Make it theirs','Write the family name and the year on the first page by hand.'),
           ('Wrap','Brown paper, a ribbon and a tag that says: "To be filled in together."'),
           ('Hand it over','Tell them where to start: the family tree. Everything else follows.')]
    S=[hook_slide('us shipping cutoffs are this week','How to turn a PDF into a gift that looks shop-bought','No delivery truck. No waiting. Five steps.',n='1/7')]
    for i,(t,s) in enumerate(steps):
        im=Image.new('RGB',(W,H),IV if i%2==0 else SA); d=ImageDraw.Draw(im); frame(d,W,H,BR)
        d.text((120,160),f'STEP {i+1}',font=JO(30),fill=BR)
        d.text((120,210),t,font=CG(110,'Bold'),fill=NV)
        y=370
        for ln in wrap(d,s,CGI(52),W-240): d.text((120,y),ln,font=CGI(52),fill=MUT); y+=62
        names=[['Thomas'],['Jones'],['Anderson'],['Gonzalez'],['Jackson']][i]
        c=cover(names[0],560); shadow(im,c,((W-c.width)//2,max(y+50,640)))
        foot(d,W,H,BR,f'{i+2}/7'); S.append(im)
    S.append(end_slide('Download tonight.\nWrap it this weekend.','150 pages · 13 sections · 7 recipe cards · 20 photo spaces · 6 letter pages',['Smith','Davis','Miller'],'20 family names · $14.99 printable PDF\nHardcover on Amazon for Smith, Williams, Brown and Johnson',n='7/7'))
    save(S,'d4')
howto()

# d6: four kinds of last names
def kinds():
    cats=[('A job','Your ancestor was known for the work they did.',['Smith','Miller','Taylor'],'metalworker · miller · tailor'),
          ('A place','Your ancestor was known for where they lived.',['Moore'],'Moore: lived near a moor or marshland'),
          ('A nickname','Your ancestor was known for how they looked.',['Brown'],'Brown: brown hair, eyes or clothing'),
          ("A father's name",'Your ancestor was known as someone\'s son.',['Johnson','Davis','Lopez'],'-son, -s and -ez all mean "son of"')]
    S=[hook_slide('settle it at christmas dinner','Most last names began as one of four things','A job, a place, a nickname, or a father\'s name. Which is yours?',n='1/6')]
    for i,(t,s,ns,cap) in enumerate(cats):
        im=Image.new('RGB',(W,H),IV if i%2==0 else SA); d=ImageDraw.Draw(im); frame(d,W,H,BR)
        label(d,150,f'type {i+1} of 4',BR,W,26)
        ct(d,210,t,CG(110,'Bold'),NV,W)
        ct(d,350,s,CGI(50),MUT,W,mw=820)
        xs=[cover(n,420) for n in ns]; tot=sum(c.width for c in xs)+30*(len(xs)-1); x=(W-tot)//2
        for c in xs: shadow(im,c,(x,520)); x+=c.width+30
        ct(d,1010,cap,CGI(46),NV,W,mw=860)
        foot(d,W,H,BR,f'{i+2}/6'); S.append(im)
    S.append(end_slide('Which type is yours?','Send this to the cousin who will argue about it.',['Johnson','Brown','Smith'],'20 family names · $14.99 printable PDF\nHardcover on Amazon for Smith, Williams, Brown and Johnson',n='6/6'))
    save(S,'d6')
kinds()

import json; json.dump({k:[(p,dur) for p,dur in v] for k,v in reel_out.items()},open(OUT+'reels.json','w'))
print('done')
