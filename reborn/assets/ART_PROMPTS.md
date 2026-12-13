# Kavasha Reborn — paintings for each fork moment

Every fork in the game is a different moment, but today many share a painting
(`throne` covers 7 scenes, `river` 8, `free` 6, `rage` 5). One painting per
moment makes each fork land. Generate them in the same style as the existing art, then:

1. Save each as `reborn/assets/source-art/<node>.jpg`, using the **node name** in bold below
   (e.g. `b_strike.jpg`). Portrait 9:16, around 1100×2000.
2. `cd reborn/build && python3 encode_art.py && python3 build.py`

A painting named after its node replaces the shared one automatically. No code edits are needed.

**Style line for every prompt** (paste before each):
> Indian graphic-novel illustration, ink outlines with painterly colour, warm desert palette of ember red,
> ochre and gold with deep maroon shadows, cinematic lighting, vertical 9:16, no text, ancient Vedic India
> (Sarasvatī river era), the protagonist Kavaṣa is a lean young outcast with dark unruly hair in a torn
> ochre dhoti (older and bearded in later-life scenes).

## Highest value (these currently share a painting with 3–8 other scenes)

| node | moment | prompt |
|---|---|---|
| **b_strike** | THE RETURN IN FORCE | Years later, Kavaṣa, now a hardened leader, rides at the head of a storm of warriors across the desert toward the seers' fire circle; dust and torches, banners against a blood-red sky. |
| **f_win** | THE SEAT IS YOURS | The seers who cast him out kneel in the sand before the sacred fire; Kavaṣa stands over them, the fire now his, his shadow falling across their bowed heads. |
| **b_vengeful** | THE WHEEL | Kavaṣa on a throne beside the fire, turning away a ragged maid's son at the circle's edge; behind him his own men watch his seat with narrowed, calculating eyes. |
| **b_merciful** | THE TEST YOU DID NOT CHOOSE | Kavaṣa, stripped of his crown, set back in the open desert as a stronger clan's banners fill the horizon; he reaches inward for calm and it is visibly cracking, like dry earth. |
| **b_tyrant** | WON BY FORCE | A clan of cast-out men stands triumphant over kneeling seers; torches, raised fists, an echo of the cruelty they once suffered; in the crowd, ambitious faces already counting the seat. |
| **f_unite** | THE GATHERING | In a vast desert at dusk, dozens of thirsting cast-out men rise to their feet as Kavaṣa walks toward them; for the first time he is not alone. |
| **b_coll** | THE LONG ROAD | A long column of Kavashas and allied spearmen crossing dunes; at the rear, two of his own men whisper with a seer's messenger, coins changing hands. |
| **rk_lenders** | THE LENDERS | The allied clans who lent him spears turn on Kavaṣa, weapons raised; he stands empty-handed between them and the distant glint of the river not yet reached. |
| **b_hunters** | THE DYING HUNTERS | The Sarasvatī follows Kavaṣa into the desert, green rising at his feet; far behind, the seers who came hunting him collapse in the dry sand with no water following them. |
| **f_return** | THE SEARCH THAT NEVER ENDS | Inside a lamp-lit hall, Kavashas and Brahmins sit together worshipping an image of the one they could neither keep nor kill; outside, a hooded figure walks away into the dunes. |
| **f_awe** | THE SAGES COME | The seers approach in awe across sand turned green, the river curving around the kneeling Kavaṣa; they come not to cast him out but to bow. |

## The roads not yet painted on their own

| node | moment | prompt |
|---|---|---|
| **f_resist** | THE REFUSAL | Close on the young Kavaṣa's face at the fire's edge, jaw set, eyes burning; the refusal rising in him before he can name it; the seers' backs blurred behind. |
| **b_fight** | THE RAISED STAFFS | Kavaṣa shouting truth into the seers' faces as they raise their wooden staffs over him; fire light, flying embers, his eyes locked on theirs. |
| **b_flight** | THE RECOGNITION | Years later, at a crowded village gathering, Kavaṣa in a borrowed shawl; across the crowd an old face from the seers' circle narrows his eyes, almost remembering. |
| **f_source** | THE THIRST | Kavaṣa turns away from the seers toward the forbidden river; his mouth dry, the water moving indifferently in the low sun. |
| **b_straight** | THE VISION | Kavaṣa kneeling alone in agony of thirst, eyes closed, the hymn to the Waters (Apām Napāt) rising in him as golden light; the Sarasvatī bursting her banks and rushing toward him. |
| **b_bypass** | THE CRACK | An older Kavaṣa seated in serene meditation; behind the calm face, a thin crack of red light opens across his chest — the buried wound surfacing. |
| **f_accept** | THE LOWERED EYES | Kavaṣa lowering his gaze at the edge of the circle; the sages not looking at him; the verdict settling on his shoulders like falling dust. |
| **b_fawn** | THE PRICE OF THE SEAT | Kavaṣa, now a servant seated just inside the circle, is ordered to turn away a begging outcast boy; the seers watch to see what he will do. |
| **b_freeze** | THE YEARS AFTER | An aged, resigned Kavaṣa at the edge of the seers' circle; a newly cast-out boy looks up at him and asks why he never fought. |
| **b_humbled** | THE RUBBLE | Defeated, nameless, Kavaṣa crawls back into the same desert; broken spears and ash of his lost army behind him. |
| **rk_freeze** | THE BOY | An old Kavaṣa rising too late to stand between the circle and the boy; the boy already being driven out into the dunes. |
| **rk_fawn** | THE SEAT, RENOUNCED | Kavaṣa cast out a second time, standing in the sand he once crawled from, lighter now, the empty seat behind him. |
| **rk_fight** | THE LAST BREATH, TURNED | Under the raised staffs, Kavaṣa's face turning away from the seers toward an inner light; the curse dissolving into a hymn. |
| **rk_flight** | THE NAME, SPOKEN | Kavaṣa standing in the gathering, hand on his chest, speaking his mother's name aloud; the crowd recoiling from him. |
| **rk_bypass** | THE WOUND, FELT | Kavaṣa no longer serene, weeping openly, the old wound felt at last; around him the first threads of light beginning to rise. |

The verdict endings (22) currently reuse the fork paintings. They can also get their own: name the file after
the verdict id (e.g. `hunters.jpg`, `coll_home.jpg`; the ids are in `build/story.json`).
