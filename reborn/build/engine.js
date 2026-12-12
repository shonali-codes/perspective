/* AUTO-COPIED from kavasha.html by port_story.py - do not edit here */

/* ============================ CONFIG — EDIT THESE ============================ */
const CONFIG = {
  OWNER_EMAIL:   "perspectivethecoreaudit@gmail.com",  // order queries / challenge-the-verdict
  INSTA_TAG:     "@perspective.the.queen",             // your tag (share card + reward)
  DISCOUNT:      "20%",                                 // tee discount for taggers (tee only)
  FORM_ENDPOINT: "https://formspree.io/f/mqparreb",     // orders captured to you (same as collections.html)
  PAYMENT_URL:   "https://razorpay.me/@shonalicodes",   // payment (same as collections.html)
  HOME_URL:      "index.html"                           // PERSPECTIVE home (sits beside this file)
};
const AUDIO = { shloka:"" };
/* ============================================================================ */

/* ---------------- stages ---------------- */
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

/* ---------------- audio ---------------- */
const audShloka = document.getElementById("aud-shloka");
let soundOn = false, audioReady = false, audioCtx = null;
function hasAudio(){ return !!AUDIO.shloka; }
function getCtx(){ try{ if(!audioCtx){ const AC=window.AudioContext||window.webkitAudioContext; if(AC) audioCtx=new AC(); } if(audioCtx&&audioCtx.state==="suspended") audioCtx.resume(); }catch(e){} return audioCtx; }
function initAudio(){ getCtx(); if(audioReady || !hasAudio()) return; audShloka.src=AUDIO.shloka; audShloka.volume=.55; audioReady=true; soundOn=true; }
function audioForScreen(){ if(!soundOn || !audioReady) return; try{ audShloka.play().catch(()=>{}); }catch(e){} }
function ringGhanti(){
  if(!soundOn) return; const ctx=getCtx(); if(!ctx) return;
  try{ const now=ctx.currentTime; const master=ctx.createGain(); master.connect(ctx.destination);
    master.gain.setValueAtTime(0.0001, now); master.gain.exponentialRampToValueAtTime(0.45, now+0.012); master.gain.exponentialRampToValueAtTime(0.0001, now+3.4);
    const base=548; [[1,1],[2.01,0.6],[2.77,0.42],[3.94,0.26],[5.4,0.16]].forEach(([f,g])=>{
      const o=ctx.createOscillator(); o.type="triangle"; o.frequency.value=base*f; const gg=ctx.createGain(); gg.gain.value=g; o.connect(gg); gg.connect(master); o.start(now); o.stop(now+3.4); });
  }catch(e){}
}
function ringConch(){
  if(!soundOn) return; const ctx=getCtx(); if(!ctx) return;
  try{
    const now=ctx.currentTime, dur=3.3;
    const master=ctx.createGain(); master.connect(ctx.destination);
    master.gain.setValueAtTime(0.0001, now);
    master.gain.exponentialRampToValueAtTime(0.5, now+0.5);
    master.gain.setValueAtTime(0.5, now+2.1);
    master.gain.exponentialRampToValueAtTime(0.0001, now+dur);
    const f0=300;
    [[1,0.5],[2,0.32],[3,0.2],[4,0.12],[5,0.07]].forEach(([h,g])=>{
      const o=ctx.createOscillator(); o.type="sawtooth";
      o.frequency.setValueAtTime(f0*h*0.955, now);
      o.frequency.linearRampToValueAtTime(f0*h, now+0.6);
      const lfo=ctx.createOscillator(); lfo.frequency.value=5.5; const lg=ctx.createGain(); lg.gain.value=f0*h*0.012; lfo.connect(lg); lg.connect(o.frequency); lfo.start(now); lfo.stop(now+dur);
      const lp=ctx.createBiquadFilter(); lp.type="lowpass"; lp.frequency.value=2200;
      const g1=ctx.createGain(); g1.gain.value=g;
      o.connect(lp); lp.connect(g1); g1.connect(master); o.start(now); o.stop(now+dur);
    });
    const nb=ctx.createBuffer(1, Math.floor(ctx.sampleRate*dur), ctx.sampleRate); const chd=nb.getChannelData(0);
    for(let i=0;i<chd.length;i++) chd[i]=(Math.random()*2-1)*0.5;
    const ns=ctx.createBufferSource(); ns.buffer=nb;
    const bp=ctx.createBiquadFilter(); bp.type="bandpass"; bp.frequency.value=1100; bp.Q.value=0.8;
    const ng=ctx.createGain(); ng.gain.setValueAtTime(0.0001,now); ng.gain.exponentialRampToValueAtTime(0.12,now+0.3); ng.gain.exponentialRampToValueAtTime(0.0001,now+dur);
    ns.connect(bp); bp.connect(ng); ng.connect(master); ns.start(now); ns.stop(now+dur);
  }catch(e){}
}
function celebrationBurst(){
  if(reduceMotion()) return;
  const layer=document.createElement("div");
  layer.style.cssText="position:fixed;left:0;top:0;right:0;bottom:0;pointer-events:none;overflow:hidden;z-index:60";
  document.body.appendChild(layer);
  const N=28, ox=(window.innerWidth||360)/2, oy=(window.innerHeight||640)*0.42;
  for(let i=0;i<N;i++){
    const p=document.createElement("div");
    p.style.cssText=`position:absolute;left:${ox}px;top:${oy}px;width:8px;height:8px;border-radius:50%;background:${Math.random()<0.5?'#f3cf72':'#6fd0de'}`;
    layer.appendChild(p);
    const ang=Math.PI*2*i/N+Math.random()*0.5, dist=90+Math.random()*180;
    try{ p.animate([{transform:"translate(-50%,-50%) scale(1)",opacity:1},{transform:`translate(${Math.cos(ang)*dist}px,${Math.sin(ang)*dist}px) scale(0)`,opacity:0}],{duration:1000+Math.random()*700,easing:"cubic-bezier(.2,.7,.3,1)",fill:"forwards"}); }catch(e){}
  }
  setTimeout(()=>layer.remove(), 2100);
}
/* web -> link encoding (no backend): the user's lit nodes + discovery order ride in the URL */
function encodeWeb(){
  const order = KAVASHAS.map((k,i)=>({k,i})).filter(o=>STATE.found[o.k.id])
    .sort((a,b)=>STATE.found[a.k.id].attempt-STATE.found[b.k.id].attempt);
  return "1"+order.map(o=>o.i.toString(36)).join("");
}
function sendMyWeb(){
  const code=encodeWeb();
  try{ ringGhanti(); celebrationBurst(); }catch(e){}
  setTimeout(function(){ location.hash="meet="+code; }, 450);
}
function toggleSound(){
  if(!audioReady){ initAudio(); soundOn=true; } else { soundOn=!soundOn; }
  if(!soundOn){ audShloka.pause(); } else { getCtx(); audioForScreen(); }
  const snd=document.querySelector(".topbar .snd"); if(snd) snd.textContent = soundOn?"🔊":"🔇";
}
let lastKind="none", lastView="title";

