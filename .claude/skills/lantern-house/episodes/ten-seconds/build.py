"""Ten Seconds: single source for the story. Writes slides.json, higgsfield-paste.md, copy-page/index.html and README.md's table."""
import json, pathlib
H=pathlib.Path(__file__).parent
V={i:json.loads((H/'fatihah.json').read_text('utf-8-sig'))['verse'][f'verse_{i}'].replace('\ufeff','') for i in range(1,8)}
REF=dict(rayan='089ec093-e2d0-431b-84b6-672f7e83f698',
 kareem='134fbc30-50c9-406e-8489-297a34cd901f',salma='29471bde-aab5-4e86-8ca9-91c12748ca42',whisper='6f45d356-f36f-4a05-8f68-755b6bc8a951')
LOOK=dict(
 rayan="Rayan, the son, from his attached sheet (boy of 9, big round black curly afro, light-blue crew-neck tee with a small gold crescent on the chest, rust-orange backpack, dark-blue jeans rolled at the ankle, white sneakers with mustard laces)",
 kareem="Kareem, the father, from his attached sheet (38, short black curly hair, full black beard, sky-blue button-up shirt with sleeves rolled to the forearm, brown belt, dark charcoal trousers, brown loafers)",
 salma="Salma, the mother, from her attached picture (35, rust-terracotta hijab, ankle-length kaftan in blue, burnt-orange and mustard African wax print, gold bangles on both wrists)",
 whisper="The Whisper from his attached sheet (lean cartoon figure, crimson oversized tee, smoke-grey jeans, spiky flame-shaped dark hair, amber eyes, sly comic grin, wisps of violet smoke, slightly translucent; playful, not scary, no horns)")
