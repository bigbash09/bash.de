"""Say It Again: single source for the story. Writes slides.json, claude-chat-handoff.md and README.md's table."""
import json, pathlib
H=pathlib.Path(__file__).parent
V={i:json.loads((H/'fatihah.json').read_text('utf-8-sig'))['verse'][f'verse_{i}'].replace('\ufeff','') for i in range(1,8)}
REF=dict(jiddo='f7ebb676-d3d8-4ca2-b629-c87be9bed900',rayan='089ec093-e2d0-431b-84b6-672f7e83f698',
 kareem='134fbc30-50c9-406e-8489-297a34cd901f',salma='29471bde-aab5-4e86-8ca9-91c12748ca42',whisper='6f45d356-f36f-4a05-8f68-755b6bc8a951')
LOOK=dict(
 jiddo="Jiddo, the grandfather, from his attached sheet (70, white ankle-length thobe with stand collar, white knitted kufi with a thin gold band, cream shawl with gold embroidered border over both shoulders, short white beard, wooden bead bracelet, white socks, brown leather sandals)",
 rayan="Rayan, the grandson, from his attached sheet (boy of 9, big round black curly afro, light-blue crew-neck tee with a small gold crescent on the chest, rust-orange backpack, dark-blue jeans rolled at the ankle, white sneakers with mustard laces)",
 kareem="Kareem, the father, from his attached sheet (38, short black curly hair, full black beard, sky-blue button-up shirt with sleeves rolled to the forearm, brown belt, dark charcoal trousers, brown loafers, black watch on the left wrist)",
 salma="Salma, the mother, from her attached picture (35, rust-terracotta hijab, ankle-length kaftan in blue, burnt-orange and mustard African wax print, gold bangles on both wrists)",
 whisper="The Whisper from his attached sheet (lean cartoon figure, crimson oversized tee, smoke-grey jeans, spiky flame-shaped dark hair, amber eyes, sly comic grin, wisps of violet smoke, slightly translucent; playful, not scary, no horns)")
