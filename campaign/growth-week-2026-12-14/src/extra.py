# Extra week-1 posts for the 10-a-day schedule (from 15 Dec 2026): per New York day one more Reel
# (reel2), two more carousels (carAM, carPM). Threads extras are text only and live in manifest_extra.py.
# Helpers and look come from week.py (everything above its REEL FRAMES section).
import os, json, subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'week.py')).read().split('# ------------- REEL FRAMES')[0])
W,H=1080,1350; RW,RH=1080,1920
REPO=os.path.abspath(os.path.join(HERE,'..'))
OUT='/home/claude/build/week-extra/'; os.makedirs(OUT,exist_ok=True)
LINE2='20 family names · $14.99 printable PDF\nHardcover on Amazon for Smith, Williams, Brown and Johnson'

# ---- shared carousel pieces (same look as week.py) ----
def hook_slide(top,big,small,n=None,covers=None):
    im=Image.new('RGB',(W,H),IV); d=ImageDraw.Draw(im); frame(d,W,H,BR)
    label(d,170,top,BR,W,26)
    y=ct(d,240,big,CG(92,'Bold'),NV,W,mw=880,gap=1.06)
    rule(d,y+40,W,BR)
    y=ct(d,y+90,small,CGI(46),NV,W,mw=820)
    if covers:
        xs=[cover(c,330) for c in covers]; tot=sum(c.width for c in xs)+34*(len(xs)-1); x=(W-tot)//2
        for c in xs: shadow(im,c,(x,max(y+50,840))); x+=c.width+34
    else: ct(d,H-260,'keep swiping',CV(56),BR,W)
    foot(d,W,H,BR,n); return im
def end_slide(big,small,cov,line2,n=None):
    im=Image.new('RGB',(W,H),NV); d=ImageDraw.Draw(im); frame(d,W,H,BR)
    y=ct(d,150,big,CG(80,'Bold'),IV,W,mw=860,gap=1.08)
    y=ct(d,y+30,small,CGI(44),BL,W,mw=820)
    xs=[cover(c,380) for c in cov]; tot=sum(c.width for c in xs)+30*(len(xs)-1); x=(W-tot)//2
    for c in xs: shadow(im,c,(x,y+50)); x+=c.width+30
    ct(d,y+50+380+60,line2,JO(28),BL,W,mw=860,gap=1.4)
    label(d,H-190,'click the link in the bio',IV,W,26)
    foot(d,W,H,BR,n); return im
