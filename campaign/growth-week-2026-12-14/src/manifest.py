import json
LINK_LINE="Click the link in the bio."
HC="Hardcover on Amazon for Smith, Williams, Brown and Johnson."
days=['2026-12-14','2026-12-15','2026-12-16','2026-12-17','2026-12-18','2026-12-19','2026-12-20']
reel={
'd1':"""What do Smith, Johnson and Williams actually mean? The three most common last names in America, decoded.

Smith: someone who worked metal (Old English smitan, "to strike").
Johnson: "son of John."
Williams: from William, "resolute protector."

Each one has its own family history book, The Family Story: a four-generation tree, recipe cards, photo pages and letters. $14.99 printable PDF. """+HC+"""

"""+LINK_LINE+"""

Send this to a Smith, a Johnson or a Williams.

#surnames #lastname #familyhistory #genealogy #namemeaning""",
'd2':"""Last name meanings: Brown, Jones and Garcia.

Brown: a nickname for brown hair, eyes or clothing.
Jones: the Welsh form of "John's son."
Garcia: from the Basque region of Spain, often read as "bear" (historians still debate it).

Your name is the first line of your family's story. The rest is yours to write down.

"""+LINK_LINE+"""

Send this to a Brown, a Jones or a Garcia.

#surnames #lastname #familyhistory #hispanicheritage #genealogy""",
'd3':"""Your last name might be your ancestor's job title. Or their dad's name.

Miller: the person who ground the village grain.
Davis: "son of David," from the Welsh tradition.
Rodriguez: "son of Rodrigo," a name tied to fame.

Ask the oldest person at your Christmas table what they know about where your name came from. Then write it down.

"""+LINK_LINE+"""

Send this to a Miller, a Davis or a Rodriguez.

#surnames #lastname #familyhistory #genealogy #ancestry""",
'd4':"""Anderson, Martinez, Gonzalez: three last names that all mean "son of."

-son is the English and Scandinavian way. -ez is the Spanish way.
Anderson: son of Andrew. Martinez: son of Martin. Gonzalez: son of Gonzalo.

Somewhere back there is the one person your whole family is named after.

"""+LINK_LINE+"""

Send this to an Anderson, a Martinez or a Gonzalez.

#surnames #lastname #familyhistory #hispanicheritage #genealogy""",
'd5':"""Which last name comes from a wolf? Lopez.

Lopez: "son of Lope," from the Latin lupus, wolf.
Hernandez: "son of Hernando" (Fernando), often read as "bold voyager."
Jackson: "son of Jack," and Jack came from John.

"""+LINK_LINE+"""

Send this to a Lopez, a Hernandez or a Jackson.

#surnames #lastname #familyhistory #genealogy #namemeaning""",
'd6':"""Which last name comes from a Roman god? Martin.

Martin: from Martinus, "of Mars," the Roman god of war.
Moore: someone who lived near a moor or marshland.
Taylor: the tailor, the one who cut and sewed the clothes.

Every family book in our collection starts with the name on the cover and a four-generation tree inside.

"""+LINK_LINE+"""

Send this to a Martin, a Moore or a Taylor.

#surnames #lastname #familyhistory #genealogy #ancestry""",
'd7':"""Thomas comes from an Aramaic word for "twin." Wilson simply means "son of Will."

That's 20 of America's most common last names decoded this week. If yours was one of them, The Family Story has a book with your name on the cover: tree, recipes, photos, letters. $14.99 printable PDF, ready to print before Christmas.

"""+LINK_LINE+"""

Send this to a Thomas or a Wilson.

#surnames #lastname #familyhistory #genealogy #christmasgiftideas""",
}
car={
'd1':"""Questions to ask Grandma this Christmas, before the dishes are done 🤍

Pick one. Ask it at the table. Write the answer down tonight, because voice notes get lost and paper stays.

Our favourite is number 4.

The Family Story has a page for every one of these answers: 150 pages, a four-generation tree, 7 recipe cards and 6 letter pages. 20 family names, $14.99 printable PDF. """+HC+"""

"""+LINK_LINE+"""

Send this to whoever is sitting next to Grandma on the 25th.

#questionsforgrandparents #grandma #familyhistory #christmas #memorykeeping""",
'd2':"""What does your last name mean? 20 of America's most common surnames, from Smith to Wilson.

Some were jobs. Some were nicknames. Most were "son of" someone.

Meanings come from FamilySearch, HowStuffWorks and FamilyEducation surname guides; some origins (like Garcia) are still debated.

Every name here has its own family history book. """+LINK_LINE+"""

Send this to the cousin who thinks they know everything about your family.

#surnames #lastname #familyhistory #genealogy #namemeaning""",
'd3':"""Questions to ask Grandpa before New Year. Most grandpas say "nothing much happened." Then you ask question 4.

Write his answers down the way he says them. Better yet, hand him the pen.

The Family Story: 20 family names, $14.99 printable PDF. """+HC+"""

"""+LINK_LINE+"""

Send this to the grandkid who always gets Grandpa talking.

#questionsforgrandparents #grandpa #familyhistory #familystories #christmas""",
'd4':"""US shipping cutoffs are this week. Here's how to turn a printable PDF into a Christmas gift that looks shop-bought.

1. Print it at home or send the file to a print shop.
2. Bind it: ring binder, disc binder or spiral.
3. Write the family name and year on page one.
4. Wrap it with a tag: "To be filled in together."
5. Tell them to start with the family tree.

Save this for the night before Christmas Eve.

The Family Story: 150 pages, 13 sections, 20 family names, $14.99 printable PDF.

"""+LINK_LINE+"""

Send this to your friend who still hasn't bought a single gift.

#lastminutegifts #christmasgiftideas #diygifts #familyhistory #giftsforgrandparents""",
'd5':"""Questions to ask your parents while they're home for Christmas: the ones from before they were Mom and Dad.

Number 4 is the one people tell us they wish they had asked sooner.

We wrote two books for exactly this: The Woman Behind the Word Mom and The Man Behind the Word Dad, plus The Family Story in 20 family names. All $14.99 printable PDF.

"""+LINK_LINE+"""

Send this to your sibling and split the questions.

#questionsforparents #mom #dad #familyhistory #memorykeeping""",
'd6':"""Most last names began as one of four things: a job, a place, a nickname, or a father's name.

Smith, Miller and Taylor were jobs. Moore was a place. Brown was a nickname. Johnson, Davis and Lopez were all "son of" someone.

Which type is yours?

"""+LINK_LINE+"""

Send this to the cousin who will argue about it at Christmas dinner.

#surnames #lastname #familyhistory #genealogy #ancestry""",
'd7':"""Christmas is in five days. If four generations will be at one table, ask each of them one question.

Great-grandparents (or the oldest person there): what do you remember about your grandparents?
Grandparents: what was Christmas like when you were a kid?
Parents: which tradition did you start on purpose?
Kids: what do you hope our family still does in 30 years?

The Family Story opens with a four-generation tree plus maternal and paternal trees. 20 family names, $14.99 printable PDF.

"""+LINK_LINE+"""

Send this to the person hosting Christmas this year.

#familytree #familyhistory #generations #christmas #familytraditions""",
}
threads={
'd1':["What's the one question you wish you'd asked a grandparent while you still could?",
      "Smith comes from the Old English word for \"to strike.\" Somewhere back there, a Smith was hammering metal all day. What does your last name mean? I'll look it up.",
      "Christmas dinner idea: before dessert, everyone answers one question. \"What did Christmas morning look like when you were eight?\" The oldest person goes first. Trust me."],
'd2':["Hot take: the best family heirloom isn't jewellery. It's a recipe card in someone's handwriting.",
      "Garcia is one of the most common last names in America, and historians still argue about what it means. Some say \"bear,\" some say it's older than Spanish itself. Anyone here a Garcia?",
      "If you only ask your grandparents one thing this Christmas, make it: \"Who taught you to cook?\" The recipe is good. The story is better."],
'd3':["Grandpas who say \"nothing much happened\" usually have the best stories. You just have to ask the right question. What's yours?",
      "Rodriguez means \"son of Rodrigo.\" Davis means \"son of David.\" Half of America is walking around named after one person's dad.",
      "Shipping cutoffs are this week. If you're still stuck on a gift for a grandparent, something they fill in beats something they unwrap and forget. A printable family history book is $14.99 on our profile, no shipping."],
'd4':["-son and -ez mean the same thing. Anderson, Martinez, Gonzalez: all \"son of.\" What's the oldest name you know in your family tree?",
      "The thing nobody tells you about family history: the questions get harder to ask every year you wait.",
      "A printed PDF in a binder with a handwritten tag is a real gift. Fight me."],
'd5':["Lopez comes from the Latin word for wolf. That's it. That's the post. (Lopezes, you're welcome.)",
      "Ask your mom what she wanted to be when she was ten. Then ask what changed. Report back.",
      "Things you can't buy back later: your grandmother's voice telling the story, and the exact way she wrote her recipes."],
'd6':["Smith, Miller, Taylor were jobs. Moore was a place. Brown was a nickname. Johnson was \"son of John.\" Which kind is your last name?",
      "Martin comes from Mars, the Roman god of war. Every Martin you know is, technically, named after a war god.",
      "Six days to Christmas. If someone at your table is over 80, ask them one question and write the answer down. That's the whole gift."],
'd7':["Four generations at one table this Christmas? Ask each one a single question and keep the answers in one place. You'll read them for decades.",
      "Thomas means \"twin\" in Aramaic. Wilson means \"son of Will.\" That's 20 last names decoded this week. Which one should we do next?",
      "Last call for gifts that need no shipping: our family history book is a printable PDF, $14.99, 20 family names. Link on our profile."],
}
IST=[('threadsA','T19:30:00+05:30',0),('reel','T22:30:00+05:30',0),('threadsB','T23:30:00+05:30',0),('carousel','T05:30:00+05:30',1),('threadsC','T07:00:00+05:30',1)]
import datetime
posts=[]
for i,k in enumerate(['d1','d2','d3','d4','d5','d6','d7']):
    d=datetime.date.fromisoformat(days[i])
    for slot,t,add in IST:
        due=(d+datetime.timedelta(days=add)).isoformat()+t
        p={'ny_day':days[i],'key':k,'slot':slot,'dueAt':due}
        if slot=='reel': p.update(channel='instagram',type='reel',text=reel[k],media=f'reel-{k}.mp4')
        elif slot=='carousel': p.update(channel='instagram',type='post',text=car[k],media=f'car-{k}/')
        else: p.update(channel='threads',type='post',text=threads[k]['ABC'.index(slot[-1])])
        posts.append(p)
json.dump(posts,open('/home/claude/flavorofinks-instagram/campaign/growth-week-2026-12-14/manifest.json','w'),indent=1,ensure_ascii=False)
import re
for p in posts:
    n=len(re.findall(r'#\w',p['text'])); assert n<=5,(p['key'],n)
print(len(posts))