/* ---------------- spider (auspicious, walking) ---------------- */
const SPIDER_SVG = `<svg viewBox="-50 -50 100 100" xmlns="http://www.w3.org/2000/svg">
  <defs><radialGradient id="kgold" cx="50%" cy="36%" r="66%">
    <stop offset="0%" stop-color="#f3cf72"/><stop offset="58%" stop-color="#d9a441"/><stop offset="100%" stop-color="#8c611f"/>
  </radialGradient></defs>
  <g class="legsA" fill="none" stroke="#d9a441" stroke-width="2.4" stroke-linecap="round">
    <path d="M7,-10 Q27,-30 45,-41"/><path d="M8,4 Q31,13 49,18"/>
    <path d="M-7,-10 Q-27,-30 -45,-41"/><path d="M-8,4 Q-31,13 -49,18"/>
  </g>
  <g class="legsB" fill="none" stroke="#d9a441" stroke-width="2.4" stroke-linecap="round">
    <path d="M8,-4 Q31,-14 49,-19"/><path d="M7,10 Q27,29 43,41"/>
    <path d="M-8,-4 Q-31,-14 -49,-19"/><path d="M-7,10 Q-27,29 -43,41"/>
  </g>
  <g class="sbody">
    <ellipse cx="0" cy="-11" rx="9" ry="8" fill="url(#kgold)"/>
    <ellipse cx="0" cy="11" rx="14" ry="19.5" fill="url(#kgold)"/>
    <path d="M0,0 L0,28" stroke="#5a3410" stroke-width="1.2" opacity=".45"/>
    <circle cx="-5.5" cy="16" r="1.8" fill="#5a3410" opacity=".45"/><circle cx="5.5" cy="16" r="1.8" fill="#5a3410" opacity=".45"/>
    <circle cx="0" cy="0" r="3.6" fill="#fff6dc"/>
    <circle cx="0" cy="0" r="5.6" fill="none" stroke="#fff6dc" stroke-width="1" opacity=".5"/>
    <circle cx="-3" cy="-17" r="1.6" fill="#fff6dc"/><circle cx="3" cy="-17" r="1.6" fill="#fff6dc"/>
  </g>
</svg>`;
function spawnSpider(){
  if(reduceMotion()) return;
  if(document.querySelector(".spider")) return;
  let layer=document.getElementById("spiderlayer");
  if(!layer){ layer=document.createElement("div"); layer.id="spiderlayer"; document.body.appendChild(layer); }
  const dir = Math.random()<0.5?1:-1; const yTop = 14 + Math.random()*58;
  const el=document.createElement("div"); el.className="spider"; el.style.top = yTop+"vh";
  if(dir>0){ el.style.left="-30vw"; el.style.animation="walkR 11s linear forwards"; }
  else{ el.style.right="-30vw"; el.style.animation="walkL 11s linear forwards"; }
  el.innerHTML = SPIDER_SVG; layer.appendChild(el);
  setTimeout(()=>el.remove(), 11300);
}
function maybeSpider(p){ if(Math.random() < (p||0.3)) setTimeout(spawnSpider, 600); }

/* ---------------- the Woven Path (life clock + veil + reincarnation) ---------------- */
const LIFE_MAX = 465; // seconds of fork-time in one life (~7.75 min); clock runs only on story/fork screens
let lifeElapsed = 0, onFork = false, timeUp = false, lifeTimer = null, lastTick = 0, currentFork = null;
function veilWebSVG(){
  const C=50; let s="";
  [10,20,30,41,53,67].forEach(r=>{ let pts=""; for(let a=0;a<360;a+=20){ const g=(a-90)*Math.PI/180; pts+=`${(C+Math.cos(g)*r).toFixed(1)},${(C+Math.sin(g)*r).toFixed(1)} `; } s+=`<polygon points="${pts.trim()}" fill="none" stroke="#d9a441" stroke-width="0.32" opacity="0.55"/>`; });
  for(let a=0;a<360;a+=20){ const g=(a-90)*Math.PI/180; s+=`<line x1="${C}" y1="${C}" x2="${(C+Math.cos(g)*72).toFixed(1)}" y2="${(C+Math.sin(g)*72).toFixed(1)}" stroke="#d9a441" stroke-width="0.32" opacity="0.42"/>`; }
  return `<svg class="veil-web" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">${s}</svg>`;
}
function ensureVeil(){
  let v=document.getElementById("veil");
  if(!v){ v=document.createElement("div"); v.id="veil";
    v.innerHTML=`<div class="veil-dark"></div>${veilWebSVG()}<div class="veil-reinc"><div class="r-line">Time is up.</div><span class="cta teal" onclick="reincarnate()">☸ Reincarnate?</span></div>`;
    document.body.appendChild(v);
  }
  return v;
}
function startLifeClock(){ if(lifeTimer) return; lastTick=Date.now(); lifeTimer=setInterval(tickLife, 300); }
function tickLife(){
  const now=Date.now(); const dt=(now-lastTick)/1000; lastTick=now;
  if(onFork && !timeUp){ lifeElapsed+=dt; if(lifeElapsed>=LIFE_MAX){ lifeElapsed=LIFE_MAX; timeUp=true; } }
  updateVeil();
}
function updateVeil(){
  const v=ensureVeil();
  if(!onFork){ v.style.display="none"; v.style.pointerEvents="none"; return; }
  v.style.display="block";
  const p=Math.min(1, lifeElapsed/LIFE_MAX), ep=Math.pow(p,1.8);
  const web=v.querySelector(".veil-web"), dark=v.querySelector(".veil-dark"), reinc=v.querySelector(".veil-reinc");
  if(timeUp){ v.style.pointerEvents="auto"; reinc.style.display="flex"; web.style.opacity="0.95"; dark.style.opacity="0.92"; }
  else { v.style.pointerEvents="none"; reinc.style.display="none"; web.style.opacity=(ep*0.9).toFixed(3); dark.style.opacity=(ep*0.82).toFixed(3); }
}
function hideVeil(){ const v=document.getElementById("veil"); if(v){ v.style.display="none"; v.style.pointerEvents="none"; } }
function reincarnate(){
  lifeElapsed=0; timeUp=false; STATE.lives=(STATE.lives||1)+1; saveState(STATE);
  const v=document.getElementById("veil");
  if(v){ v.style.pointerEvents="none"; const r=v.querySelector(".veil-reinc"); if(r) r.style.display="none";
    v.querySelector(".veil-web").style.opacity="0"; v.querySelector(".veil-dark").style.opacity="0"; }
  if(currentFork) renderFork(currentFork); else renderTitle();
}

