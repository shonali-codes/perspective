/* AUTO-COPIED from kavasha.html by port_story.py - do not edit here */
const STAGE_META = {
  1:{name:"ZERO",               sub:"handed away",      color:"#7a4038"},
  2:{name:"FALSE",              sub:"a reaction",       color:"#b06a2a"},
  3:{name:"BORROWED",           sub:"leased",           color:"#d9a441"},
  4:{name:"OWNED · ALONE",      sub:"un-withdrawable",  color:"#6fd0de"},
  5:{name:"OWNED · FOR OTHERS", sub:"the summit",       color:"#b8f0e8"}
};
const STAGE_R = {1:0.90, 2:0.74, 3:0.58, 4:0.44, 5:0.30};
const STAGE_LESSON = {
  1:`Five roads — surrender, revenge, collective conquest, bitterness, and the betrayal of a vision once held. Look how different the lives, and how identical the floor: in every one, your worth ended in someone else's hands, or in a grievance's. The angriest and the meekest stand on the same ground. That is the first discernment — that rage and resignation are the same height.`,
  2:`Two roads of self-deception — the curse flung at the end, and the peace performed to avoid the wound. Both look like strength; both are a reaction, with the enemy still at the centre. One fights the mirror, one flatters it. Neither turns away from it.`,
  3:`Three leased lives — the servant, the hidden, the merciful victor. Each holds a real worth; each holds it on loan. The lender differs — the circle's approval, a crowd's acceptance, the enemy's eyes — but every one can be called in. Borrowed is not false. It is simply never yours to keep.`,
  4:`Eight roads to un-withdrawable worth, walked alone — some at once, some after a fall, some turning only at the last breath. Same height: no one can take what these found. The difference is entirely the cost of the road. The one who turned at once paid nothing; the latecomers paid in years, in a boy, in a borrowed life. Owned is owned — but read what each paid to arrive.`,
  5:`Four who did not stop at freeing themselves — who gathered the thirsting and tried to carry the water to them all. They reach the same un-withdrawable height as the solitary ones, and pay the most for it: the aim fails, allies fall, some die mid-vision. This summit is not higher than the one before — it is the same freedom, turned outward. The last discernment: you cannot conquer the water for another. You can only reach it, and leave the door open.`
};