def step_slide(i,tag,t,s,name,n):
    im=Image.new('RGB',(W,H),IV if i%2==0 else SA); d=ImageDraw.Draw(im); frame(d,W,H,BR)
    d.text((120,160),f'{tag} {i+1}',font=JO(30),fill=BR)
    y=210
    for ln in wrap(d,t,CG(88,'Bold'),W-240): d.text((120,y),ln,font=CG(88,'Bold'),fill=NV); y+=96
    y+=20
    for ln in wrap(d,s,CGI(50),W-240): d.text((120,y),ln,font=CGI(50),fill=MUT); y+=60
    c=cover(name,min(560,H-260-max(y+50,600))); shadow(im,c,((W-c.width)//2,max(y+50,600)))
    foot(d,W,H,BR,n); return im
def q_slide(num,q,note,bg,n):
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); frame(d,W,H,BR)
    d.text((120,150),f'{num:02d}',font=CG(120,'Bold'),fill=BR)
    y=300
    for ln in wrap(d,q,CG(72,'Bold'),W-240): d.text((120,y),ln,font=CG(72,'Bold'),fill=NV); y+=82
    y+=20
    for ln in wrap(d,note,CGI(42),W-240): d.text((120,y),ln,font=CGI(42),fill=MUT); y+=52
    ly=max(y+80,860); d.text((124,ly-80),'their answer:',font=CV(52),fill=SG)
    for j in range(3): d.line((120,ly+j*110,W-120,ly+j*110),fill=BR,width=2)
    foot(d,W,H,BR,n); return im
def save(S,name):
    d0=os.path.join(REPO,name); os.makedirs(d0,exist_ok=True)
    for f in os.listdir(d0): os.remove(os.path.join(d0,f))
    for i,s in enumerate(S): s.save(os.path.join(d0,f'{i+1:02d}.jpg'),quality=92)

def steps(name,tag,top,big,small,items,names,endbig,endsmall,cov,line2=LINE2):
    N=len(items)+2; S=[hook_slide(top,big,small,n=f'1/{N}')]
    for i,(t,s) in enumerate(items): S.append(step_slide(i,tag,t,s,names[i],f'{i+2}/{N}'))
    S.append(end_slide(endbig,endsmall,cov,line2,n=f'{N}/{N}')); save(S,name)
def questions(name,top,big,small,qs,endbig,endsmall,cov,line2=LINE2):
    N=len(qs)+2; S=[hook_slide(top,big,small,n=f'1/{N}')]
    for i,(q,nt) in enumerate(qs): S.append(q_slide(i+1,q,nt,IV if i%2==0 else SA,f'{i+2}/{N}'))
    S.append(end_slide(endbig,endsmall,cov,line2,n=f'{N}/{N}')); save(S,name)
def quiz(name,top,big,small,rows,endbig,endsmall,cov,line2=LINE2,pre='{} is'):
    # rows: (surname, question line, options, answer title, answer text)
    N=len(rows)*2+2; S=[hook_slide(top,big,small,n=f'1/{N}',covers=[r[0] for r in rows[:3]])]; k=2
    for i,(sn,ql,opts,at,ax) in enumerate(rows):
        im=Image.new('RGB',(W,H),IV); d=ImageDraw.Draw(im); frame(d,W,H,BR)
        label(d,150,f'name {i+1} of {len(rows)}',BR,W,26)
        ct(d,200,sn,CG(130,'Bold'),NV,W)
        c=cover(sn,520); shadow(im,c,((W-c.width)//2,370))
        y=ct(d,950,ql,CGI(48),NV,W,mw=880)
        ct(d,y+10,'   ·   '.join(opts),JO(32),MUT,W,mw=900,gap=1.5)
        ct(d,H-210,'swipe for the answer',CV(52),BR,W)
        foot(d,W,H,BR,f'{k}/{N}'); S.append(im); k+=1
        im=Image.new('RGB',(W,H),NV); d=ImageDraw.Draw(im); frame(d,W,H,BR)
        label(d,260,pre.format(sn),BL,W,30)
        y=ct(d,340,at,CG(110,'Bold'),IV,W,mw=880,gap=1.05)
        rule(d,y+40,W,BR)
        ct(d,y+100,ax,CGI(56),BL,W,mw=840)
        foot(d,W,H,BR,f'{k}/{N}'); S.append(im); k+=1
    S.append(end_slide(endbig,endsmall,cov,line2,n=f'{N}/{N}')); save(S,name)

# ---- question reels (frames -> mp4 with the original music of family-story/2026-12-13) ----
def qreel(key,hook,sub,qs,end,cov):
    d0=OUT+f'reel2-{key}/'; os.makedirs(d0,exist_ok=True); fr=[]
    im=Image.new('RGB',(RW,RH),NV); d=ImageDraw.Draw(im); frame(d,RW,RH)
    y=ct(d,620,hook,CG(100,'Bold'),IV,RW,mw=900,gap=1.08); ct(d,y+50,sub,CGI(54),BL,RW,mw=860)
    p=d0+'0.jpg'; im.save(p,quality=93); fr.append((p,2.8))
    for i,(q,nt) in enumerate(qs):
        im=Image.new('RGB',(RW,RH),IV if i%2==0 else SA); d=ImageDraw.Draw(im); frame(d,RW,RH)
        d.text((130,260),f'{i+1:02d}',font=CG(150,'Bold'),fill=BR)
        y=450
        for ln in wrap(d,q,CG(88,'Bold'),RW-260): d.text((130,y),ln,font=CG(88,'Bold'),fill=NV); y+=98
        y+=24
        for ln in wrap(d,nt,CGI(54),RW-260): d.text((130,y),ln,font=CGI(54),fill=MUT); y+=66
        ly=max(y+130,1200); d.text((134,ly-90),'write it down:',font=CV(58),fill=SG)
        for j in range(3): d.line((130,ly+j*120,RW-130,ly+j*120),fill=BR,width=2)
        p=d0+f'{i+1}.jpg'; im.save(p,quality=93); fr.append((p,4.0))
    im=Image.new('RGB',(RW,RH),NV); d=ImageDraw.Draw(im); frame(d,RW,RH)
    y=ct(d,560,end,CG(92,'Bold'),IV,RW,mw=900,gap=1.1); rule(d,y+50,RW)
    y=ct(d,y+110,'Keep the answers in your family\'s own book: tree, recipes, photos and letters.',CGI(48),BL,RW,mw=840)
    xs=[cover(n,330) for n in cov]; tot=sum(c.width for c in xs)+40*(len(xs)-1); x=(RW-tot)//2
    for c in xs: shadow(im,c,(x,y+60)); x+=c.width+40
    label(d,y+470,'the family story · link in bio',BR,RW,26)
    p=d0+f'{len(qs)+1}.jpg'; im.save(p,quality=93); fr.append((p,3.6))
    tot=sum(t for _,t in fr)-0.35*(len(fr)-1)
    FS=os.path.join(REPO,'..','family-story','2026-12-13')
    wav=OUT+f'music-{key}.wav'; subprocess.run(['python3',os.path.join(FS,'music.py'),wav,str(tot+0.5)],check=True)
    subprocess.run(['bash',os.path.join(FS,'reel.sh'),os.path.join(REPO,f'reel2-{key}.mp4'),wav]+[f'{p}:{t}' for p,t in fr],check=True)

REEL2={
 'd2':('3 questions to ask Grandma before Christmas is over','Ask one tonight.',
       [('What did your mother cook that nobody makes anymore?','Ask her to walk you through it.'),
        ('What was your street like when you were little?','Ask who lived next door.'),
        ("What's a family story you've never told us?",'Then just listen.')],'Send this to whoever sits next to Grandma.',['Garcia','Smith','Moore']),
 'd3':('3 things to write down this Christmas','Before anyone forgets.',
       [("Grandma's maiden name",'And her mother\'s, too.'),
        ('The real measurements in the family recipe','"A pinch" is not a measurement. Watch her, then write it down.'),
        ('Where your great-grandparents were born','The town, not just the country.')],"Send this to your family's unofficial historian.",['Miller','Jones','Rodriguez']),
 'd4':('Ask your dad these 3 questions this Christmas','He has more stories than he lets on.',
       [('What was your dad like?','This is how you meet your grandfather.'),
        ('What job did you hate most?','Every dad has one.'),
        ('What are you proudest of?','He will say "you." Ask again.')],'Send this to your sibling. Split the questions.',['Anderson','Taylor','Jackson']),
 'd5':('How to interview your family at Christmas dinner','Three steps. No recorder needed.',
       [('Pick one question','Keep it easy: "What was Christmas like when you were eight?"'),
        ('Ask the oldest person first','Then go around the table.'),
        ('Write the answers down that night','Who said it, and their exact words.')],"Send this to whoever is hosting this year.",['Hernandez','Gonzalez','Lopez']),
 'd6':('3 questions to ask your mom while she is home','The ones from before she was Mom.',
       [('What were you like at my age?','Ask for one story, not a summary.'),
        ('What did you almost name me?','Every family has a runner-up.'),
        ('What do you miss most about being young?','Let her take her time.')],'Send this to your sibling. Or your mom.',['Martinez','Davis','Brown']),
 'd7':('Before 2027: 3 questions for the oldest person in your family','Write the answers in their words.',
       [('Where did our family live before here?','Write down every town they name.'),
        ('What did your grandparents do for work?','Some last names started as jobs.'),
        ('What should our family never forget?','Ask it last.')],"Send this to the cousin who'll actually ask.",['Thomas','Wilson','Martin']),
}

def build_carousels():
    steps('car-d2-pm','DETAIL','write them down tonight','5 family details that disappear first','Nobody thinks to ask until nobody can answer.',
      [("Grandma's maiden name","And her mother's. Maiden names are easy to lose in a family tree."),
       ('Where your great-grandparents were born','The town, not just the country.'),
       ('The real recipe measurements','"A handful" means something. Watch, measure, write it down.'),
       ('How your parents met','The real version, with the date.'),
       ('Family nicknames','Who had them, and who gave them.')],
      ['Wilson','Jones','Garcia','Taylor','Jackson'],'Write it all\nin one place.','The Family Story has pages for the tree, the recipes and the stories.',['Wilson','Jones','Martinez'])
    steps('car-d3-am','STEP','no account needed','How to start a family tree in one evening','Paper, a pen and one phone call to the oldest relative.',
      [('Start with you','Your name, birthday and birthplace. Then your brothers and sisters.'),
       ('Add your parents',"Full names, including your mom's maiden name."),
       ('Add all four grandparents',"Write what you know. Leave blanks for what you don't."),
       ('Call the oldest relative','Read them the blanks and let them fill in what they can.'),
       ('Write "?" instead of guessing','And note who told you each fact.')],
      ['Johnson','Hernandez','Taylor','Moore','Davis'],'Four generations\non one page.','The Family Story opens with a four-generation tree, plus maternal and paternal trees.',['Johnson','Hernandez','Taylor'])
    steps('car-d3-pm','STEP','recipe cards are family history','Write the family recipe the way Grandma actually makes it','The card in her handwriting is worth more than any printed copy.',
      [('Cook it with her',"Don't ask for the recipe. Ask to help make it."),
       ('Measure her pinch','Catch it in a spoon before it goes in. Write the real amount.'),
       ('Write who taught her','A recipe has a family tree, too.'),
       ("Note when it's made",'Christmas Eve? Sunday dinner? Only when someone is sick?'),
       ('Add a photo','Of the dish, the cook and the kitchen.')],
      ['Garcia','Miller','Lopez','Brown','Smith'],'Keep it with\nthe family story.',"The Family Story has 7 recipe cards for the dishes your family can't do without.",['Garcia','Miller','Lopez'])
    steps('car-d4-am','PROMPT','a letter they will read in 30 years','What to write in a letter to your grandkids','Five prompts. One page. Ten minutes.',
      [("Today's date and where you are","Sounds small. It won't be, in 30 years."),
       ('One thing about the world right now','Prices, phones, the songs on the radio.'),
       ('A lesson you learned the hard way',"They'll ignore it now. They'll need it later."),
       ('A story about their parent as a kid','The one their parent hopes you never tell.'),
       ('What you hope for them','Write it plainly. Sign it by hand.')],
      ['Davis','Thomas','Gonzalez','Martin','Wilson'],'Six letter pages,\nready to fill.','The Family Story has 6 letter pages for the words you want to leave behind.',['Davis','Thomas','Gonzalez'])
    quiz('car-d4-pm','settle it at the table',"Job, place, nickname or father's name?",'Guess what each last name started as. Answers on the next slide.',
      [('Taylor','How did Taylor start?',['job','place','nickname',"father's name"],'a job','The tailor: the person who cut and sewed the clothes.'),
       ('Moore','How did Moore start?',['job','place','nickname',"father's name"],'a place','Someone who lived near a moor or marshland.'),
       ('Brown','How did Brown start?',['job','place','nickname',"father's name"],'a nickname','Someone known for brown hair, eyes or clothing.'),
       ('Wilson','How did Wilson start?',['job','place','nickname',"father's name"],"a father's name",'"Son of Will."')],
      'How many did\nyou get?','Send it to the family member who thinks they know everything.',['Taylor','Moore','Brown'])
    steps('car-d5-am','TIP','photo night','How to label old family photos before nobody remembers','Five things to write on the back. Use a soft pencil or a photo-safe pen.',
      [('Names, left to right','Write "unknown" for anyone nobody can name yet.'),
       ('The year','Or your best guess, with "about" in front.'),
       ('The place','The town, the house, or whose backyard.'),
       ('Who took it','Sometimes the photographer is the story.'),
       ('One line about the day','A wedding? A Sunday? The new car?')],
      ['Jackson','Smith','Anderson','Rodriguez','Martinez'],'20 photo spaces,\nwaiting.','The Family Story has 20 photo spaces for the pictures that matter most.',['Jackson','Smith','Anderson'])
    steps('car-d5-pm','INSIDE','a look inside','What is inside a family history book',"One book. Your family's name on the cover. Four generations inside.",
      [('A four-generation tree','Plus a maternal tree and a paternal tree.'),
       ('13 sections','Roots, important people, traditions, milestones and more.'),
       ('7 recipe cards',"For the dishes your family can't do without."),
       ('20 photo spaces','For the pictures worth keeping.'),
       ('6 letter pages','For the words you want to leave behind.')],
      ['Hernandez','Smith','Garcia','Moore','Thomas'],'20 family names.\nFind yours.','150 pages. Print it at home or at a print shop.',['Rodriguez','Johnson','Lopez'])
    questions('car-d6-am','they remember it differently','Questions to ask your siblings this Christmas','Same house. Same parents. Completely different memories.',
      [("What's your first memory of me?",'Brace yourself.'),
       ('Which family rule did you think was unfair?','Compare notes.'),
       ('What tradition should we keep forever?','Then make a plan to keep it.'),
       ('What do you remember about our grandparents that I might not?','Swap stories. Write both down.'),
       ('What should we ask Mom and Dad before it is too late?','Make the list together.')],
      'Write both\nversions down.','Every family story has more than one side.',['Rodriguez','Jones','Martin'])
    quiz('car-d6-pm','guess before you swipe','Guess what these last names mean','Four names. Three choices each. Answers on the next slide.',
      [('Lopez','What does Lopez come from?',['wolf','bear','twin'],'wolf','"Son of Lope," from the Latin lupus: wolf.'),
       ('Thomas','What does Thomas mean?',['king','twin','sailor'],'twin','From an Aramaic word meaning "twin."'),
       ('Martin','Where does Martin come from?',['a small bird','Mars','a stonemason'],'Mars','From Martinus, "of Mars," the Roman god of war.'),
       ('Smith','What did a Smith do?',['farmed','worked metal','baked bread'],'worked metal','From Old English smitan, "to strike."')],
      'How many did\nyou get?','Meanings: FamilySearch, HowStuffWorks and FamilyEducation surname guides.',['Lopez','Thomas','Martin'],pre='the answer for {}')
    steps('car-d7-am','STEP','before you forget them','What to do with the stories you heard at Christmas','Five steps for the week after.',
      [('Write them down within a day','While the exact words are still fresh.'),
       ('Note who told it','And when. It matters later.'),
       ('Keep their exact words','Their phrases are the part worth keeping.'),
       ('Share a copy with cousins',"One person's notes become the whole family's."),
       ('Keep it all in one place','Not across five phones and a group chat.')],
      ['Smith','Hernandez','Wilson','Jones','Miller'],'One book.\nThe whole family.','The Family Story keeps the tree, stories, recipes, photos and letters together.',['Smith','Hernandez','Wilson'])
    questions('car-d7-pm',"the family's best storytellers",'Questions to ask your aunts and uncles','They knew your parents before you did.',
      [('What was my mom (or dad) like as a kid?','Get names, places and the trouble they got into.'),
       ('What did your parents do on weekends?','This is your grandparents, unfiltered.'),
       ('What was the house you grew up in like?','Ask them to draw the floor plan.'),
       ('Which family story always gets told wrong?','Get the right version.'),
       ('Who in the family am I most like?','Be ready for the answer.')],
      'Their stories\nare yours too.',"Write them down in your family's own book.",['Gonzalez','Davis','Moore'])

if __name__=='__main__':
    import sys
    if 'car' in sys.argv[1:] or len(sys.argv)==1: build_carousels()
    if 'reel' in sys.argv[1:] or len(sys.argv)==1:
        for k,v in REEL2.items(): qreel(k,*v)
    print('done')
