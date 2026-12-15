# Adds the 10-a-day extras (from 15 Dec 2026) to manifest.json: Instagram reel2, carAM, carPM; Threads D, E (text only).
# Run once after extra.py. Existing entries (and their Buffer ids) are kept; extras are replaced if re-run.
import json, os, re, datetime, subprocess, sys
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..'))
MF=os.path.join(REPO,'manifest.json')
L="Click the link in the bio."
PRICE="The Family Story: 20 family names, $14.99 printable PDF. Hardcover on Amazon for Smith, Williams, Brown and Johnson."
days={'d1':'2026-12-14','d2':'2026-12-15','d3':'2026-12-16','d4':'2026-12-17','d5':'2026-12-18','d6':'2026-12-19','d7':'2026-12-20'}
reel2={
'd2':f"""3 questions to ask Grandma before Christmas is over.

What did your mother cook that nobody makes anymore? What was your street like when you were little? What's a family story you've never told us?

Ask one tonight and write the answer down before bed.

{L}

Send this to whoever sits next to Grandma.

#questionsforgrandparents #grandma #familyhistory #familystories #christmas""",
'd3':f"""3 family details to write down this Christmas, before anyone forgets.

Grandma's maiden name. The real measurements in the family recipe. The town where your great-grandparents were born.

None of them take long to ask. All of them are hard to find later.

{L}

Send this to your family's unofficial historian.

#familyhistory #genealogy #familytree #memorykeeping #ancestry""",
'd4':f"""Ask your dad these 3 questions this Christmas.

What was your dad like? What job did you hate most? What are you proudest of?

The first one is how you meet your grandfather.

{L}

Send this to your sibling and split the questions.

#questionsforparents #dad #familyhistory #familystories #christmas""",
'd5':f"""How to interview your family at Christmas dinner, in three steps.

Pick one easy question. Ask the oldest person first. Write the answers down that night, in their exact words.

{L}

Send this to whoever is hosting this year.

#familyhistory #christmasdinner #familytraditions #familystories #memorykeeping""",
'd6':f"""3 questions to ask your mom while she's home for Christmas.

What were you like at my age? What did you almost name me? What do you miss most about being young?

Ask for one story, not a summary.

{L}

Send this to your sibling. Or your mom.

#questionsforparents #mom #familyhistory #familystories #christmas""",
'd7':f"""Before 2027: 3 questions for the oldest person in your family.

Where did our family live before here? What did your grandparents do for work? What should our family never forget?

Write the answers in their words, not yours.

{L}

Send this to the cousin who'll actually ask.

#familyhistory #genealogy #grandparents #familystories #newyear""",
}
car={
('d2','pm'):f"""5 family details that disappear first. Write them down tonight.

Grandma's maiden name, where your great-grandparents were born, the real recipe measurements, how your parents met, and the family nicknames.

{PRICE}

{L}

Send this to the person who'll actually call Grandma.

#familyhistory #genealogy #familytree #memorykeeping #grandparents""",
('d3','am'):f"""How to start a family tree in one evening, with paper, a pen and one phone call.

Start with you, add your parents and all four grandparents, call the oldest relative to fill the blanks, and write "?" instead of guessing.

The Family Story opens with a four-generation tree, plus maternal and paternal trees. $14.99 printable PDF.

{L}

Send this to the cousin who always asks "how are we related?"

#familytree #genealogy #familyhistory #ancestry #genealogytips""",
('d3','pm'):f"""Recipe cards are family history. Here's how to write the family recipe the way Grandma actually makes it.

Cook it with her, measure her pinch, write down who taught her, note when it gets made, and add a photo.

The Family Story has 7 recipe cards for the dishes your family can't do without.

{L}

Send this to whoever has Grandma's best recipe.

#familyrecipes #grandmasrecipe #familyhistory #recipecards #memorykeeping""",
('d4','am'):f"""What to write in a letter to your grandkids: five prompts, one page, ten minutes.

Today's date and where you are. One thing about the world right now. A lesson you learned the hard way. A story about their parent as a kid. What you hope for them.

The Family Story has 6 letter pages for the words you want to leave behind.

{L}

Send this to a grandparent who'd write a great letter.

#legacyletter #grandparents #familyhistory #letterwriting #memorykeeping""",
('d4','pm'):f"""Last name quiz: job, place, nickname or father's name? Taylor, Moore, Brown, Wilson.

Guess each one before you swipe. Most last names started as one of these four.

{L}

Send this to a Taylor, a Moore, a Brown or a Wilson.

#surnames #lastname #familyhistory #genealogy #namemeaning""",
('d5','am'):f"""How to label old family photos before nobody remembers who's in them.

On the back, in soft pencil or a photo-safe pen: names left to right, the year (or "about"), the place, who took it, and one line about the day.

The Family Story has 20 photo spaces for the pictures that matter most.

{L}

Send this to whoever has the shoebox of old photos.

#familyphotos #oldphotos #familyhistory #genealogy #memorykeeping""",
('d5','pm'):f"""What's inside a family history book with your name on the cover?

A four-generation tree plus maternal and paternal trees, 13 sections, 7 recipe cards, 20 photo spaces and 6 letter pages. 150 pages you can print at home or at a print shop.

{PRICE}

{L}

Send this to the person you're still shopping for.

#familyhistory #giftsforgrandparents #christmasgiftideas #familytree #keepsake""",
('d6','am'):f"""Questions to ask your siblings this Christmas. Same house, same parents, completely different memories.

What's your first memory of me? Which family rule did you think was unfair? What tradition should we keep forever?

Write down both versions.

{L}

Send this to your brother or sister.

#siblings #familyhistory #familystories #christmas #familytraditions""",
('d6','pm'):f"""Guess what these last names mean: Lopez, Thomas, Martin and Smith.

Three choices each, answers on the next slide. One of them comes from a wolf and one from a Roman god.

Meanings from FamilySearch, HowStuffWorks and FamilyEducation surname guides.

{L}

Send this to a Lopez, a Thomas, a Martin or a Smith.

#surnames #lastname #namemeaning #familyhistory #genealogy""",
('d7','am'):f"""What to do with the stories you heard at Christmas, before you forget them.

Write them down within a day, note who told each one, keep their exact words, share a copy with cousins, and keep it all in one place.

The Family Story keeps the tree, stories, recipes, photos and letters together. $14.99 printable PDF.

{L}

Send this to the cousin who tells the best stories.

#familystories #familyhistory #afterchristmas #memorykeeping #genealogy""",
('d7','pm'):f"""Questions to ask your aunts and uncles. They knew your parents before you did.

What was my mom (or dad) like as a kid? What did your parents do on weekends? Which family story always gets told wrong? Who in the family am I most like?

{L}

Send this to your favorite aunt or uncle.

#familyhistory #aunt #uncle #familystories #genealogy""",
}
threads={
'd2':["What's a word only your family uses? Every family has its own private dictionary, and nobody ever writes it down.",
      "Small thing to do tonight: text your mom \"What was your grandmother's maiden name?\" See if she knows without looking it up."],
'd3':["Unpopular opinion: the family group chat is not a family archive. Nobody is scrolling back four years to find Grandpa's story.",
      "Which relative tells the same story every Christmas? Write it down this year. One day you'll want the exact words."],
'd4':["The recipe card with the stain on it is worth more than the clean typed copy. Agree?",
      "What's one thing you know about a great-grandparent? Even one detail counts. Drop it below."],
'd5':["Label the back of your photos. Names, year, place. Future you, and every future cousin, will thank you.",
      "What did your grandparents call each other? Not their names. The other thing."],
'd6':["Christmas dinner rule worth stealing: no phones until the oldest person at the table has told one story.",
      "Your last name started as a job, a place, a nickname or a father's name. Which one is yours? Guess before you look it up."],
'd7':["Things worth recording this Christmas: Grandpa's laugh, the way your aunt says grace, the noise in the kitchen. Your phone can do more than photos.",
      "The best gift this year might be a question. What's one you're asking at Christmas?"],
}
# slot -> (IST time, day offset from New York day D)
SLOTS={'carAM':('19:00',0),'carPM':('02:00',1),'threadsD':('03:00',1),'reel2':('04:00',1),'threadsE':('08:30',1)}
def due(k,slot):
    t,add=SLOTS[slot]; d=datetime.date.fromisoformat(days[k])+datetime.timedelta(days=add)
    return f'{d.isoformat()}T{t}:00+05:30'