/* ---------------- chrome ---------------- */
function topbar(){
  const snd = hasAudio() ? `<span class="snd" onclick="toggleSound()">${soundOn?"🔊":"🔇"}</span>` : "";
  return `<div class="topbar">
    <span class="brand" onclick="go('title')">◄ KAVASHA</span>
    <span class="lifelabel">LIFE ${STATE.lives||1}</span>
    <span>${snd}<span class="count" onclick="go('web')"> WEB ${String(foundCount()).padStart(2,"0")}/${TOTAL} ►</span></span>
  </div>`;
}

/* ---------------- title / cosmos ---------------- */
function cosmosHTML(){
  const glyphs=["ॐ","ॐ","ॐ","अ","आ","प","न","स","व","म","ह","ऋ","क","ऊ","श","त"];
  let stars="";
  for(let i=0;i<46;i++){ const x=(Math.random()*100).toFixed(1), y=(Math.random()*100).toFixed(1);
    const s=(Math.random()*1.6+0.6).toFixed(1), d=(Math.random()*4).toFixed(1), dur=(2.4+Math.random()*3).toFixed(1);
    stars+=`<span class="star" style="left:${x}%;top:${y}%;width:${s}px;height:${s}px;animation-delay:${d}s;animation-duration:${dur}s"></span>`; }
  let mantras="";
  for(let i=0;i<13;i++){ const g=glyphs[Math.floor(Math.random()*glyphs.length)];
    const x=(Math.random()*86+3).toFixed(1), y=(Math.random()*76+4).toFixed(1); const size=(Math.random()*28+16).toFixed(0);
    const op=(Math.random()*0.16+0.12).toFixed(2); const dur=(18+Math.random()*22).toFixed(0), delay=(-Math.random()*20).toFixed(0);
    const dx=(Math.random()*44-22).toFixed(0), dy=(Math.random()*44-22).toFixed(0);
    mantras+=`<span class="mantra" style="left:${x}%;top:${y}%;font-size:${size}px;opacity:${op};--dx:${dx}px;--dy:${dy}px;animation-duration:${dur}s;animation-delay:${delay}s">${g}</span>`; }
  return `<div class="stars">${stars}</div><div class="mantras">${mantras}</div><div class="omcenter">ॐ</div>`;
}
function renderTitle(){
  lastKind="ambient"; lastView="title"; onFork=false; hideVeil(); audioForScreen();
  app.innerHTML = topbar() + `
   <div class="hero fadein">
     ${cosmosHTML()}
     <div class="title">KAVASHA</div>
     <div class="subtitle">AN INTERACTIVE-STORY-GAME</div>
   </div>
   <p class="narr" style="margin-top:22px">On the banks of the Saraswati, the seers cast out a boy — a slave-woman's son, a gambler, no Brahmin — and left him in the desert to die of thirst.</p>
   <p class="narr">Every path he could have taken from that moment still waits in the sand. <em>You are Kavasha.</em> Walk one, and discover which Kavasha you become — and climb, by degrees, toward the one who was free.</p>
   <div class="center" style="margin-top:22px">
     <span class="cta" onclick="startRun()">Step into the sand</span>
     <span class="cta ghost" onclick="go('web')">The web of paths</span>
     <a class="cta ghost" href="${CONFIG.HOME_URL}">⌂ PERSPECTIVE</a>
   </div>
   <div class="credit">
     Story inspired by the legend of <b>Kavaṣa Ailūṣa</b> (Aitareya Brāhmaṇa) — who, dying of thirst, turned inward and saw the hymn to the Waters, and the Sarasvatī changed her course to answer him.<br>
     Original retelling that sparked this: <b>India in Pixels</b>.<br>
     A <b>PERSPECTIVE</b> piece — an audit for the mind.
   </div>`;
  maybeSpider(0.25);
}
function startRun(){ initAudio(); startLifeClock(); trail=[]; go("fork1"); }

/* ---------------- fork ---------------- */
function renderFork(id){
  const n = STORY[id];
  lastKind="story"; lastView=id; onFork=true; currentFork=id; audioForScreen(); updateVeil();
  const choices = n.choices.length>1 ? shuffle(n.choices) : n.choices;
  app.innerHTML = topbar() + `
    <div class="fadein">
      <h2 class="scene">${n.scene}</h2>
      <p class="narr">${n.narr}</p>
      ${n.prompt ? `<div class="roleplay">YOU ARE KAVASHA</div><p class="prompt">${n.prompt}</p>` : ``}
      <div id="choices"></div>
    </div>`;
  const box = document.getElementById("choices");
  choices.forEach(c=>{ const b=document.createElement("div");
    if(c.silent){ b.className="btn cont"; b.textContent=c.t; } else { b.className="btn"; b.innerHTML=`<span class="q">"</span>${c.t}<span class="q">"</span>`; }
    b.onclick=()=>{ if(!c.silent) trail.push(c.t); go(c.to); }; box.appendChild(b); });
  window.scrollTo(0,0); maybeSpider(0.22);
}

