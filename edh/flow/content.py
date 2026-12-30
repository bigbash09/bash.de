# Every step of the VR. (id+title, action, what it teaches, colour)   colours: gray look/listen · blue explore · orange challenge · yellow make · green earned
G,B,O,Y,E='gray','blue','orange','yellow','green'
GALLERY=[
 ('G1 Put the headset on','The big title floats in the corner. The voice welcomes you. Click Begin.','',G),
 ('?','First visit?','',G),
 ('G2 Get comfortable','Sit or stand. Captions on or off. Set the voice level.','',G),
 ('G3 Point','Aim at the cube and pull the trigger.','',B),
 ('G4 Move','Push the stick, aim at the ring, let go.','',B),
 ('G5 Pick up','Hold the trigger, lift the cube, set it on the stand.','You need this for every lesson.',B),
 ('G6 Your way back','Click your left wrist. The menu opens.','',B),
 ('G7 Your passport','It opens on your wrist. It holds your goals and all that you make.','',E),
 ('G8 Choose a world','Turn the globe and click a pin, or walk up to a pedestal.','Any world, in any order.',B),
 ('?','Is it open?','',G),
 ('G9 Read the card','One big question, what you will make, how long it takes. Click Enter.','',G),
 ('G10 Travel','Fade to black. The place and year appear. You open your eyes there.','',G)]
STAGES=[
 dict(n='Stage 1',t='The first course',p='Weimar, 1922',q='Can you learn to see?',m='About 8 minutes',b='Built in v1.1',any='Any order. Four open the table',c=[
  [('1.1 Open your eyes','You stand in the studio. Snow light, a stove, easels. No panels.','',G),('1.2 Hear your mission','You are here on trial. Learn to see, and a workshop may take you.','',G)],
  [('1.3 The programme','Open it like a booklet.','Gropius founded the school in 1919 to join art and craft.',B),('1.4 The timetable','Hang your name tag on the lowest step. The path lights up.','Everyone starts with the first course.',B),('1.5 The material box','Pick up bark, wire, glass, wool and fur. Each one buzzes its own way.','Itten taught materials by touch.',B),('1.6 The light study','Click it. It slides apart into five tones.','A picture is built from light and dark.',B),('1.7 Three shapes','Colour each one, then compare.','Kandinsky: yellow triangle, red square, blue circle.',B)],
  [('1.8 Swing the lamp','Hold the lamp and move it. The form appears, then vanishes.','Contrast makes form visible.',B),('1.9 Find the contrast','Three pairs lie on the table. Pick up the strongest one.','',O)],
  [('1.10 Build your study','Choose two scraps that are opposites. Set them in the frame. Make three pairs.','',Y),('1.11 Say why','Rough and smooth, hard and soft, or light and dark? Click the answer for each pair.','',O)],
  [('1.12 Hang it and step back','Pin your study to the wall. Click the pair that surprised you most.','No wrong answer.',G)],
  [('1.13 Apprentice','Your rank changes on your wrist. Your study is saved.','',E),('1.14 The door opens','Walk through, or go back to the gallery. Your place is kept.','',G)]]),
 dict(n='Stage 2',t='The metal workshop',p='Weimar, 1924',q='How do you make one thing so it can be made a thousand times?',m='About 6 minutes',b='Coming next',any='All three, in any order',c=[
  [('2.1 Step into the noise','Hammers, a lathe, lamps glowing. Your mission: make a lamp a factory could repeat.','',G)],
  [('2.2 Two benches','Pick up a drawing at one and a hammer at the other.','An artist and a craftsman led each Weimar workshop.',B),('2.3 The lathe','Turn the wheel. A flat disc becomes a dome.','A machine repeats the same curve.',B),('2.4 Two bowls','Hold the hand-beaten one, then the plain one.','From 1923 Moholy-Nagy turned the shop towards industry.',B)],
  [('2.5 Sort the parts','Take a lamp apart. Drop each part in the tray for its shape: disc, tube or dome.','Simple shapes are easy to repeat.',O)],
  [('2.6 Build the lamp','Join the base, stem and shade. Pull the chain. It lights the room.','',Y)],
  [('2.7 One becomes a hundred','Pull the lever. Rows of lamps appear. Click what was gained, then what was lost.','In 1924 the real ones were still put together by hand.',G)],
  [('2.8 Journeyman','Your lamp is saved. The door to Dessau opens.','',E)]]),
 dict(n='Stage 3',t='The studio house',p='Dessau, 1926',q='What can you take away?',m='About 6 minutes',b='Coming next',any='All three, in any order',c=[
  [('3.1 Open the balcony door','A student’s room, 24 square metres. Your mission: give it one good chair.','',G)],
  [('3.2 The bicycle','Hold the handlebars.','They gave Breuer the idea of furniture in bent steel tube.',B),('3.3 The old armchair','Try to lift it. It only drags.','Padding hides how a chair stands up.',B),('3.4 The steel chair','Lift it with one hand. Look straight through it.','Light, strong, nothing hidden.',B)],
  [('3.5 Strip the armchair','Pull off every part it does not need. Stop before it falls.','Keep only what does a job.',O)],
  [('3.6 Bend a chair','Hold the tube and pull at the three lit points. Hang the seat.','',Y)],
  [('3.7 Place it','Desk, window or balcony? Set it down. The voice says what your choice tells us.','No wrong answer.',G)],
  [('3.8 Junior master','Your chair is saved. The print workshop opens.','',E)]]),
 dict(n='Stage 4',t='The print workshop',p='Dessau, 1927',q='What should be read first?',m='About 6 minutes',b='Coming next',any='All three, in any order',c=[
  [('4.1 Under the drying line','Wet posters hang overhead. Your mission: print the poster for your own show.','',G)],
  [('4.2 The type case','Pick up a letter. It is backwards. Press it on paper.','Metal type prints in reverse.',B),('4.3 One alphabet','Switch the capitals off. The word redraws in circles and lines.','Bayer’s 1925 alphabet had small letters only.',B),('4.4 Photo and type','Slide a photograph under the words. The meaning changes.','Picture and type work as one.',B)],
  [('4.5 Fix the crowded page','Everything shouts. Move, shrink or remove until the date reads first.','Size and space set the order.',O)],
  [('4.6 Set and print','Choose your words, one photo, one bar of colour. Pull the press.','',Y)],
  [('4.7 Read it from afar','Step back to the line on the floor. Change one thing and print again.','',G)],
  [('4.8 Master','Your poster is saved. The lights go down.','',E)]]),
 dict(n='Stage 5',t='The last school',p='Berlin, 1933',q='Can a school close and still go on?',m='About 6 minutes',b='Coming next',note='Told plainly, never as a game.',any='All three, in any order',c=[
  [('5.1 An empty factory','No music. Your steps echo. The voice says: this is the last room.','',G)],
  [('5.2 The sealed door','Read the notice.','On 11 April 1933 police and SA sealed the school and arrested 32 students.',G),('5.3 The paper','Pick it up from the table.','In July 1933 the teachers closed the school themselves.',G),('5.4 Three suitcases','Open each one. A clue lies inside.','Many teachers left Germany.',B)],
  [('5.5 Follow the teachers','Set each suitcase on the map. A line of light shows the way.','Albers to Black Mountain. Moholy-Nagy to Chicago. Gropius to Harvard.',O)],
  [('5.6 Hang your exhibition','Place your study, lamp, chair and poster on the bare walls.','',Y)],
  [('5.7 Name your show','Which idea ties your four works together? Click it, and the wall takes that title.','No wrong answer.',G)],
  [('5.8 Bauhaus complete','Your exhibition is saved. The door opens into the gallery.','',E)]])]
