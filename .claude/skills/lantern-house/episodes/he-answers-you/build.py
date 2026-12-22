"""He Answers You: single source for the story. Writes slides.json and claude-chat-handoff.md."""
import json, urllib.request, pathlib
H = pathlib.Path(__file__).parent
f = H/'fatihah.json'   # Tanzil Uthmani text, github.com/semarketir/quranjson surah_1.json
V = {i: json.loads(f.read_text('utf-8-sig'))['verse'][f'verse_{i}'].replace('\ufeff','') for i in range(1,8)}

REF = dict(jiddo='f7ebb676-d3d8-4ca2-b629-c87be9bed900', rayan='089ec093-e2d0-431b-84b6-672f7e83f698',
  kareem='134fbc30-50c9-406e-8489-297a34cd901f', salma='29471bde-aab5-4e86-8ca9-91c12748ca42',
  whisper='6f45d356-f36f-4a05-8f68-755b6bc8a951', room='8a650c37-4faa-4a82-9aeb-e56901e2ad29',
  roof='801efbdd-031e-4f7c-87ea-679b8a479c24')
LOOK = dict(
 jiddo="Jiddo from his attached sheet (70, white ankle-length thobe with stand collar, white knitted kufi with a thin gold band, cream shawl with gold embroidered border over both shoulders, short white beard, wooden bead bracelet, white socks, brown leather sandals)",
 rayan="Rayan from his attached sheet (boy of 9, big round black curly afro, light-blue crew-neck tee with a small gold crescent on the chest, dark-blue jeans rolled at the ankle)",
 kareem="Kareem from his attached sheet (38, short black curly hair, full black beard, sky-blue button-up shirt with sleeves rolled to the forearm, brown belt, dark charcoal trousers, brown loafers, black watch on the left wrist)",
 salma="Salma from her attached picture (35, rust-terracotta hijab, ankle-length kaftan in blue, burnt-orange and mustard African wax print, gold bangles on both wrists)",
 whisper="the Whisper from his attached sheet (lean cartoon figure, crimson oversized tee, smoke-grey jeans, spiky flame-shaped dark hair, amber eyes, sly comic grin, wisps of violet smoke at his edges, slightly translucent; playful, not scary, no horns)")
ROOM = "The same ochre-walled living room as the attached room picture, shuttered window, patterned rug, no tablet"
DUSK = "last orange light of dusk through the window, one warm bulb"
LAMP = "night outside the window, soft golden light from a brass lantern"