/* ---------------- verdict ---------------- */
function productsBlock(){
  return `<div class="block" style="margin-top:20px; border-style:solid; border-color:var(--gold)">
      <h4>SEND ME MY WEB</h4>
      <p class="note">Your web — lit in the order <b>you</b> walked it — is yours. Send it to PERSPECTIVE, where it becomes something to wear: the same web, your own thread, no two alike.</p>
      <div style="margin-top:12px"><span class="cta teal" onclick="sendMyWeb()">✦ Send me my web →</span></div>
      <p class="note" style="margin-top:12px">On PERSPECTIVE: Oversized cotton tee ₹500 · Supima tee ₹800 · Embroidery patches ₹100 · Headband ₹89 · Gaming pad ₹200</p>
      <p class="note" style="margin-top:10px; color:var(--gold)">Make a reel or post and tag ${CONFIG.INSTA_TAG} → ${CONFIG.DISCOUNT} off the tee (tee only). Each month, the best tagged reel wins a free tee.</p>
    </div>`;
}
function renderLeaf(id){
  const L = STORY[id]; currentLeaf=id; onFork=false; hideVeil();
  STATE.attempts += 1;
  let newly=false;
  if(!STATE.found[id]){ STATE.found[id]={attempt:STATE.attempts}; newly=true; }
  const meta = kmeta(id);
  const st = meta.stage;
  const stageJustDone = newly && stageComplete(st);
  const prevC = STATE.crowns||{}; const nowC = computeCrowns();
  const earned = ["ascending","discerning","king"].filter(t=>nowC[t] && !prevC[t]);
  STATE.crowns = nowC; saveState(STATE);
  lastKind="story"; lastView=id;
  if(newly && !earned.length) ringGhanti();

  const ownedCls = L.own==="owned" ? "owned" : "";
  const ladder = OWN_RUNGS.map(r=>{ const on=r.key===L.own, owned=r.key==="owned";
    return `<div class="rung ${on?"on":""} ${owned&&on?"owned":""}"><span class="dot"></span>${r.label}</div>`; }).join("");
  const costPct = L.cost==="none"?16 : L.cost==="medium"?55 : 100;
  const trailHtml = trail.map((t,i)=>`<li class="${i===trail.length-1?"decisive":""}">"${t}"</li>`).join("");

  let doors = "";
  earned.forEach(t=>{ const c=CROWN_META[t];
    doors += `<p class="center crownban win">${c.glyph} ${c.title} — a crown earned ${c.glyph}</p><div class="center"><span class="cta teal" onclick="go('crown:${t}')">${c.glyph} See the crown →</span></div>`; });
  if(stageJustDone){ const sm=STAGE_META[st];
    doors += `<div class="center" style="margin-top:6px"><span class="cta" onclick="go('stage:${st}')">◆ The ${stageNodes(st).length} faces of ${sm.name} →</span></div>`; }

  app.innerHTML = topbar() + `
   <div class="fadein">
    <div class="leafcard">
      <div class="portrait ${ownedCls}">${meta.glyph}</div>
      <div class="vtitle">${L.title}</div>
      <p class="ending">${L.ending}</p>
      <div class="meters">
        <div class="mlabel">IS YOUR WORTH WITHDRAWABLE?</div>
        <div class="ladder">${ladder}</div>
        <div class="mlabel">WHAT DID THE PATH COST — YOU AND OTHERS?</div>
        <div class="costbar"><div class="costfill ${L.cost==="none"?"none":""}" style="width:${costPct}%"></div></div>
        <div class="costtext">${L.costText}</div>
      </div>
      <div class="why">
        <h4>WHY THIS SCORE</h4>
        <p>${L.why}</p>
        <div class="trail"><div class="th">THE PATH YOU CHOSE — the deciding word is lit</div><ol>${trailHtml}</ol></div>
      </div>
    </div>

    ${newly ? `<p class="center" style="color:var(--teal-bright)">✦ New Kavasha — ${foundCount()} of ${TOTAL} strands lit ✦</p>`
            : `<p class="center note">You have met this Kavasha before (first found on attempt ${STATE.found[id].attempt}).</p>`}
    ${doors}

    <div class="block">
      <h4>CHALLENGE THIS VERDICT</h4>
      <p class="note">Think the score is wrong? Make your case. It comes straight to the maker.</p>
      <textarea id="challenge" placeholder="Here is why I think this Kavasha's ownership is higher / lower than scored…"></textarea>
      <div style="margin-top:10px"><span class="cta ghost" onclick="sendChallenge()">Send challenge ✉</span></div>
    </div>

    <div class="center" style="margin-top:8px">
      <span class="cta teal" onclick="shareRun()">Share this path</span>
      <span class="cta" onclick="startRun()">Discover another</span>
      <span class="cta ghost" onclick="go('web')">The web ${foundCount()}/${TOTAL}</span>
    </div>
    ${productsBlock()}
   </div>`;
  window.scrollTo(0,0);
  if(earned.length){ ringConch(); celebrationBurst(); }
}

/* ---------------- stage comparison ---------------- */
function renderStageCompare(s){
  lastKind="story"; lastView="stage:"+s; onFork=false; hideVeil();
  const sm=STAGE_META[s]; const nodes=stageNodes(s);
  const rows = nodes.map(k=>{ const found=STATE.found[k.id];
    return `<div style="display:flex; gap:10px; padding:9px 0; border-bottom:1px solid var(--panel-edge)">
      <span style="font-size:22px; width:30px; text-align:center; ${found?'':'opacity:.3'}">${found?k.glyph:'?'}</span>
      <span>
        <span style="font-family:'Press Start 2P',monospace; font-size:8px; color:${found?STAGE_META[s].color:'var(--muted)'}; line-height:1.6">${found?k.nm:'UNDISCOVERED'}</span>
        ${found?`<br><span class="note" style="font-style:italic">${k.ess}</span>`:''}
      </span></div>`; }).join("");
  const done = stageComplete(s);
  app.innerHTML = topbar() + `
   <div class="fadein">
    <h2 class="scene">The ${nodes.length} Faces of ${sm.name}</h2>
    <p class="note" style="font-family:'Press Start 2P',monospace; font-size:8px; color:${sm.color}">${sm.sub.toUpperCase()}</p>
    <div style="margin:14px 0">${rows}</div>
    ${done ? `<div class="block" style="border-color:${sm.color}"><h4 style="color:${sm.color}">WHAT THEY SHARE</h4><p class="narr" style="font-size:17px">${STAGE_LESSON[s]}</p></div>`
           : `<p class="note center">Light every face of this height to read what they share.</p>`}
    <div class="center" style="margin-top:14px">
      <span class="cta" onclick="startRun()">Walk a path</span>
      <span class="cta ghost" onclick="go('web')">The web</span>
    </div>
   </div>`;
  window.scrollTo(0,0);
}