ADINKRA=dict(n='Adinkra',t='Signs that speak',p='Kumasi, 1817, then a printing village, 1924',q='What can a cloth say?',m='About 12 minutes',b='Built in v1.1',any='Meet all six, in any order',c=[
  [('A1 Arrive at court','Great umbrellas turn. Drums, gold, bright cloth. No panels.','',G),('A2 Hear your mission','The cloth here speaks. Learn to read it, then print your own.','',G)],
  [('A3 Akofena','Cross the two swords.','Courage, and the authority of the state.',B),('A4 Sankofa','Turn the bird’s head. It looks back.','“Go back and get it.” Learn from the past.',B),('A5 Adinkrahene','Tap the three rings. Each one sounds.','Greatness and leadership.',B),('A6 Dwennimmen','Turn it until the ram’s horns show.','Strength, together with humility.',B),('A7 Gye Nyame','Stand still and listen.','“Except God.”',G),('A8 Nyame Biribi Wo Soro','Look up and listen.','“God, there is something in the heavens.” Hope.',G)],
  [('A9 Follow one shape','Pull the thread from the horns, to the idea, to the saying.','“A ram fights with his heart and not his horns.”',B),('A10 Read the cloth','Four messages hang at court. Set the right symbol beside each.','',O),('A11 Which cloth, which day?','Hang the russet cloth at the funeral and the white one at the celebration.','Colour speaks too.',O)],
  [('A12 Travel to the village','The court fades. You stand in a printing yard near Kumasi, in 1924.','',G),('A13 Choose your message','Pick a cloth and two of the four symbols.','',Y),('A14 Comb the lines','Dip the comb and draw it across the cloth.','The lines make the squares.',Y),('A15 Dip and press','Dip the stamp, press straight down, lift. Tilt it and it smudges.','Made by hand, one mark at a time.',Y)],
  [('A16 Say its message','Choose the saying your two symbols make together. The voice reads your cloth aloud.','',O),('A17 Give your view','A family crest, a sports sign, a letter. Which speaks the way Adinkra does?','No wrong answer.',G)],
  [('A18 Your cloth','It dries in the sun and is saved in your passport.','',E),('A19 The road home','Walk to the gate. It opens into the gallery.','',G)]])
FINISH=[
 ('F1 Show your work','Set what you made on its pedestal. It stays there.','',G),
 ('F2 The title changes','This world’s colour fills part of the big floating title.','',E),
 ('?','Both worlds done?','',G),
 ('F4 Side by side','Your Bauhaus work and your cloth lie on one table. Pick them up.','',B),
 ('F5 Tie the threads','Pull a thread between two things they share. The voice says where it holds and where they differ.','Two traditions, side by side as equals.',G),
 ('F6 The full title','Every colour lights up. Walk around your own show.','',E),
 ('F7 The end','The voice thanks you. Take the headset off. New Visitor clears it for the next person.','',G)]