m=[p for p in json.load(open(MF)) if p['slot'] not in SLOTS]
sha=subprocess.run(['git','-C',REPO,'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()
if len(sys.argv)>1: sha=sys.argv[1]
base=f'https://raw.githubusercontent.com/TheFlavorofink/flavorofinks-instagram/{sha}/campaign/growth-week-2026-12-14/'
new=[]
for k in ['d2','d3','d4','d5','d6','d7']:
    for (kk,part),text in car.items():
        if kk!=k: continue
        slot='car'+part.upper(); folder=f'car-{k}-{part}/'
        imgs=sorted(os.listdir(os.path.join(REPO,folder)))
        new.append({'ny_day':days[k],'key':k,'slot':slot,'dueAt':due(k,slot),'channel':'instagram','type':'post','text':text,
                    'media':folder,'image_urls':[base+folder+f for f in imgs],'buffer_status':'not_created','buffer_post_id':None})
    new.append({'ny_day':days[k],'key':k,'slot':'reel2','dueAt':due(k,'reel2'),'channel':'instagram','type':'reel','text':reel2[k],
                'media':f'reel2-{k}.mp4','video_url':base+f'reel2-{k}.mp4','buffer_status':'not_created','buffer_post_id':None})
    for i,s in enumerate(['threadsD','threadsE']):
        new.append({'ny_day':days[k],'key':k,'slot':s,'dueAt':due(k,s),'channel':'threads','type':'post','text':threads[k][i],
                    'buffer_status':'not_created','buffer_post_id':None})
allp=sorted(m+new,key=lambda p:p['dueAt'])
for p in allp:
    assert len(re.findall(r'#\w',p['text']))<=5,(p['key'],p['slot'])
    if p['channel']=='instagram': assert L in p['text'],(p['key'],p['slot'])
json.dump(allp,open(MF,'w'),indent=1,ensure_ascii=False)
from collections import Counter
print(len(allp),Counter(p['ny_day'] for p in allp))