/* ---------------- crown ---------------- */
function renderCrown(t){
  lastKind="ambient"; lastView="crown:"+t; onFork=false; hideVeil(); audioForScreen();
  const c=CROWN_META[t];
  app.innerHTML = topbar() + `
   <div class="fadein center">
    <div class="hero" style="min-height:220px">
      ${cosmosHTML()}
      <div style="position:relative;z-index:2;font-size:60px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.6))">${c.glyph}</div>
      <div class="title" style="font-size:18px;margin-top:10px">${c.title}</div>
    </div>
    <p class="narr" style="margin-top:22px;text-align:left">${c.line}</p>
    ${t==="king" ? `<div class="webwrap">${buildWebSVG()}</div>` : ``}
    <div class="center" style="margin-top:10px">
      <span class="cta" onclick="startRun()">Walk a path</span>
      <span class="cta ghost" onclick="go('web')">Your web</span>
    </div>
   </div>`;
  window.scrollTo(0,0); celebrationBurst(); maybeSpider(0.5);
}

/* ---------------- the infinite web ---------------- */
const PHANTOMS = [
  [8,1.06],[52,1.02],[118,1.08],[168,1.0],[205,1.07],[262,1.03],[300,1.09],[340,1.01],
  [25,0.66],[72,0.5],[100,0.82],[142,0.36],[193,0.64],[248,0.5],[288,0.68],[322,0.5],[355,0.84],[128,0.5],[60,0.92],[215,0.9]
];
function buildWebSVG(){
  const C=200, MAX=176;
  const rad=a=>(a-90)*Math.PI/180;
  const pos=k=>{ const r=STAGE_R[k.stage]*MAX, a=rad(k.ang); return {x:C+Math.cos(a)*r, y:C+Math.sin(a)*r}; };
  const pt=(ang,rf)=>({x:C+Math.cos(rad(ang))*rf*MAX, y:C+Math.sin(rad(ang))*rf*MAX});
  let bg="";
  // stage rings
  [0.30,0.44,0.58,0.74,0.90].forEach(rf=>{ const r=rf*MAX; let pts="";
    for(let a=0;a<360;a+=24){ const ang=rad(a); pts+=`${(C+Math.cos(ang)*r).toFixed(1)},${(C+Math.sin(ang)*r).toFixed(1)} `; }
    bg+=`<polygon points="${pts.trim()}" fill="none" stroke="#4a2a1c" stroke-width="1" opacity="0.5"/>`; });
  // spokes, extended past the rim into the dark (the infinite)
  for(let a=0;a<360;a+=24){ const ang=rad(a);
    bg+=`<line x1="${C}" y1="${C}" x2="${(C+Math.cos(ang)*MAX*1.18).toFixed(1)}" y2="${(C+Math.sin(ang)*MAX*1.18).toFixed(1)}" stroke="#4a2a1c" stroke-width="1" opacity="0.32"/>`; }
  // phantom strands (never lit) linking phantom points — imply unmapped paths
  for(let i=0;i<PHANTOMS.length-1;i+=2){ const a=pt(PHANTOMS[i][0],PHANTOMS[i][1]), b=pt(PHANTOMS[i+1][0],PHANTOMS[i+1][1]);
    bg+=`<line x1="${a.x.toFixed(1)}" y1="${a.y.toFixed(1)}" x2="${b.x.toFixed(1)}" y2="${b.y.toFixed(1)}" stroke="#4a2a1c" stroke-width="0.8" opacity="0.26"/>`; }
  // discovery thread (gold) in order found
  const found = KAVASHAS.filter(k=>STATE.found[k.id]).sort((a,b)=>STATE.found[a.id].attempt-STATE.found[b.id].attempt);
  let thread="";
  if(found.length){ let d=`M ${C} ${C}`; found.forEach(k=>{ const p=pos(k); d+=` L ${p.x.toFixed(1)} ${p.y.toFixed(1)}`; });
    thread=`<path d="${d}" fill="none" stroke="#f3cf72" stroke-width="2" opacity="0.85" stroke-linejoin="round"/>`; }
  // center (the Source)
  let center=`<circle cx="${C}" cy="${C}" r="7" fill="#b8f0e8"/><circle cx="${C}" cy="${C}" r="13" fill="none" stroke="#b8f0e8" stroke-width="1" opacity="0.5"/>`;
  // phantom nodes (always dim, never lit)
  let phantoms="";
  PHANTOMS.forEach(([a,rf])=>{ const p=pt(a,rf); phantoms+=`<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="2" fill="#4a2a1c" opacity="0.55"/>`; });
  // the 22 nodes
  let nodes="";
  KAVASHAS.forEach(k=>{ const p=pos(k), f=STATE.found[k.id], col=STAGE_META[k.stage].color;
    if(f){ nodes+=`<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="7" fill="${col}"><title>${k.nm} — ${STAGE_META[k.stage].name}</title></circle><circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="12" fill="none" stroke="${col}" stroke-width="1" opacity="0.45"/>`; }
    else { nodes+=`<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.4" fill="#5a3a2c" opacity="0.85"><title>undiscovered — ${STAGE_META[k.stage].name}</title></circle>`; } });
  return `<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">${bg}${phantoms}${thread}${center}${nodes}</svg>`;
}