WATCH="his father's black wristwatch, far too big, hanging loose on his left wrist"
# n, who, place label, scene, bubble, caption, verse, answer, same-place-as
S=[
(1,['kareem','salma','rayan'],"Coast road above the sea",f"Epic wide shot from a green hilltop: a red coast road curves down to a sparkling blue sea with palm trees and tiny fishing boats; Kareem, Salma and Rayan stand with their backs to us beside a cream saloon car with a loaded roof rack, Rayan in the middle holding both their hands",None,"A family story about Surah Al-Fatihah",None,None,None),
(2,['rayan'],"School yard, afternoon","A sunny West African school yard with a mango tree and children playing far behind, out of focus: Rayan jumps in the air, triumphant, holding up a black wristwatch like a trophy",('Rayan',"Al-Fatihah in TEN seconds! New record!",'speech'),"After Qur'an class.",None,None,None),
(3,['salma'],"School gate","Outside a yellow school gate with a pink bougainvillea and a parked bicycle, warm afternoon sun: medium shot of Salma bending slightly forward, hands together, proud and curious, a playful look in her eyes",('Salma',"MashaAllah! And what did you say to Allah?",'speech'),"Mama asks him one question.",None,None,None),
(4,['rayan'],"Painted school wall","In front of a school wall painted with plain bright shapes: close-up of Rayan, his grin fading, eyes looking up to one side, scratching his curls, the black wristwatch dangling from his fingers",('Rayan',"Um… I don't know.",'speech'),"He knew every word, but not what he was saying.",None,None,None),
(5,['kareem','salma','rayan'],"Inside the family car, early morning",f"Inside a cream saloon car seen from the bonnet through the windscreen, early morning light on a busy street: Kareem at the wheel with his hand on the key, Salma in the passenger seat smiling back, Rayan leaning forward between the front seats, {WATCH}",('Kareem',"To the sea! What do we say first?",'speech'),None,(1,"In the Name of Allah, the Most Gracious, the Most Merciful."),None,None),
(6,['salma','rayan'],"Waterfall in the rainforest",f"A tall waterfall in deep green rainforest, a small rainbow in the spray, blue butterflies, monkeys in the vines: Rayan stands on a wet rock with his arms wide open and his head back in wonder, {WATCH}; Salma stands beside him, laughing, one hand on his shoulder",('Rayan',"Mama… who looks after ALL of this?",'speech'),None,(2,"All praise and thanks be to Allah, the Lord of all that exists."),None,None),
(7,['salma','rayan'],"Palm grove, dappled light",f"A quiet palm grove with dappled light and a fallen coconut: Rayan sits on a log with a small scrape on his knee and one tear on his cheek; Salma kneels in front of him, gently tying a clean orange cloth round the knee, looking up at him with great love",None,"In Arabic, a mother's womb is ‘raham’. Allah took its name from His own: Ar‑Rahman.",(3,"The Most Gracious, the Most Merciful."),None,None),
(8,['rayan','whisper'],"Potters' village, rows of clay pots","A potters' village by the road, hundreds of red clay pots drying in rows in the sun, nobody around: one big pot lies broken with a football among the pieces; Rayan stands over it with both hands on his head; the Whisper leans over his shoulder pointing away, his side of the picture tinted violet",('The Whisper',"Run! Nobody saw you.",'whisper'),"Then his ball hit the biggest pot.",None,None,None),
(9,['kareem','rayan'],"Between the pots, father and son","The same potters' village: Kareem crouches down to Rayan's height between the rows of clay pots, both hands on the boy's shoulders, serious but kind; Rayan looks at the ground, the broken pot beside them",('Kareem',"Allah saw. One Day, He will ask us.",'speech'),None,(4,"The Owner of the Day of Recompense."),None,8),
(10,['rayan'],"Potter's workshop door","The shady doorway of a potter's thatched workshop, a potter's wheel and wet clay inside: Rayan holds out his own small handful of coins to a kind old potter woman in a clay-stained indigo wrapper and headscarf, his eyes honest and nervous; she smiles with surprise",('Rayan',"It was me. I'm sorry.",'speech'),"The hard thing, and the right thing.",None,None,None),
(11,['rayan'],"Rope bridge above the forest",f"High above the misty rainforest, a long narrow rope bridge with wooden planks: Rayan stands frozen at the start, gripping both ropes, knees shaking, looking down between the planks, {WATCH}",('Rayan',"I can't do it!",'speech'),None,None,None,None),
(12,['kareem','salma','rayan'],"Middle of the rope bridge","The same rope bridge high above the misty rainforest, sun breaking through: Rayan takes a brave step in the middle of the bridge; Kareem is in front of him walking backwards with open arms, Salma close behind him with her hands ready",('Salma',"Ask Allah first. Then take one step.",'speech'),None,(5,"You alone we worship, and You alone we ask for help."),None,11),
(13,['rayan'],"Wide beach, windy late afternoon",f"A wide golden beach in strong wind, painted fishing boats, rolling waves, late-afternoon sun: Rayan runs at full speed after a red kite whose string has slipped away, laughing, not looking back, {WATCH}",('Rayan',"Come back, kite!",'speech'),"At last, the sea.",None,None,None),
(14,['rayan'],"Empty beach, sea mist at nightfall","A long empty beach at nightfall with thick blue sea mist, dark shapes of fishing boats: Rayan small and alone in the middle of the picture, the broken red kite under his arm, turning round, frightened",('Rayan',"Mama? …Baba?",'speech'),"When he looked up, everyone was gone.",None,None,None),
(15,['rayan'],"On the sand between the boats","The same misty beach at night, sheltered between two painted wooden fishing boats: Rayan kneels on the sand, open hands raised in du'a in front of his chest, eyes closed, a tear on his cheek, his face calm; the black wristwatch lies forgotten on the sand",('Rayan',"Guide us… to the straight path.",'speech'),"This time, he didn't count the seconds.",(6,"Guide us to the straight path."),None,14),
(16,['kareem','salma'],"Shoreline, lanterns in the mist","The same misty beach at night: Salma and Kareem run towards us along the edge of the water, Salma in front holding up a bright lantern, her other arm reaching out, both faces full of relief",('Salma',"RAYAN!",'speech'),None,None,None,14),
(17,['kareem','salma','rayan'],"Path of lanterns to the fishing village","The mist has cleared: a straight sandy path runs from the beach to a fishing village, lined on both sides by smiling fishermen and their families holding lanterns; seen from behind, Kareem, Salma and Rayan walk along it with their arms round each other, Rayan in the middle",None,None,(7,"The way of those on whom You have granted Your grace, not of those who earned Your anger, nor of those who went astray."),None,None),
(18,['salma','rayan'],"Driftwood fire on the beach","Beside a small driftwood fire on the sand, clear starry sky and quiet waves: Rayan leans against Salma, wrapped in a woven blanket; she looks down at him, firelight on her face, telling him something precious",('Salma',"Each time you say Al-Fatihah, Allah answers you.",'speech'),None,None,None,None),
(19,['kareem','salma','rayan'],"Prayer by the sea, moonlight","On mats on the sand by a calm moonlit sea, seen from behind at a respectful distance: Kareem stands in prayer in front as imam, Rayan stands beside him on his right, Salma stands in her own row behind them; all with hands folded, barefoot, very still",None,"That night, he says every word slowly.",None,("“I have divided the prayer into two halves between Myself and My servant, and My servant shall have what he asks for.”","Allah says in a hadith qudsi:"),None),
(20,['kareem','rayan'],"Fishing pier, sunrise","The end of a wooden fishing pier at pink sunrise, gulls above: Rayan holds out the black wristwatch to Kareem with both hands and a peaceful smile; Kareem, touched, closes his own hand over the boy's",('Rayan',"Here, Baba. I'm not racing any more.",'speech'),"Al-Fatihah is not a race. You are talking to Allah, and He answers.",None,None,None),
]
out=[]
for n,who,place,scene,bub,cap,verse,ans,pair in S:
    LK=dict(LOOK)
    if n>4: LK['rayan']=LK['rayan'].replace(', rust-orange backpack','')
    if n==19: LK['rayan']=LK['rayan'].replace(', white sneakers with mustard laces',''); LK['kareem']=LK['kareem'].replace(', brown loafers','')
    looks=''.join(LK[w][0].upper()+LK[w][1:]+'. ' for w in who)
    sp="Exactly one named character in the picture. " if len(who)==1 else f"Only these named characters, one copy of each: {', '.join(w.title() for w in who)}. "
    sp+=("Leave calm empty space across the top quarter, and keep the bottom third simple, with faces and hands in the middle of the frame." if verse or ans
         else "Leave calm empty space across the top quarter and along the bottom edge.")
    if n in (10,17): sp=sp.replace("Only these named characters, one copy of each","The named characters appear once each").replace("Exactly one named character in the picture. ","Rayan appears once. ")
    out.append(dict(n=n,title="Ten Seconds" if n==1 else None,place=place,who=who,refs=[REF[w] for w in who],pair=pair,
     prompt=f"Stylised 3D animated feature film still, vertical portrait, West Africa. {scene}. {looks}Big expressive eyes, soft rounded forms, rich materials, cinematic light and depth of field. Use the attached character pictures only for faces, hair and clothes; do NOT copy their stiff standing pose: give a natural acting pose, gesture and expression that fit the moment. One single full-frame picture, not a comic page, not a collage, no panels or borders. {sp} No text, no letters, no speech bubbles, no watermark.",
     bubble=dict(zip(('speaker','text','kind'),bub)) if bub else None,caption=cap,
     verse=dict(num=verse[0],ar=V[verse[0]],en=verse[1]) if verse else None,
     answer=dict(text=ans[0],lead=ans[1],src='Hadith Qudsi · Sahih Muslim 395') if ans else None))