# n, who, extra refs, scene, bubble(speaker,text,kind), caption, verse, answer
S = [
 (1,['rayan'],['room'],f"{ROOM}, {LAMP}. Rayan sits on a deep-green prayer mat seen from a low front angle, hands open in his lap, looking up in quiet wonder, the brass lantern glowing beside him",None,"The story of Surah Al-Fatihah",None,None),
 (2,['rayan'],['room'],f"{ROOM}, {DUSK}. Medium shot: Rayan stands barefoot on a deep-green prayer mat, hands folded on his chest in prayer, but his eyes slide sideways towards a football waiting by the open door, impatient",('Rayan',"Quick, quick! They're starting without me!",'thought'),"Maghrib time. Rayan is in a hurry.",None,None),
 (3,['whisper'],['room'],f"{ROOM}, desaturated with violet shadows. Medium close-up of the Whisper alone, leaning in from the right edge, one hand cupped beside his mouth as if sharing a secret, violet smoke curling off his shoulders",('The Whisper',"Faster! Nobody will notice.",'whisper'),"Something always wants us to rush our prayer.",None,None),
 (4,['rayan'],['room'],f"{ROOM}, {DUSK}. Full shot: Rayan sprints barefoot towards the open door hugging a football, laughing, the deep-green prayer mat left crooked behind him, motion in his hair",('Rayan',"Done! That was fast!",'speech'),None,None,None),
 (5,['jiddo'],['room'],f"{ROOM}, {DUSK}. Medium shot of Jiddo alone in his wooden armchair, leaning forward with a kind, curious smile, one palm raised gently to say wait",('Jiddo',"My son… who were you talking to?",'speech'),None,None,None),
 (6,['rayan'],['room'],f"{ROOM}, {DUSK}. Medium shot of Rayan alone, stopped in the doorway, football under one arm, head tilted, eyebrows up, puzzled",('Rayan',"Nobody, Jiddo. I was just praying.",'speech'),None,None,None),
 (7,['jiddo'],['room'],f"{ROOM}, {LAMP}. Medium shot of Jiddo alone sitting cross-legged on the rug beside the deep-green prayer mat, patting the mat with one hand, eyes twinkling, about to share a secret",('Jiddo',"When you recite Al-Fatihah, Allah answers you.",'speech'),None,None,None),
 (8,['rayan'],['room'],f"{ROOM}, {LAMP}. Close-up of Rayan alone, eyes huge, mouth open, one hand on his own chest, the football slipping from his other arm",('Rayan',"He answers… ME?",'speech'),None,None,None),
 (9,[],['roof'],"The West African Zongo neighbourhood from the attached rooftop picture, seen from above under an immense calm starry night sky, small warm windows, a green-domed mosque with its minaret; no people at all, no beam of light, no figure in the sky; the sky fills the upper two thirds",None,None,None,("“I have divided the prayer into two halves between Myself and My servant, and My servant shall have what he asks for.”","Hadith Qudsi · Sahih Muslim 395")),
 (10,['rayan','whisper'],['room'],f"{ROOM}, {LAMP}. Medium shot: Rayan stands calm on the deep-green prayer mat, hands folded on his chest, eyes lowered; behind him on the right the Whisper dissolves into thin violet smoke with a comic look of surprise",('Rayan',"A‘udhu billahi minash-shaytanir-rajim.",'speech'),"“I seek refuge with Allah from the cursed Shaytan.” Two more rak‘ahs, slowly this time.",None,None),
 (11,['rayan'],['room'],f"{ROOM}, {LAMP}. Close-up portrait of Rayan alone in prayer, hands folded on his chest, eyes lowered, breathing out, peaceful",None,"He begins with the Name of Allah.",(1,"In the Name of Allah, the Most Gracious, the Most Merciful."),None),
 (12,['rayan'],['roof'],"The rooftop from the attached picture at sunrise: Rayan alone, seen from behind, arms open wide at the edge of the parapet, golden sun rising over the whole neighbourhood, birds crossing the sky, green trees, goats in the lane far below",None,None,(2,"All praise and thanks be to Allah, the Lord of all that exists."),("“My servant has praised Me.”",None)),
 (13,['salma'],[],"A West African compound courtyard in gentle rain, warm light: Salma alone crouches under a colourful umbrella, sheltering a mother cat and three small kittens in a basket, tender smile",None,"Ar‑Rahman: mercy for all creation. Ar‑Rahim: mercy for the believers.",(3,"The Most Gracious, the Most Merciful."),("“My servant has extolled Me.”",None)),
 (14,['kareem'],[],"A quiet, empty West African market lane at dusk, stalls closed: Kareem alone bends to pick up a brown leather wallet full of notes from the ground, his face thoughtful, about to do the honest thing",None,"Nobody is watching. But that Day is coming.",(4,"The Owner of the Day of Recompense."),("“My servant has glorified Me.”",None)),
 (15,['rayan'],['room'],f"{ROOM}, {LAMP}. Side view of Rayan alone in sujood on the deep-green prayer mat, forehead and palms on the mat, small in a wide quiet room",None,None,(5,"You alone we worship, and You alone we ask for help."),("“This is between Me and My servant, and My servant shall have what he asks for.”",None)),
 (16,['rayan'],[],"A savannah at blue hour where a road splits: Rayan alone, seen from behind with his rust-orange backpack, stands before three paths; the middle path runs perfectly straight, lined with small glowing brass lanterns; the two side paths bend away into violet mist",None,None,(6,"Guide us to the straight path."),None),
 (17,['jiddo','kareem','salma','rayan'],[],"The same straight lantern-lined savannah path at first light: Jiddo, Kareem, Salma and Rayan walk along it together away from us, Rayan holding Jiddo's hand, the violet side paths left empty behind them",None,None,(7,"The way of those on whom You have granted Your grace, not of those who earned Your anger, nor of those who went astray."),("“This is for My servant, and My servant shall have what he asked for.”",None)),
 (18,['rayan'],['room'],f"{ROOM}, {LAMP}. Close-up of Rayan alone sitting on the deep-green prayer mat, a soft smile, eyes shining, football forgotten and out of focus behind him",('Rayan',"Jiddo… I WAS talking to Someone.",'speech'),None,None,None),
 (19,['jiddo','rayan'],['room'],f"{ROOM}, {LAMP}. Medium shot: Jiddo on the rug hugs Rayan against his side, cheek on the boy's curls, both smiling",('Jiddo',"Seventeen times a day, my son. At least.",'speech'),"Five daily prayers, seventeen rak‘ahs, Al-Fatihah in every one.",None,None),
 (20,[],['room'],f"{ROOM}, {LAMP}. No people: a neatly laid deep-green prayer mat facing the window, the brass lantern beside it, the football resting quietly in the corner",None,"Slow down today. You are being answered.",None,None),
]
STYLE = ("Stylised 3D animated feature film still, vertical 4:5. {scene}. "
 "{looks}Big expressive eyes, soft rounded forms, rich materials, soft global illumination, cinematic depth of field. "
 "One single full-frame picture, not a comic page, not a collage, no panels or borders. {space} "
 "No text, no letters, no speech bubbles, no watermark.")