/* ---------------- web screen ---------------- */
function renderWeb(){
  lastKind="ambient"; lastView="web"; onFork=false; hideVeil(); audioForScreen();
  const crowns = computeCrowns();
  let crownRow = "";
  ["ascending","discerning","king"].forEach(t=>{ const c=CROWN_META[t]; const on=crowns[t];
    crownRow += `<span onclick="${on?`go('crown:${t}')`:''}" style="font-family:'Press Start 2P',monospace;font-size:7px;line-height:2;cursor:${on?'pointer':'default'};color:${on?'var(--gold-bright)':'var(--muted)'}">${on?c.glyph:'·'} ${c.title.replace('THE ','')}</span>`; });

  let stageBlocks = "";
  [1,2,3,4,5].forEach(s=>{ const sm=STAGE_META[s]; const nodes=stageNodes(s);
    const got=nodes.filter(k=>STATE.found[k.id]).length; const done=got===nodes.length;
    const names = nodes.map(k=>STATE.found[k.id]
      ? `<div style="font-family:'Press Start 2P',monospace;font-size:7.5px;line-height:1.9;color:${sm.color}">${k.glyph} ${k.nm}</div>`
      : `<div style="font-family:'Press Start 2P',monospace;font-size:7.5px;line-height:1.9;color:var(--muted)">· ? ? ?</div>`).join("");
    stageBlocks += `<div class="block" style="border-color:${done?sm.color:'var(--panel-edge)'}; ${done?'cursor:pointer':''}" ${done?`onclick="go('stage:${s}')"`:''}>
      <h4 style="color:${sm.color}; display:flex; justify-content:space-between">
        <span>STAGE ${s} · ${sm.name}${done?' ✓':''}</span><span>${got}/${nodes.length}</span></h4>
      ${names}
      ${done?`<p class="note" style="margin-top:8px">◆ Tap to read what these ${nodes.length} share</p>`:''}
    </div>`; });

  app.innerHTML = topbar() + `
   <div class="fadein">
    <h2 class="scene">The Web of Paths</h2>
    <p class="narr">Twenty-two Kavashas live in the web — and the web has more strands than any of them walk. <em>${foundCount()} of ${TOTAL} lit</em>, across ${STATE.attempts} ${STATE.attempts===1?"walk":"walks"}. The gold thread is the order <b>you</b> found them — no two are the same.</p>
    <div class="webwrap">${buildWebSVG()}</div>
    <div class="legend">
      <span><i style="background:${STAGE_META[1].color}"></i>ZERO</span><span><i style="background:${STAGE_META[2].color}"></i>FALSE</span>
      <span><i style="background:${STAGE_META[3].color}"></i>BORROWED</span><span><i style="background:${STAGE_META[4].color}"></i>OWNED·ALONE</span>
      <span><i style="background:${STAGE_META[5].color}"></i>OWNED·OTHERS</span>
    </div>
    <div class="center" style="margin:4px 0 14px">${crownRow}</div>
    ${stageBlocks}
    ${productsBlock()}
    <div class="block" style="border-color:var(--ember)"><h4>⚠ KEEP YOUR JOURNEY</h4>
      <p class="note">Your lit strands are saved on <b>this device only</b>. Clearing your browser data will lose them.</p></div>
    <div class="center" style="margin-top:14px">
      <span class="cta" onclick="startRun()">Walk a path</span>
      <span class="cta ghost" onclick="go('title')">Home</span>
    </div>
    <hr class="sep">
    <p class="credit">The ascent climbs Zero → Owned. Three crowns wait: touch every stage (Ascending), complete any one stage (Discerning), light them all (King). Yet even then the web runs on into the dark — the paths are without number, and no one maps the infinite.</p>
   </div>`;
  window.scrollTo(0,0); maybeSpider(0.4);
}

/* ---------------- actions ---------------- */
function sendChallenge(){
  const L=STORY[currentLeaf]; const ta=document.getElementById("challenge");
  const body=(ta&&ta.value.trim())||"";
  if(!body){ if(ta){ta.style.borderColor="var(--ember-bright)"; ta.focus();} return; }
  const subject=`Kavasha — verdict challenge: ${L.title}`;
  const full=`Kavasha reached: ${L.title}
Scored ownership: ${L.own}

My reasoning:
${body}

— sent from the Kavasha story-game`;
  window.location.href=`mailto:${CONFIG.OWNER_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(full)}`;
}
async function shareRun(){
  const L=STORY[currentLeaf];
  const msg=`I walked Kavasha's path and became "${L.title}" — ownership: ${L.own.toUpperCase()}. Which Kavasha are you? ${CONFIG.INSTA_TAG}`;
  const url=location.href;
  try{ if(navigator.share){ await navigator.share({title:"Kavasha", text:msg, url}); return; } }catch(e){ return; }
  try{ await navigator.clipboard.writeText(msg+"  "+url); alert("Copied — paste it anywhere to share."); }
  catch(e){ prompt("Copy this to share:", msg+"  "+url); }
}

/* ---------------- #meet — the order page on the Perspective site ---------------- */
const SIZES = ["XS","S","M","L","XL","XXL"];
/* Two tees (from your POD) + the small items. Colours are read from your product
   screenshots — adjust any names to match your provider's exact options. */