(H/'slides.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
L=["""I'm making 20 single pictures that tell one story, "Ten Seconds", for my series The Lantern House. Please generate them with my Higgsfield connector on my UNLIMITED allowance. The prompts and references are final, so please use them as written.

RULES
1. Never spend credits. First call estimate_image_cost for picture 2 with model nano_banana_2, aspect_ratio 4:5, use_unlim true. If it is refused, try nano_banana_2_1, then nano_banana_pro, then seedream_v5_pro (aspect 3:4). If all are refused, STOP, show me the exact message and generate nothing.
2. Use one model for all 20, with use_unlim: true on every request.
3. Send the REFS as medias with role image_references. They are character sheets already in my Higgsfield library. Use them only for the characters, never for the background.
4. Do not use any older picture or video frame from my library. Every place in this story is new.
5. If a picture says SAME PLACE AS, make that earlier picture first and add its job id as an extra reference.
6. Make pictures 3, 7 and 12 first and show them to me. When I approve the look, make the rest.
7. One full picture per image. No comic pages, collages, text or bubbles. The bubbles, captions and Arabic are added later with real fonts.
8. Check every result: outfits match, one copy of each character, normal hands, the place matches its label. Salma is the mother, Kareem the father, Rayan their son. No grandfather in this story. Salma's outfit must match her picture exactly every time. Never draw a prophet, a Companion, an angel or Allah. Redo any picture that fails.
9. At the end give me a table: picture number, job id, model.
"""]
for s in out:
    L.append(f"PICTURE {s['n']}: {s['place']}\nREFS: {', '.join(s['refs'])}\n"+(f"SAME PLACE AS: picture {s['pair']}\n" if s['pair'] else '')+f"PROMPT: {s['prompt']}\n")
rows='\n'.join(f"| {s['n']} | {s['place']} | {s['bubble']['speaker']+': '+s['bubble']['text'] if s['bubble'] else ''} | {' '.join(x for x in [s['verse'] and '1:%d.'%s['verse']['num'],s['answer'] and s['answer']['text'],s['caption']] if x)} |" for s in out)
(H/'README.md').write_text(f"""# Ten Seconds (Surah Al-Fatihah, picture story)

- **Status:** story approved by the user December 2026; pictures to be made on Higgsfield, none generated yet.
- **Cast (user's choice):** Rayan, his mother Salma (first episode) and his father Kareem. No Jiddo.
- **Replaces** "He Answers You" (reused video frames, one room) and "Say It Again" (journey with Jiddo; commit 85a10c4).
- **Format:** 20 single 4:5 pictures, 3D look, one picture per image with a bubble and/or short line. A new place in
  nearly every picture. NEVER reuse video frames or earlier episode pictures.
- **Story:** Rayan is proud he can say Al-Fatihah in ten seconds. Mama asks what he said, and he doesn't know. On a family trip
  to the sea each verse becomes real, until he is lost on the beach and says it slowly for the first time.
- **Lesson:** Al-Fatihah is not a race; you are talking to Allah, and He answers.
- **Source:** the user's Tafsir Ibn Kathir text; hadith qudsi Sahih Muslim 395 (Abu Hurayrah).
- **Credits:** the user wants none spent. Unlimited works only on the higgsfield.ai website (Higgsfield help centre, checked 22 Dec 2026): never through MCP, the CLI, Canvas or Supercomputer, so not in Claude chat either. Unlimited for 365 days on Plus: Kling Image 4.0 (to 2K), Seedream 4.5, Seedream 5.0 Lite, Nano Banana, Flux.2 Pro (to 2K). Nano Banana 3 only on annual Plus, 7 days.

## Workflow
1. On higgsfield.ai with Kling Image 4.0, 3:4, 2K, Unlimited ON: use the copy page (`copy-page/index.html`), one prompt at a time.
2. Find the pictures in the Higgsfield library (or by job id); download each into `art/<n>.png`; set bubbles in `place.json`; run `node compose.mjs`.
`build.py` is the single source for text and prompts.

## Pictures
| # | Place | Bubble | Verse, hadith, caption |
|---|---|---|---|
{rows}

## Continuity
- Day 1 afternoon: school (2-4). Day 2: morning drive (5), waterfall, grove, potters, bridge (6-12), beach late afternoon (13),
  nightfall and night (14-19). Day 3: sunrise (20).
- Kareem's black watch: Rayan has it from 2 to 20, so Kareem's wrist is bare until he gets it back. It lies on the sand in 15.
- Backpack only at school (2-4). Orange cloth on Rayan's knee from picture 7 if visible.

## For the scholar
- Picture 7: the womb's name derived from Ar-Rahman is the hadith qudsi in the supplied tafsir (At-Tirmidhi, graded sahih there).
- The supplied tafsir explains up to Ar-Rahman Ar-Rahim. For verses 2 and 4 to 7 the scenes are our illustrations.
- Bismillah is counted as 1:1 (Kufan count); the tafsir records that scholars differ.
- Pictures 15-17: a du'a, then his parents find him; confirm it does not read as a promise of instant results.
- Picture 19: rows for a family prayer (father leading, son at his right, mother behind).
- Allah's words appear only in a gold box with the reference; nothing is drawn.
""")
print(len(out),'pictures')

# --- higgsfield-paste.md: for higgsfield.ai itself (chat assistant, or image tool one prompt at a time)
NAME=dict(rayan='rayan-sheet.jpg',salma='salma-front.webp',kareem='kareem-sheet.jpg',whisper='whisper-sheet.jpg')
P=["""# TEN SECONDS: 20 pictures

Make 20 separate pictures that tell one story, one picture per prompt below.

**Settings for every picture**
- Model: Kling Image 4.0 at 2K, with the Unlimited toggle ON. Use it for all 20. (Not Nano Banana 3: that one spends credits on a monthly Plus plan.)
- Unlimited must be ON. If a picture would cost credits, stop and tell me instead of making it.
- Shape: 3:4 portrait. One picture per prompt: the image page treats everything pasted as ONE prompt, so paste one box at a time.
- Do not add text, speech bubbles, panels or borders. I add those later.
- Do not use any of my older pictures or videos as a reference, only the character pictures listed here.

**Character pictures (already in my uploads)**

| Name | File | Library id |
|---|---|---|
"""+'\n'.join(f"| {w.title() if w!='whisper' else 'The Whisper'} | {NAME[w]} | {REF[w]} |" for w in NAME)+"""

**Order:** make pictures 3, 5 and 7 first and show them to me. After I say they look right, make the rest in number order.

---
"""]
for s in out:
    att=' + '.join('The Whisper' if w=='whisper' else w.title() for w in s['who'])
    if s['pair']: att+=f" + the finished picture {s['pair']} (same place)"
    P.append(f"## Picture {s['n']}: {s['place']}\nAttach: **{att}**\n\n```\n{s['prompt']}\n```\n")
(H/'higgsfield-paste.md').write_text('\n'.join(P))

# --- copy-page/index.html: one card per picture with a Copy button
import base64,io,html
from PIL import Image
C=H/'../../assets/characters'
def thumb(f,box):
    i=Image.open(C/f).convert('RGB').crop(box).resize((150,150)); b=io.BytesIO(); i.save(b,'JPEG',quality=82); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
T=dict(rayan=thumb('rayan-front.webp',(380,60,1140,820)),salma=thumb('salma-front.webp',(480,60,1140,720)),kareem=thumb('kareem-front.webp',(520,30,1080,590)),whisper=thumb('whisper-sheet.jpg',(790,0,1330,540)))
D=[dict(n=s['n'],place=s['place'],who=s['who'],pair=s['pair'],prompt=s['prompt'],line=(s['bubble'] or {}).get('text') or s['caption'] or (s['verse'] or {}).get('en','')) for s in out]
t=(H/'copy-page/template.html').read_text()
(H/'copy-page/index.html').write_text(t.replace('/*DATA*/',json.dumps(D,ensure_ascii=False).replace('</','<\\/')).replace('/*THUMBS*/',json.dumps(T)))