/* ---------------- the 22 Kavashas ---------------- */
const KAVASHAS = [
  // Stage 1 — ZERO
  {id:"freeze",         nm:"THE ONE WHO AGREED",      glyph:"⛰",  stage:1, ang:15,  ess:"bowed, and never rose"},
  {id:"vengeful",       nm:"THE CONQUEROR",           glyph:"♛",  stage:1, ang:85,  ess:"won the throne, became the insult"},
  {id:"bitter_rubble",  nm:"BITTER IN THE RUBBLE",    glyph:"☍",  stage:1, ang:160, ess:"lost, and turned to poison"},
  {id:"tyrant",         nm:"WHO WON BY FORCE",        glyph:"⚒",  stage:1, ang:235, ess:"a clan that won and ruled by fear"},
  {id:"hunted_own",     nm:"WHO HUNTED HIS OWN",      glyph:"⚔",  stage:1, ang:305, ess:"had the Waters — then hunted his betrayers and fell"},
  // Stage 2 — FALSE
  {id:"fight",          nm:"THE ONE WHO CURSED",      glyph:"✶",  stage:2, ang:55,  ess:"spent his last breath cursing them"},
  {id:"bypass",         nm:"WHO ROSE ABOVE",          glyph:"☁",  stage:2, ang:235, ess:"performed a peace he never felt"},
  // Stage 3 — BORROWED
  {id:"fawn",           nm:"THE ONE WHO SERVED",      glyph:"⚱",  stage:3, ang:30,  ess:"bought a seat he could never own"},
  {id:"flight",         nm:"WHO HID HIS NAME",        glyph:"🌫", stage:3, ang:150, ess:"hid the name, safe and unfree"},
  {id:"merciful",       nm:"THE ONE WHO SPARED",      glyph:"✋", stage:3, ang:270, ess:"spared them — for their eyes"},
  // Stage 4 — OWNED · ALONE
  {id:"straight",       nm:"KAVASHA & THE RIVER",     glyph:"💧", stage:4, ang:0,   ess:"turned inward, and the river came"},
  {id:"stay",           nm:"THE ONE WHO STAYED",      glyph:"◉",  stage:4, ang:45,  ess:"free, and stayed among them"},
  {id:"humbled",        nm:"THE HUMBLED",             glyph:"⤵",  stage:4, ang:90,  ess:"broke, emptied, and turned"},
  {id:"lc_freeze",      nm:"LATECOMER · THE BOY",     glyph:"🜄", stage:4, ang:135, ess:"woke too late to save the boy"},
  {id:"lc_fawn",        nm:"LATECOMER · THE SEAT",    glyph:"🜄", stage:4, ang:180, ess:"gave back the bought seat, and turned"},
  {id:"lc_fight",       nm:"LATECOMER · THE CURSE",   glyph:"🜄", stage:4, ang:225, ess:"turned at the very last breath"},
  {id:"lc_flight",      nm:"LATECOMER · THE MASK",    glyph:"🜄", stage:4, ang:270, ess:"spoke his name, lost the shelter, turned"},
  {id:"lc_bypass",      nm:"LATECOMER · THE MASQUE",  glyph:"🜄", stage:4, ang:315, ess:"felt the real wound at last, and turned"},
  // Stage 5 — OWNED · FOR OTHERS
  {id:"coll_vanish",    nm:"WHO CARRIED THE WATER",   glyph:"≈",  stage:5, ang:40,  ess:"carried the water, freed only himself, vanished"},
  {id:"coll_home",      nm:"THE ONE WHO CAME HOME",   glyph:"⌂",  stage:5, ang:130, ess:"came home hidden, to die in the soil"},
  {id:"hunters",        nm:"WHO WATERED HIS HUNTERS", glyph:"❀", stage:5, ang:220, ess:"watered the ones who came to kill him"},
  {id:"hunted_penitent",nm:"THE HUNTED PENITENT",     glyph:"†",  stage:5, ang:310, ess:"open hands, cut down mid-vision"}
];
const TOTAL = KAVASHAS.length;
function stageNodes(s){ return KAVASHAS.filter(k=>k.stage===s); }
function stageComplete(s){ return stageNodes(s).every(k=>STATE.found[k.id]); }
function kmeta(id){ return KAVASHAS.find(k=>k.id===id); }