const PRODUCTS = [
  {id:"tee_oversized", sku:"UC22", label:"Oversized Classic Tee", desc:"100% cotton · oversized fit · UC22", tee:true, price:500,
   colours:["White","Black","Navy","Grey","Bottle Green","Royal Blue","Red","Maroon","Purple","Orange","Teal","Olive","Mustard","Baby Pink","Lavender","Coffee Brown","Mint","Sky Blue"]},
  {id:"tee_supima", sku:"UC23", label:"Supima Tee", desc:"Supima cotton · regular fit · UC23", tee:true, price:800,
   colours:["White","Black","Navy","Maroon","Lavender","Beige"]},
  {id:"patch", label:"Embroidery patch", price:100},
  {id:"headband", label:"Headband", price:89},
  {id:"gamingpad", label:"Gaming pad", price:200}
];
function decodeWeb(code){ if(!code||code[0]!=="1") return []; return code.slice(1).split("").map(c=>parseInt(c,36)).filter(i=>i>=0 && i<KAVASHAS.length); }
function webFromOrder(order){
  const C=200, MAX=176, rad=a=>(a-90)*Math.PI/180;
  const pos=k=>{ const r=STAGE_R[k.stage]*MAX, a=rad(k.ang); return {x:C+Math.cos(a)*r,y:C+Math.sin(a)*r}; };
  const pt=(ang,rf)=>({x:C+Math.cos(rad(ang))*rf*MAX,y:C+Math.sin(rad(ang))*rf*MAX});
  let bg="";
  [0.30,0.44,0.58,0.74,0.90].forEach(rf=>{ const r=rf*MAX; let pts=""; for(let a=0;a<360;a+=24){ const g=rad(a); pts+=`${(C+Math.cos(g)*r).toFixed(1)},${(C+Math.sin(g)*r).toFixed(1)} `; } bg+=`<polygon points="${pts.trim()}" fill="none" stroke="#4a2a1c" stroke-width="1" opacity="0.5"/>`; });
  for(let a=0;a<360;a+=24){ const g=rad(a); bg+=`<line x1="${C}" y1="${C}" x2="${(C+Math.cos(g)*MAX*1.18).toFixed(1)}" y2="${(C+Math.sin(g)*MAX*1.18).toFixed(1)}" stroke="#4a2a1c" stroke-width="1" opacity="0.32"/>`; }
  for(let i=0;i<PHANTOMS.length-1;i+=2){ const a=pt(PHANTOMS[i][0],PHANTOMS[i][1]),b=pt(PHANTOMS[i+1][0],PHANTOMS[i+1][1]); bg+=`<line x1="${a.x.toFixed(1)}" y1="${a.y.toFixed(1)}" x2="${b.x.toFixed(1)}" y2="${b.y.toFixed(1)}" stroke="#4a2a1c" stroke-width="0.8" opacity="0.26"/>`; }
  let thread=""; if(order.length){ let d=`M ${C} ${C}`; order.forEach(i=>{ const k=KAVASHAS[i]; if(k){ const p=pos(k); d+=` L ${p.x.toFixed(1)} ${p.y.toFixed(1)}`; } }); thread=`<path d="${d}" fill="none" stroke="#f3cf72" stroke-width="2" opacity="0.85" stroke-linejoin="round"/>`; }
  let center=`<circle cx="${C}" cy="${C}" r="7" fill="#b8f0e8"/><circle cx="${C}" cy="${C}" r="13" fill="none" stroke="#b8f0e8" stroke-width="1" opacity="0.5"/>`;
  let phantoms=""; PHANTOMS.forEach(([a,rf])=>{ const p=pt(a,rf); phantoms+=`<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="2" fill="#4a2a1c" opacity="0.55"/>`; });
  const lit={}; order.forEach(i=>lit[i]=true);
  let nodes=""; KAVASHAS.forEach((k,i)=>{ const p=pos(k), col=STAGE_META[k.stage].color;
    if(lit[i]){ nodes+=`<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="7" fill="${col}"/><circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="12" fill="none" stroke="${col}" stroke-width="1" opacity="0.45"/>`; }
    else { nodes+=`<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.4" fill="#5a3a2c" opacity="0.85"/>`; } });
  return `<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">${bg}${phantoms}${thread}${center}${nodes}</svg>`;
}
const RE_EMAIL=/^[^\s@]+@[^\s@]+\.[^\s@]+$/, RE_PHONE=/^[6-9]\d{9}$/;
function meetSel(id){ const e=document.getElementById(id); return e?(e.value||"").trim():""; }
function selProduct(){ return PRODUCTS.find(x=>x.id===meetSel("m-product")) || PRODUCTS[0]; }
function meetPrice(){ const p=selProduct(); const qty=Math.max(1,Math.min(10,parseInt(meetSel("m-qty")||"1",10)||1)); return {unit:p.price||0, qty, total:(p.price||0)*qty, prod:p.id, p}; }
function updateMeet(){
  const p=selProduct();
  const teeOpts=document.getElementById("m-tee-opts"); if(teeOpts) teeOpts.style.display = p.tee?"block":"none";
  if(p.tee){
    const d=document.getElementById("m-desc"); if(d) d.textContent=p.desc;
    const col=document.getElementById("m-colour");
    if(col){ const cur=col.value; col.innerHTML=(p.colours||[]).map(c=>`<option>${c}</option>`).join(""); if((p.colours||[]).indexOf(cur)>=0) col.value=cur; }
  }
  const pr=meetPrice();
  const el=document.getElementById("m-price"); if(el) el.textContent="₹"+pr.total+(pr.qty>1?`  (₹${pr.unit} × ${pr.qty})`:"");
  const pa=document.getElementById("m-pay-amt"); if(pa) pa.textContent="₹"+pr.total;
}
function meetErr(f,e,msg){ const fe=document.getElementById(f),ee=document.getElementById(e); if(!fe)return;
  if(msg){ fe.style.borderColor="var(--ember-bright)"; if(ee)ee.textContent=msg; } else { fe.style.borderColor="var(--panel-edge)"; if(ee)ee.textContent=""; } }