out=[]
for n,who,ex,scene,bub,cap,verse,ans in S:
    looks=''.join(f"{LOOK[w][0].upper()+LOOK[w][1:]}. " for w in who)
    space="Leave calm empty space in the top third and along the bottom edge." if not verse else "Keep faces and hands in the middle of the frame, with calm empty space in the top quarter and the bottom third."
    if n==9: space="Leave the upper two thirds calm."
    if ex: space="Use the attached room or rooftop picture only for the place, its materials and light; ignore the people in it. "+space
    if len(who)==1: space="Exactly one character in the picture, nobody else. "+space
    out.append(dict(n=n,who=who,refs=[REF[w] for w in who]+[REF[e] for e in ex],
      prompt=STYLE.format(scene=scene,looks=looks,space=space),
      bubble=dict(zip(('speaker','text','kind'),bub)) if bub else None, caption=cap,
      verse=dict(num=verse[0],ar=V[verse[0]],en=verse[1]) if verse else None,
      answer=dict(text=ans[0],src=ans[1] or 'Hadith Qudsi · Sahih Muslim 395') if ans else None))
(H/'slides.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))

L=["""I'm making a set of 20 single pictures for my series "The Lantern House". Please generate them with my Higgsfield connector on my UNLIMITED allowance. The story, prompts and character references are ready below. Don't rewrite them.

RULES
1. Never spend credits. First call estimate_image_cost for picture 2 with model nano_banana_2, aspect_ratio 4:5 and use_unlim true. If it is refused, try nano_banana_2_1, then nano_banana_pro, then seedream_v5_pro (3:4). If every one is refused, STOP, tell me the exact message, and generate nothing.
2. Use the same model for all 20, with use_unlim: true on every request.
3. Send each picture's REFS as medias with role image_references. They are already in my Higgsfield library. (The first ids are character sheets, the room and roof ids are earlier finished pictures.)
4. Make picture 5 first and show it to me. When I say it looks right, make the rest.
5. One full picture per image: no comic pages, collages, text or speech bubbles in the pictures. The bubbles, captions and Arabic are added afterwards with real fonts.
6. Check each result: outfits match the sheets, one copy of each character, normal hands. In picture 9 there must be no figure or beam of light in the sky. Never draw a prophet, a Companion, an angel or Allah. Redo any that fail.
7. At the end, give me a table: picture number, job id, model. I need the job ids to add the speech bubbles.
"""]
for s in out:
    L.append(f"PICTURE {s['n']}\nREFS: {', '.join(s['refs'])}\nPROMPT: {s['prompt']}\n")
(H/'claude-chat-handoff.md').write_text('\n'.join(L))
print(len(out),(H/'claude-chat-handoff.md').stat().st_size)