BASKET="a round woven basket covered with a yellow cloth"
# n, who, place label, scene, bubble, caption, verse, answer, same-place-as
S=[
(1,['jiddo','rayan'],"Red road, giant baobab, sunrise",f"Epic wide shot: a red dirt road winds through golden savannah grass beneath one gigantic baobab tree at sunrise; Jiddo and Rayan are small on the road, walking hand in hand away from us, Jiddo carrying {BASKET}",None,"A journey through Surah Al-Fatihah",None,None,None),
(2,['rayan'],"Neighbourhood masjid steps, dawn","The front steps of a small neighbourhood masjid with a green minaret at blue dawn, shoes lined up on the steps: medium shot of Rayan sitting on the lowest step tying his sneakers, cheeks puffed out, bored and grumpy",('Rayan',"Al-Fatihah AGAIN? We say it every day!",'speech'),"After Fajr.",None,None,None),
(3,['jiddo'],"Masjid courtyard, neem tree","The masjid's sandy courtyard under a big neem tree, clay water pots in a row, first pink light through the leaves: medium shot of Jiddo turning back towards us, one eyebrow raised, amused, holding out an open hand in invitation",('Jiddo',"Come on a journey with me, Rayan. Then ask me again.",'speech'),None,None,None,None),
(4,['kareem','salma','rayan'],"Family compound gate, morning",f"Outside a blue metal compound gate with bougainvillea over the wall, bright early morning, a parked motorbike: Kareem kneels to tighten the straps of Rayan's backpack, Salma stands beside them holding out {BASKET}",('Kareem',"I'll meet you in the village before dark!",'speech'),"Mama baked bread for Jiddo's old village.",None,None,None),
(5,['rayan'],"Misty river bank, painted canoe","A misty river bank with reeds and a long wooden canoe painted in bright patterns: Rayan has one foot in the wobbling canoe and one on the bank, arms out for balance, nervous and excited",('Rayan',"Bismillah!",'speech'),"Every good thing starts with His Name.",(1,"In the Name of Allah, the Most Gracious, the Most Merciful."),None,None),
(6,['rayan'],"Middle of a wide river, sunrise","The middle of a wide shining river at golden sunrise: Rayan kneels at the front of the painted canoe, mouth open in wonder, hundreds of white birds lifting off the water around him, silver fish jumping, a hippo's ears and eyes above the surface far behind",('Rayan',"Who takes care of ALL of them?",'speech'),None,(2,"All praise and thanks be to Allah, the Lord of all that exists."),None,None),
(7,['rayan'],"Green millet farm, sudden rain","A green millet farm in sudden warm rain with sun still shining: Rayan crouches laughing under one giant banana leaf, sharing it with a mother goat and two tiny wet baby goats, raindrops sparkling on every plant",None,"Rain on every farm. Mercy for all creation.",(3,"The Most Gracious, the Most Merciful."),None,None),
(8,['rayan','whisper'],"Crowded market, mango stall","A colourful village market, a mango stall with nobody behind it: Rayan looks down at too many coins in his open palm, a mango in his other hand; the Whisper leans over his shoulder grinning, his side of the picture tinted violet",('The Whisper',"She gave you too much. Keep it! Nobody saw.",'whisper'),"At the market.",None,None,None),
(9,['rayan','whisper'],"Dye yard, hanging indigo cloths","A narrow yard of hanging indigo and orange dyed cloths behind the market: Rayan stands firm, eyes closed, one fist holding the coins against his chest; behind him the Whisper bursts into thin violet smoke with a comic look of shock",('Rayan',"A‘udhu billahi minash-shaytanir-rajim!",'speech'),"“I seek refuge with Allah from the cursed Shaytan.”",None,None,None),
(10,['rayan'],"Back at the mango stall, late morning","The same colourful market in bright late-morning sun, the mango stall still unattended: Rayan on tiptoe places the coins in a small calabash bowl on the stall counter, a quiet proud smile",('Rayan',"One Day, I'll be asked about this.",'speech'),None,(4,"The Owner of the Day of Recompense."),None,8),
(11,['rayan'],"Deep stone well, burning noon","An old round stone well in wide dry savannah under a white-hot sky, one thorn tree: Rayan leans back pulling a thick rope with all his strength, sneakers sliding in the dust, teeth clenched, face shining with sweat",('Rayan',"It's… too… heavy!",'speech'),"One deep well. One small boy.",None,None,None),
(12,['jiddo','rayan'],"The well, water at last","The same old stone well: Jiddo stands behind Rayan and both pull the rope together, a full bucket swings up over the edge, cool water splashing and sparkling, both laughing",None,"Ask Allah first. Then pull.",(5,"You alone we worship, and You alone we ask for help."),None,11),
(13,['jiddo','rayan'],"Crossroads in a dust storm","A lonely crossroads in a thick orange harmattan dust storm, three roads disappearing into the dust: Jiddo holds his shawl around Rayan like a shelter, bending down to speak to him, calm; Rayan clings to the basket, frightened",('Jiddo',"Rayan… what do you ask Allah for, every single day?",'speech'),"Then the dust came, and the road disappeared.",None,None,None),
(14,['rayan'],"Inside the dust storm","Inside the same orange dust storm: close-up of Rayan, hair blown sideways, both hands open in front of him in du'a, eyes suddenly wide and bright because he has understood something",('Rayan',"Guide us to the straight path!",'speech'),"The words he was tired of saying.",(6,"Guide us to the straight path."),None,13),
(15,['rayan','kareem'],"Straight road to the village, dusk","The dust has cleared at violet dusk: one perfectly straight road runs to a village of round mud-brick houses with glowing windows; far down the road Kareem stands waving a bright lantern above his head; in the foreground Rayan, seen from behind, runs towards him with both arms up",('Rayan',"BABA!",'speech'),"The road was there all along.",None,None,None),
(16,['jiddo','kareem','rayan'],"Village square, shared bread",f"The village square at nightfall, strings of lanterns between round mud-brick houses: Jiddo, Kareem and Rayan sit in a wide circle on mats with smiling old men, women and children of the village, all sharing round loaves of bread from {BASKET}",None,None,(7,"The way of those on whom You have granted Your grace, not of those who earned Your anger, nor of those who went astray."),None,None),
(17,['jiddo'],"Campfire outside the village, stars","Beside a small campfire on a sandy hill outside the village, huge night sky: medium close-up of Jiddo leaning in, firelight on his face, one finger raised, about to tell a wonderful secret",('Jiddo',"Now the secret. Each time you say it, Allah answers you.",'speech'),None,None,None,None),
(18,['rayan'],"Tiny mud-brick masjid, moonlight","Inside a tiny old mud-brick masjid with thick round pillars and wooden beams, moonlight falling through small windows onto palm-leaf mats: Rayan stands alone in prayer, hands folded on his chest, eyes lowered, completely still, no backpack, barefoot",None,"That night, he says every word slowly.",None,("“I have divided the prayer into two halves between Myself and My servant, and My servant shall have what he asks for.”","Allah says in a hadith qudsi:"),None),
(19,['kareem','rayan'],"Round guest hut, before dawn","Inside a round village guest hut before dawn, blue light at the door: Kareem lies half asleep on a mat, hair messy, one eye open; Rayan, wide awake and beaming, kneels beside him shaking his shoulder",('Rayan',"Baba! Wake up! It's time to say it AGAIN!",'speech'),"The next morning.",None,None,None),
(20,['jiddo','kareem','rayan'],"Path to the mud-brick masjid, sunrise","A sandy path to the small mud-brick masjid at pink dawn, birds in the sky: seen from behind, Rayan pulls Jiddo and Kareem along by their hands, one on each side of him, running ahead, both men laughing",None,"They are not just the same words. They are you, talking to Allah.",None,None,18),
]
out=[]
for n,who,place,scene,bub,cap,verse,ans,pair in S:
    LK=dict(LOOK)
    if n in (17,18,19,20): LK['rayan']=LK['rayan'].replace(', rust-orange backpack','').replace(', white sneakers with mustard laces',', barefoot' if n!=20 else ', white sneakers with mustard laces')
    looks=''.join(LK[w][0].upper()+LK[w][1:]+'. ' for w in who)
    sp="Exactly one named character in the picture. " if len(who)==1 else f"Only these named characters, one copy of each: {', '.join(w.title() for w in who)}. "
    sp+=("Leave calm empty space across the top quarter, and keep the bottom third simple, with faces and hands in the middle of the frame." if verse or ans
         else "Leave calm empty space across the top quarter and along the bottom edge.")
    if n==16: sp=sp.replace("Only these named characters, one copy of each","The named characters appear once each")
    out.append(dict(n=n,title="Say It Again" if n==1 else None,place=place,who=who,refs=[REF[w] for w in who],pair=pair,
     prompt=f"Stylised 3D animated feature film still, vertical 4:5, West Africa. {scene}. {looks}Big expressive eyes, soft rounded forms, rich materials, cinematic light and depth of field. One single full-frame picture, not a comic page, not a collage, no panels or borders. {sp} No text, no letters, no speech bubbles, no watermark.",
     bubble=dict(zip(('speaker','text','kind'),bub)) if bub else None,caption=cap,
     verse=dict(num=verse[0],ar=V[verse[0]],en=verse[1]) if verse else None,
     answer=dict(text=ans[0],lead=ans[1],src='Hadith Qudsi · Sahih Muslim 395') if ans else None))