/* ---------------- story graph ---------------- */
const STORY = {
  fork1:{type:"fork", scene:"THE VERDICT",
    narr:`<span class="accuse">"You are the son of a maid. We will not eat with you."</span> The seers turn their backs. The fire they will not share with you crackles on. Behind you, the Saraswati — forbidden. Ahead, only sand.`,
    prompt:"You are Kavasha. The words still hang in the air. What do you want, right now?",
    choices:[
      {t:"Perhaps these learned men see something in me I am meant to learn.", to:"f_accept"},
      {t:"I know what I am — and it is not what they say.", to:"f_resist"},
      {t:"My throat is dry. I did not walk here for their fire. I came because I was thirsty.", to:"f_source"}
    ]},
  f_accept:{type:"fork", scene:"THE LOWERED EYES",
    narr:`You lower your gaze. The sages do not look at you. The verdict settles over your shoulders like dust.`,
    prompt:"What does Kavasha do with it?",
    choices:[
      {t:"I will make my peace with the sand. This is my place now.", to:"b_freeze"},
      {t:"I will serve them so faithfully that one day they will see they were wrong about me.", to:"b_fawn"}
    ]},
  b_freeze:{type:"fork", scene:"THE YEARS AFTER",
    narr:`You make your peace, and the peace is a slow dying. Seasons pass; something in you has lain down and does not rise. Then one evening they cast out another — a boy, younger than you were. He looks at you, seated now at the edge of their circle, and asks why you never fought.`,
    prompt:"What rises in you?",
    choices:[
      {t:"Nothing rises. This is the way of things. I bow my head.", to:"freeze"},
      {t:"Something stirs — I cannot watch him die the death I died.", to:"rk_freeze"}
    ]},
  b_fawn:{type:"fork", scene:"THE PRICE OF THE SEAT",
    narr:`You serve, and they let you sit a little closer. Then they test what the seat costs: another outcast comes begging, and they tell you to be the one to turn him away. Prove you are one of them.`,
    prompt:"What do you do?",
    choices:[
      {t:"I turn him away. I have come too far to lose my place now.", to:"fawn"},
      {t:"I would rather lose the seat than buy it with his thirst.", to:"rk_fawn"}
    ]},
  f_resist:{type:"fork", scene:"THE REFUSAL",
    narr:`Something in you will not die agreeing with them. The refusal rises before you can name it.`,
    prompt:"What does that refusal become?",
    choices:[
      {t:"If this is my end, I will meet it speaking the truth to their faces.", to:"b_fight"},
      {t:"I will hide my mother's name and find a people who will have me.", to:"b_flight"},
      {t:"A truth with no power to defend it is only a prayer. I will come back strong enough that no one casts out a Kavasha again.", to:"b_strike"},
      {t:"My brothers thirst in deserts I will never see. I will gather them.", to:"f_unite"}
    ]},
  b_fight:{type:"fork", scene:"THE RAISED STAFFS",
    narr:`The words pour out of you — true, burning, aimed at their faces. They raise their staffs. To the last breath your eyes are on them, and theirs on you.`,
    prompt:"In the final moment —",
    choices:[
      {t:"I curse them with my last breath. Let them remember who they broke.", to:"fight"},
      {t:"I stop. They were never the point. I turn from them, toward the river.", to:"rk_fight"}
    ]},
  b_flight:{type:"fork", scene:"THE RECOGNITION",
    narr:`You go where your name means nothing, and you are taken in — safe, even loved, so long as the burial holds. Years later, at a gathering, a face from the old circle narrows at you. He almost remembers.`,
    prompt:"What do you do?",
    choices:[
      {t:"I deny it. I bury the name deeper and change the subject.", to:"flight"},
      {t:"I stand, and I say the name myself — my mother's name, and mine.", to:"rk_flight"}
    ]},
  b_strike:{type:"fork", scene:"THE RETURN IN FORCE",
    narr:`Years pass. You raise a force and come back like a storm, and you strike the circle that starved you.`,
    prompt:"And the outcome —",
    choices:[
      {t:"The fire falls to me. They kneel in my shadow.", to:"f_win"},
      {t:"You are broken. Your force shatters, and you crawl back into the desert with nothing.", to:"b_humbled"}
    ]},
  f_win:{type:"fork", scene:"THE SEAT IS YOURS",
    narr:`The seers who cast you out now kneel in the sand. The fire is yours. You stand over them.`,
    prompt:"What now?",
    choices:[
      {t:"Let them taste the sand they served me — worse.", to:"b_vengeful"},
      {t:"I will not become them. I will spare them — and in my mercy they will finally see the man they failed to see.", to:"b_merciful"}
    ]},
  b_vengeful:{type:"fork", scene:"THE WHEEL",
    narr:`You seat them in the sand and do not let them rise. You rule from the fire once denied you. Years in, you hear your own voice at the circle's edge, turning away a maid's son — <span class="accuse">"we will not eat with you."</span> And your own men have begun to watch your seat the way you once watched theirs.`,
    prompt:"", choices:[{t:"So it turns.", to:"vengeful", silent:true}]},
  b_merciful:{type:"fork", scene:"THE TEST YOU DID NOT CHOOSE",
    narr:`You spare them, and rule without cruelty — a better rule than fear. Then the years test it. A stronger clan rises; your own desert you; and you are set back in the sand you came from. Stripped of the throne, you reach for the calm you had called ownership — and feel it buckle. It was standing on the victory all along.`,
    prompt:"", choices:[{t:"I feel it give way.", to:"merciful", silent:true}]},
  b_humbled:{type:"fork", scene:"THE RUBBLE",
    narr:`Defeated, nameless again, you crawl back to the same desert they first left you in. Everything you built to prove them wrong is ash. There is nothing left to hold.`,
    prompt:"With nothing left —",
    choices:[
      {t:"I curse the day I was born — the gods, the sand, all of it. Let the bitterness have me.", to:"bitter_rubble"},
      {t:"I stop trying to win. I kneel, with empty hands, and turn inward toward the thirst.", to:"humbled"}
    ]},
  f_unite:{type:"fork", scene:"THE GATHERING",
    narr:`You go into the deserts and find them — cast-out Kavashas, dozens, thirsting as you thirst. They rise when they see you. For the first time, you are not alone.`,
    prompt:"Before the first blow — what do you reach for first?",
    choices:[
      {t:"I have read the old scripture. I know the Waters answer the one who truly sees. I will carry the water to them; the fight is only to clear the way.", to:"b_coll"},
      {t:"We are enough. We are many now. We will take the fire by our own strength — and they will taste what they served us.", to:"b_tyrant"}
    ]},
  b_tyrant:{type:"fork", scene:"WON BY FORCE",
    narr:`You trust your numbers, not the Waters, and your numbers win. The seers are beneath you now — beneath all of you — and you make them taste it, worse than they served you. Already, among your own, the power-hungry are counting the cost of your seat.`,
    prompt:"", choices:[{t:"We have become what we broke.", to:"tyrant", silent:true}]},
  b_coll:{type:"fork", scene:"THE LONG ROAD",
    narr:`You trust the Waters first, and the trust holds you. The Kavashas revolt; allied clans lend you their spears. The seers accept defeat — then hunt you alone. And some of your own, drunk on the new power, sell you to them.`,
    prompt:"Your own have betrayed you. What do you do?",
    choices:[
      {t:"Hunt the traitors. They are worse than the Brahmins ever were.", to:"hunted_own"},
      {t:"Let them go. They were thirsty too.", to:"rk_lenders"}
    ]},
  rk_lenders:{type:"fork", scene:"THE LENDERS",
    narr:`You spare the ones who sold you, and turn fully toward the Waters — but the allied clans who lent you their spears did not march for mercy. They wanted the seers destroyed, and your mercy robs them of it. Enraged, your own lenders turn on you: the force you borrowed has come to collect, and the river is not yet reached.`,
    prompt:"They are upon you. What is in you now?",
    choices:[
      {t:"Open hands. I will not borrow force again, not even to save my life. If this is my death, let it be clean.", to:"hunted_penitent"},
      {t:"I turn inward and see, even as they strike — and the Waters answer, circling me, and they cannot follow onto the banks.", to:"b_hunters"}
    ]},
  b_hunters:{type:"fork", scene:"THE DYING HUNTERS",
    narr:`Stripped of all you won, you walk deeper into the desert — and the Sarasvatī breaks her course and follows you, the barren sand greening at your feet. The seers who come hunting find no water following <em>them</em>; they begin to die of the very thirst they meant for you. You lifted no hand.`,
    prompt:"They are dying out there, your hunters. What do you do?",
    choices:[
      {t:"Let the desert take them. I turn away.", to:"f_return"},
      {t:"I carry water to the ones who came to kill me.", to:"hunters"}
    ]},
  f_return:{type:"fork", scene:"THE SEARCH THAT NEVER ENDS",
    narr:`Later, Kavashas and Brahmins sit in one room and worship the one they could neither keep nor kill. They are searching for you now — to honour you.`,
    prompt:"What do you do?",
    choices:[
      {t:"Vanish into the desert. Be no one, forever.", to:"coll_vanish"},
      {t:"Go home in disguise. I want only to die in the soil that made me.", to:"coll_home"}
    ]},
  f_source:{type:"fork", scene:"THE THIRST",
    narr:`You turn from the sages toward the river you are forbidden to drink. Your mouth is dry. The water moves, indifferent to who is allowed near it.`,
    prompt:"What rises in you as you face it?",
    choices:[
      {t:"I forgive them. I feel no anger — only peace. I release it all and rise above.", to:"b_bypass"},
      {t:"I stop asking who is allowed to drink. I turn inward, into the thirst itself, and wait for what it shows me.", to:"b_straight"}
    ]},
  b_bypass:{type:"fork", scene:"THE CRACK",
    narr:`You forgive at once; you feel nothing but peace, and it looks like the holiest answer of all. For years the calm holds. Then, unbidden, the old wound surfaces — the thirst you never let yourself feel, the fear you stepped over.`,
    prompt:"The wound is here, uninvited. What do you do?",
    choices:[
      {t:"I rise above it again. I will not be ruled by anger.", to:"bypass"},
      {t:"I let it finally burn. I stop performing peace and feel what I buried.", to:"rk_bypass"}
    ]},
  b_straight:{type:"fork", scene:"THE VISION",
    narr:`You stop asking who is allowed. Alone, in the full agony of thirst, you turn inward — and you <em>see</em>. Not with the eyes: the hymn to the Waters, to Apām Napāt, the Child of the Waters, rises in you as if remembered from before your birth. You chant what you did not know you knew. And the Sarasvatī hears — she breaks her course, rushes into the desert, circles you, and the barren sand turns green around your knees.`,
    prompt:"", choices:[{t:"The river has come to me.", to:"f_awe", silent:true}]},
  f_awe:{type:"fork", scene:"THE SAGES COME",
    narr:`The seers see the river bend to you — the dead sand gone fertile where you knelt — and they come, not to cast you out now, but in awe, to honour you.`,
    prompt:"What do you do?",
    choices:[
      {t:"I withdraw. I need nothing from them — not their scorn, not their praise.", to:"straight"},
      {t:"I stay among them, known, needing nothing. I do not leave the world; I am simply free in it.", to:"stay"}
    ]},
  /* reckoning beats → each its own Latecomer */
  rk_freeze:{type:"fork", scene:"THE BOY",
    narr:`You rise, after all these years, to stand between them and the boy. But the man who rises is the one who lay down for twenty seasons, unpracticed at defiance. By the time you reach him the circle has closed; the boy is driven out, and the desert takes him as it nearly took you. You could not save him. Yet something in you has finally woken — and you turn inward, into the thirst, and begin to see.`,
    prompt:"", choices:[{t:"The hymn rises — too late for him.", to:"lc_freeze", silent:true}]},
  rk_fawn:{type:"fork", scene:"THE SEAT, RENOUNCED",
    narr:`You will not turn the outcast away. The circle sees it at once — you were never one of them, only useful — and they cast you out a second time; the seat you bought with years of service is gone in a breath. Standing again in the sand you crawled from, lighter now, stripped of the thing you sold yourself for, you turn inward into the thirst and begin to see.`,
    prompt:"", choices:[{t:"The hymn rises in me.", to:"lc_fawn", silent:true}]},
  rk_fight:{type:"fork", scene:"THE LAST BREATH, TURNED",
    narr:`The staffs are above you; the curse is already in your throat. And in that final breath you stop — they were never worth your dying word. You let them fall from your mind entirely and turn, in the last instant, inward, into the thirst you forbade yourself to feel. The hymn rises where the curse would have been.`,
    prompt:"", choices:[{t:"Not a curse — a hymn.", to:"lc_fight", silent:true}]},
  rk_flight:{type:"fork", scene:"THE NAME, SPOKEN",
    narr:`You stand, and you say it — your mother's name, and yours — before the people who sheltered the stranger you pretended to be. They recoil; the shelter closes; you are cast into the open again, no crowd to hold you now. And in the open, with nothing left to hide, you turn inward into the thirst and begin to see.`,
    prompt:"", choices:[{t:"Unhidden at last, the hymn rises.", to:"lc_flight", silent:true}]},
  rk_bypass:{type:"fork", scene:"THE WOUND, FELT",
    narr:`You stop rising above it. You let the buried thirst and the old fear flood back, and for the first time you feel what you spent years performing past. It nearly drowns you. But felt at last — truly — the wound stops being a costume, and from inside the real pain, not above it, you turn into the thirst and begin to see.`,
    prompt:"", choices:[{t:"From the real wound, the hymn rises.", to:"lc_bypass", silent:true}]},

  /* ----------------- VERDICTS (22) ----------------- */
  freeze:{type:"leaf", id:"freeze", title:"KAVASHA WHO AGREED", own:"zero", cost:"high", costText:"HIGH — the whole self",
    ending:`You bow your head, and do not raise it again. The verdict becomes the ground you live on.`,
    why:`You just watched it — you made their word your place and lay down inside it. Worth you hand to your accusers cannot be given back, because you gave it away.`},
  vengeful:{type:"leaf", id:"vengeful", title:"THE CONQUEROR", own:"zero", cost:"high", costText:"HIGH — self-corroding",
    ending:`You rule from the fire once denied you — and become its first cruel voice, while your own begin to count the cost of your seat.`,
    why:`You watched the wheel turn in your own hands: you needed them crushed to feel your worth, so the day your grip slips, the verdict returns. You did not refute it — you became its new tyrant.`},
  bitter_rubble:{type:"leaf", id:"bitter_rubble", title:"BITTER IN THE RUBBLE", own:"zero", cost:"high", costText:"HIGH — swallowed whole",
    ending:`You curse it all — the day you were born, the gods, the sand — and the bitterness becomes your whole self. You are owned, entirely, by a grievance that has no throne left to sit on.`,
    why:`You fought, you lost, and instead of turning you turned to poison. This is not the agreeing death of the one who bowed — it is louder, and emptier. A grievance with no power left is still a master; you handed yourself to it completely.`},
  tyrant:{type:"leaf", id:"tyrant", title:"THE ONES WHO WON BY FORCE", own:"zero", cost:"high", costText:"HIGH — a larger tyranny",
    ending:`You win by strength, and rule a seat held only by force, while the power-hungry among you begin to count.`,
    why:`Numbers did not change the axis. A clan borrows worth no more truly than a lone man does — the day the strength fails, the verdict returns. And a cruelty that is righteous and shared is the hardest kind ever to lay down.`},
  hunted_own:{type:"leaf", id:"hunted_own", title:"WHO HUNTED HIS OWN", own:"zero", cost:"high", costText:"HIGH — he had it, then lost it",
    ending:`You had trusted the Waters, and the trust had carried you — you were nearly free. Then your own sold you, and the betrayal turned you. You hunt the traitors down, and in hunting them you become a seat held by vengeance, your worth once more resting on who you can crush.`,
    why:`This is the most painful fall in the web: you <em>had</em> it. You had reached the Waters. Then a wound pulled you back onto the axis you had escaped, and vengeance re-borrowed your worth — now it rests on the traitors staying beneath you. You traded an ownership you already held for the brief heat of being right.`},

  fight:{type:"leaf", id:"fight", title:"KAVASHA WHO CURSED THEM", own:"false", cost:"high", costText:"HIGH — and futile",
    ending:`Your last breath is spent on them. To the end, they are the measure of your life.`,
    why:`You felt it: even in refusing them, your final word was addressed to them. To spend your death on your enemy is to crown him the judge of your worth.`},
  bypass:{type:"leaf", id:"bypass", title:"KAVASHA WHO ROSE ABOVE", own:"false", cost:"medium", costText:"The unfelt wound",
    ending:`You rise above it again, and the calm closes back over the wound you would not feel.`,
    why:`You saw the crack open: a peace performed over a fear you never felt is the old wound in better clothes. Real surrender has no audience — but you were always watching yourself be calm.`},

  fawn:{type:"leaf", id:"fawn", title:"KAVASHA WHO SERVED", own:"borrowed", cost:"high", costText:"HIGH — a bent posture",
    ending:`You turn the outcast away, and keep your seat. It is real. It is also theirs to take back, and you will never forget it.`,
    why:`You saw the price with your own eyes: the seat costs another man's thirst, and still belongs to them. A worth that must be granted can always be withdrawn — you were never free, only on probation.`},
  flight:{type:"leaf", id:"flight", title:"KAVASHA WHO HID HIS NAME", own:"borrowed", cost:"medium", costText:"A life concealed",
    ending:`You deny it, and bury the name deeper. You stay safe — one sentence from collapse, for the rest of your life.`,
    why:`You just lived the fragility: a single face from the past, and it nearly fell. Worth leased from a crowd's acceptance is only safe while the lie holds.`},
  merciful:{type:"leaf", id:"merciful", title:"KAVASHA WHO SPARED THEM", own:"borrowed", cost:"high", costText:"HIGH — a war, then mercy",
    ending:`Stripped of the throne, you reach for the calm you called ownership — and feel it give way.`,
    why:`You did not have to be told; you felt it buckle. A peace that needs the victory is a peace someone can take. And hear your own words — <em>"they'll finally see the man they failed to see"</em> — you spared them for their eyes. They were your measure to the end.`},

  straight:{type:"leaf", id:"straight", title:"KAVASHA AND THE RIVER", own:"owned", cost:"none", costText:"NONE — immediate, alone",
    ending:`You withdraw, needing nothing from them — not their scorn, not their praise. The river is enough.`,
    why:`You did not forgive, defeat, or rise above them — you forgot them, turned inward into the thirst, and <em>saw</em>. The hymn to the Waters rose, and the river came. That the Brahmins were nowhere in your mind is the whole of your freedom — and it cost no one anything.`},
  stay:{type:"leaf", id:"stay", title:"THE ONE WHO STAYED", own:"owned", cost:"none", costText:"NONE — present, unafraid",
    ending:`You stay among them — known, reachable, needing nothing. You do not leave the world to be free of it; you are simply free within it.`,
    why:`The hardest freedom: owned and present at once. You turned inward and saw, the river answered, and then you let them see you and asked nothing back — not even distance. A worth that can stand being recognised, among the very people who denied it, is a worth no one can grant or withdraw. This is where the first Kavasha's story actually ends.`},
  humbled:{type:"leaf", id:"humbled", title:"THE HUMBLED", own:"owned", cost:"high", costText:"HIGH — defeat was the door",
    ending:`With empty hands and nothing left to win, you turn inward — and the hymn rises, and the river answers the broken man as it would have answered the whole one.`,
    why:`You had to lose everything you built to prove them wrong before you could stop needing to prove it. The vision did not come to the conqueror; it came to the man with nothing left to hold. Defeat was the door you would not walk through any other way.`},
  lc_freeze:{type:"leaf", id:"lc_freeze", title:"LATECOMER — THE BOY", own:"owned", cost:"high", costText:"HIGH — a boy paid for the delay",
    ending:`You wake after twenty seasons bowed — too slow. The boy is already driven out, the desert already closing over him. You could not save him. But you turn, at last, inward, and the hymn rises; the Sarasvatī bends to you. The river does not ask how late you came.`,
    why:`Real ownership — you turned, truly, and the Waters do not measure the hour. But a boy paid for the years you spent agreeing with them. You arrived owned, and the river could not give back what the delay cost.`},
  lc_fawn:{type:"leaf", id:"lc_fawn", title:"LATECOMER — THE SEAT", own:"owned", cost:"high", costText:"HIGH — the years you knelt",
    ending:`You refuse to turn the outcast away, and the circle casts you out a second time — the seat you bought with years of service gone in a breath. Lighter, emptied, you turn inward, and the hymn rises; the river comes.`,
    why:`You spent years buying a seat, then gave it back for a stranger — and that giving-back was the turning. Owned, truly. But the river could not return the years you knelt. The freedom was always there; you paid for it in servility first.`},
  lc_fight:{type:"leaf", id:"lc_fight", title:"LATECOMER — THE CURSE", own:"owned", cost:"high", costText:"HIGH — a whole life in enmity",
    ending:`The staffs are above you, the curse already in your throat — and you stop. They were never worth your dying word. You turn, in the last breath, inward, and the hymn rises where the curse would have been. The river answers.`,
    why:`You turned at the very edge of death — real, un-withdrawable. But a whole life stood in enmity first, every year of it spent with them as your measure. Owned, at the last possible instant, after a lifetime borrowed to the men you hated.`},
  lc_flight:{type:"leaf", id:"lc_flight", title:"LATECOMER — THE MASK", own:"owned", cost:"high", costText:"HIGH — a borrowed life",
    ending:`You say your name aloud — your mother's, and yours — and the shelter closes; you are cast into the open again, unhidden now. And in the open, with nothing left to conceal, you turn inward, and the river comes.`,
    why:`The unmasking was the turning — you stopped needing to hide, and the Waters answered the man who finally stood as himself. Owned. But a borrowed life came first: years lived as someone else, safe and unfree, that the river could not give back.`},
  lc_bypass:{type:"leaf", id:"lc_bypass", title:"LATECOMER — THE MASQUE", own:"owned", cost:"high", costText:"HIGH — years performing",
    ending:`You stop rising above it. You let the buried thirst and fear flood back, and it nearly drowns you — but felt, at last, truly. From inside the real wound, not above it, you turn inward, and the hymn rises; the river comes.`,
    why:`The honest grief was the turning — the Waters answered the felt wound, never the costume. Owned, truly. But you performed peace for years before you let yourself feel it, and that performance was its own quiet exile.`},

  coll_vanish:{type:"leaf", id:"coll_vanish", title:"KAVASHA WHO CARRIED THE WATER", own:"owned", cost:"high", costText:"HIGH — the aim failed; allies fell",
    ending:`You set out to free them all, and in the end the river follows only you. You vanish, and are never found.`,
    why:`The seeing beneath it was real — you turned inward first, and betrayed, with nothing, in the desert, your worth could not be taken. The cost was the war itself: allies died, your own fractured, and you freed only yourself, by the solitary turning that waited on the very first day.`},
  coll_home:{type:"leaf", id:"coll_home", title:"KAVASHA WHO CAME HOME", own:"owned", cost:"high", costText:"HIGH — everything released",
    ending:`You come home hidden, and walk past the temple that worships your name without turning your head. You came for the soil, not the reverence — to lie down in the ground that made you.`,
    why:`You hold a worth no one around you even knows is there, so no one can touch it. And you refuse the worship — not by hiding from it, but by wanting something simpler: home. The quietest freedom in the story. <span style="color:var(--muted)">(One step is still unwalked — to come home with your face uncovered.)</span>`},
  hunters:{type:"leaf", id:"hunters", title:"WHO WATERED HIS HUNTERS", own:"owned", cost:"high", costText:"HIGH — and spent on mercy",
    ending:`You carry water to the ones who came to kill you. They drink from the hand they hunted, and the desert keeps no one it did not have to.`,
    why:`You were already beyond their reach — the river had answered your seeing, and followed you, not them. From that ground, with nothing left to protect, you spent your freedom on your enemies. Ownership so complete it had room for the ones who denied it — the summit with its hands open.`},
  hunted_penitent:{type:"leaf", id:"hunted_penitent", title:"THE HUNTED PENITENT", own:"owned", cost:"high", costText:"HIGH — your life, mid-vision",
    ending:`You meet your own lenders with open hands, and they cut you down in the sand, the hymn half-risen on your lips. The river was coming. You did not live to see it arrive.`,
    why:`You turned in earnest — borrowed force would not touch you again, not even to save your life — and that turning was yours, un-withdrawable even by the blade. Death took your life, not your ownership. The rarest ending: owned completely, witnessed by no one, rewarded with nothing. The seeing was the whole of it.`}
};