function validDetails(){
  const name=meetSel("m-name"), email=meetSel("m-email"), addr=meetSel("m-addr");
  const phone=meetSel("m-phone").replace(/[\s-]/g,"").replace(/^\+?91/,"");
  ["name","email","phone","addr"].forEach(k=>meetErr("m-"+k,"e-"+k,""));
  let ok=true;
  if(name.length<2){ meetErr("m-name","e-name","Please enter your full name."); ok=false; }
  if(!RE_EMAIL.test(email)){ meetErr("m-email","e-email","Enter a valid email address."); ok=false; }
  if(!RE_PHONE.test(phone)){ meetErr("m-phone","e-phone","Enter a valid 10-digit mobile number."); ok=false; }
  if(addr.length<12){ meetErr("m-addr","e-addr","Enter your full address, including pincode."); ok=false; }
  return ok;
}
function payNow(){
  if(!validDetails()){ window.scrollTo(0,0); return; }
  const pr=meetPrice(), pay=CONFIG.PAYMENT_URL||"";
  if(pay){ window.open(pay,"_blank","noopener"); alert("Please pay \u20b9"+pr.total+" on the Razorpay page.\n\nAfter paying, copy your Razorpay Payment ID and paste it below, then tap \u201CPlace order\u201D."); }
  else { alert("Payment link not set."); }
}
function placeOrder(code){
  if(!validDetails()){ window.scrollTo(0,0); return; }
  const txn=meetSel("m-txn");
  if(txn.length<4){ meetErr("m-txn","e-txn","Paste your Razorpay Payment ID (after paying)."); return; }
  meetErr("m-txn","e-txn","");
  const pr=meetPrice(), p=pr.p;
  const colour=p.tee?meetSel("m-colour"):"", size=p.tee?meetSel("m-size"):"";
  const payload={ product:p.label, sku:p.sku||"", fit:p.desc||"", colour, size, qty:pr.qty, unit_price:pr.unit, amount:pr.total, currency:"INR",
    transaction_id:txn, web_code:code||"(played, not sent)", web_link:location.href,
    name:meetSel("m-name"), email:meetSel("m-email"), phone:meetSel("m-phone").replace(/[\s-]/g,"").replace(/^\+?91/,""), address:meetSel("m-addr"), placed_at:new Date().toISOString() };
  function done(){ alert("Thank you 🙏 Your order is placed with Payment ID "+txn+". We'll verify the payment and confirm by email / WhatsApp."); }
  if(CONFIG.FORM_ENDPOINT){ fetch(CONFIG.FORM_ENDPOINT,{method:"POST",headers:{"Content-Type":"application/json",Accept:"application/json"},body:JSON.stringify(payload)}).then(done).catch(done); }
  else { console.log("ORDER:",payload); done(); }
}
function toGame(){ location.hash=""; }
function renderMeet(code){
  onFork=false; hideVeil();
  const order = decodeWeb(code||"");
  const hasWeb = order.length>0;
  const prodOpts = PRODUCTS.map(p=>`<option value="${p.id}">${p.label} — ₹${p.price}</option>`).join("");
  const colOpts = (PRODUCTS[0].colours||[]).map(c=>`<option>${c}</option>`).join("");
  const szOpts = SIZES.map(s=>`<option${s==="M"?" selected":""}>${s}</option>`).join("");
  app.innerHTML = `
   <div class="topbar"><span class="brand" onclick="toGame()">◄ KAVASHA</span><span class="lifelabel">PERSPECTIVE</span><span class="count" onclick="toGame()">PLAY ►</span></div>
   <div class="fadein">
    <h2 class="scene">Wear Your Web</h2>
    ${hasWeb
      ? `<p class="narr">This is the web you walked — lit in the order you found them. It becomes your piece: the same web, your own thread, no two alike.</p><div class="webwrap">${webFromOrder(order)}</div>`
      : `<p class="narr">Play Kavasha first to weave your web — then send it here, and wear it.</p><div class="center" style="margin:10px 0 18px"><span class="cta" onclick="toGame()">Play Kavasha →</span></div>`}

    <div class="block" style="border-style:solid;border-color:var(--gold)">
      <h4>CHOOSE YOUR PIECE</h4>
      <label class="mlab">Item</label>
      <select id="m-product" onchange="updateMeet()">${prodOpts}</select>
      <div id="m-tee-opts">
        <p class="note" id="m-desc" style="margin:8px 0 4px;color:var(--sand-dim)"></p>
        <label class="mlab">Colour</label><select id="m-colour">${colOpts}</select>
        <label class="mlab">Size</label><select id="m-size">${szOpts}</select>
      </div>
      <label class="mlab">Quantity</label>
      <input id="m-qty" type="number" min="1" max="10" value="1" onchange="updateMeet()" oninput="updateMeet()" />

      <h4 style="margin-top:18px">YOUR DETAILS</h4>
      <label class="mlab">Full name</label><input id="m-name" autocomplete="name"><span class="err" id="e-name"></span>
      <label class="mlab">Email</label><input id="m-email" type="email" inputmode="email" autocomplete="email"><span class="err" id="e-email"></span>
      <label class="mlab">Phone / WhatsApp</label><input id="m-phone" type="tel" inputmode="numeric" autocomplete="tel" placeholder="10-digit mobile"><span class="err" id="e-phone"></span>
      <label class="mlab">Full shipping address (with pincode)</label><textarea id="m-addr" rows="3" autocomplete="street-address"></textarea><span class="err" id="e-addr"></span>

      <h4 style="margin-top:18px">PAYMENT</h4>
      <p class="mprice">Total: <span id="m-price">₹500</span></p>
      <div><span class="cta" onclick="payNow()">Pay <span id="m-pay-amt">₹500</span> on Razorpay →</span></div>
      <label class="mlab" style="margin-top:14px">Razorpay Payment / Transaction ID</label>
      <input id="m-txn" placeholder="paste after paying"><span class="err" id="e-txn"></span>
      <div style="margin-top:4px"><span class="cta teal" onclick="placeOrder('${(code||"").replace(/[^0-9a-z]/g,'')}')">Place order →</span></div>
      <p class="note" style="margin-top:10px">Pay first on Razorpay, then paste your Payment ID and place the order — this confirms your payment to us. Tag ${CONFIG.INSTA_TAG} for ${CONFIG.DISCOUNT} off the tee.</p>
    </div>

    <div class="center" style="margin-top:14px"><span class="cta ghost" onclick="toGame()">← Back to Kavasha</span><a class="cta ghost" href="${CONFIG.HOME_URL}">⌂ PERSPECTIVE home</a></div>
    <p class="credit"><a href="${CONFIG.HOME_URL}" style="color:var(--sand-dim)">PERSPECTIVE</a> — an audit for the mind. Order queries: ${CONFIG.OWNER_EMAIL}</p>
   </div>`;
  updateMeet(); window.scrollTo(0,0);
}

/* ---------------- router ---------------- */
function go(where){
  if(where==="title") return renderTitle();
  if(where==="web")   return renderWeb();
  if(where.indexOf("stage:")===0) return renderStageCompare(+where.slice(6));
  if(where.indexOf("crown:")===0) return renderCrown(where.slice(6));
  if(STORY[where]){ const n=STORY[where]; if(n.type==="fork") return renderFork(where); if(n.type==="leaf") return renderLeaf(where); }
  renderTitle();
}
function routeTarget(){
  const h=(location.hash||"").replace(/^#/,"");
  if(h.indexOf("meet")===0){ const i=h.indexOf("="); return {meet:true, code:i>=0?h.slice(i+1):""}; }
  try{ const p=new URLSearchParams(location.search); if(p.has("web")) return {meet:true, code:p.get("web")}; }catch(e){}
  return {meet:false};
}
function boot(){ const t=routeTarget(); if(t.meet) renderMeet(t.code||""); else renderTitle(); }
window.addEventListener("hashchange", boot);
/* boot() is called by Reborn */