(H/'slides.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
L=["""I'm making 20 single pictures that tell one story, "Say It Again", for my series The Lantern House. Please generate them with my Higgsfield connector on my UNLIMITED allowance. The prompts and references are final, so please use them as written.

RULES
1. Never spend credits. First call estimate_image_cost for picture 2 with model nano_banana_2, aspect_ratio 4:5, use_unlim true. If it is refused, try nano_banana_2_1, then nano_banana_pro, then seedream_v5_pro (aspect 3:4). If all are refused, STOP, show me the exact message and generate nothing.
2. Use one model for all 20, with use_unlim: true on every request.
3. Send the REFS as medias with role image_references. They are character sheets already in my Higgsfield library. Use them only for the characters, never for the background.
4. Do not use any older picture or video frame from my library. Every place in this story is new.
5. If a picture says SAME PLACE AS, make that earlier picture first and add its job id as an extra reference.
6. Make pictures 2, 6 and 13 first and show them to me. When I approve the look, make the rest.
7. One full picture per image. No comic pages, collages, text or bubbles. The bubbles, captions and Arabic are added later with real fonts.
8. Check every result: outfits match, one copy of each character, normal hands, the place matches its label. Jiddo is the grandfather, Kareem the father, Salma the mother, Rayan the son. Never draw a prophet, a Companion, an angel or Allah. Redo any picture that fails.
9. At the end give me a table: picture number, job id, model.
"""]
for s in out:
    L.append(f"PICTURE {s['n']}: {s['place']}\nREFS: {', '.join(s['refs'])}\n"+(f"SAME PLACE AS: picture {s['pair']}\n" if s['pair'] else '')+f"PROMPT: {s['prompt']}\n")
(H/'claude-chat-handoff.md').write_text('\n'.join(L))
rows='\n'.join(f"| {s['n']} | {s['place']} | {s['bubble']['speaker']+': '+s['bubble']['text'] if s['bubble'] else ''} | {' '.join(x for x in [s['verse'] and '1:%d.'%s['verse']['num'],s['answer'] and s['answer']['text'],s['caption']] if x)} |" for s in out)
(H/'README.md').write_text(f"""# Say It Again (Surah Al-Fatihah, picture story)

- **Status:** story and prompts written December 2026, awaiting the user's review; no pictures generated yet.
- **Replaces** "He Answers You" (rejected: one living room, reused Lights Out frames, Jiddo saying "my son" to Rayan).
- **Format (user's choice):** 20 single 4:5 pictures, 3D look, one picture per image with a bubble and/or short line.
  A new place in nearly every picture. NEVER reuse video frames or earlier episode pictures, not even in mock-ups.
- **Story:** Rayan is tired of saying Al-Fatihah every day. Jiddo takes him on a day's journey where each verse turns up in
  real life, until he is lost in a dust storm and the words he was tired of are the ones he needs.
- **Lesson:** Al-Fatihah is not repetition; it is you talking to Allah, and He answers.
- **Source:** the user's Tafsir Ibn Kathir text; hadith qudsi Sahih Muslim 395 (Abu Hurayrah).
- **Credits:** the user wants none spent. Unlimited is refused in Claude Code, so pictures are made in Claude chat.

## Workflow
1. In Claude chat with Higgsfield connected, attach `claude-chat-handoff.md` and say "Follow this file".
2. Bring the job ids back; download each into `art/<n>.png`; set bubbles in `place.json`; run `node compose.mjs`.
`build.py` is the single source for text and prompts.

## Pictures
| # | Place | Bubble | Verse, hadith, caption |
|---|---|---|---|
{rows}

## Continuity
One day: dawn (2-3), morning (4-7), midday market and well (8-12), dust storm (13-14), dusk (15), night (16-18), next dawn (19-20).
Basket with yellow cloth from picture 4 to 16. Rayan wears his backpack until 16. Kareem's promise (4) pays off in 15.

## For the scholar
- The supplied tafsir explains up to Ar-Rahman Ar-Rahim. For verses 2 and 4 to 7 the scenes are our illustrations.
- Bismillah is counted as 1:1 (Kufan count); the tafsir records that scholars differ.
- Picture 9: seeking refuge when tempted; the Whisper stands for temptation, not Shaytan himself.
- Picture 13-15: a supplication followed by a cleared road; confirm it does not read as a promise of instant results.
- Allah's words appear only in a gold box with the reference; nothing is drawn.
""")
print(len(out),'pictures')