const OWN_RUNGS = [
  {key:"zero",     label:"ZERO — handed away"},
  {key:"false",    label:"FALSE — a reaction"},
  {key:"borrowed", label:"BORROWED — leased"},
  {key:"owned",    label:"OWNED — un-withdrawable"}
];

/* ---------------- state ---------------- */
const KEY = "kavasha_v4";
function loadState(){ try{ const s=JSON.parse(localStorage.getItem(KEY)); if(s&&s.found){ s.crowns=s.crowns||{}; s.lives=s.lives||1; return s; } }catch(e){} return {found:{}, attempts:0, crowns:{}, lives:1}; }
function saveState(s){ try{ localStorage.setItem(KEY, JSON.stringify(s)); }catch(e){} }
let STATE = loadState();
let trail = [];
let currentLeaf = null;
const app = document.getElementById("app");
function foundCount(){ return Object.keys(STATE.found).length; }
function shuffle(a){ a=a.slice(); for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1)); [a[i],a[j]]=[a[j],a[i]];} return a; }
function reduceMotion(){ return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches; }
function computeCrowns(){
  return {
    ascending: [1,2,3,4,5].every(s=>stageNodes(s).some(k=>STATE.found[k.id])),
    discerning:[1,2,3,4,5].some(s=>stageComplete(s)),
    king: KAVASHAS.every(k=>STATE.found[k.id])
  };
}
const CROWN_META = {
  ascending:{title:"THE ASCENDING KAVASHA", glyph:"⟁",
    line:`You have touched all five heights with your own choices — the floor and the summit both. This is the Path of Ascent. Your web is complete enough to carry. Rest here, or walk on.`},
  discerning:{title:"THE DISCERNING KAVASHA", glyph:"◈",
    line:`You have seen every face of a single height, and can tell them apart. This is discernment — not knowing the names, but feeling the difference. You are the Discerning Kavasha.`},
  king:{title:"THE KING KAVASHA", glyph:"♔",
    line:`You have walked all that is named — twenty-two roads. And still the web runs on into the dark, strands without number, nodes no one will ever light. For the paths are infinite, and no one maps the infinite. You are King Kavasha — not because you finished the web, but because you learned it cannot be finished.`}
};

const LIFE_MAX=465;
