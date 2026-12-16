# ch2 ep001 script: दसवीं के बाद लड़कियाँ स्कूल में रहती हैं?

Channel: ch2 (नाप-जोख, India in data). Language: Hindi (hi-IN). Shape: claim check. Level: states, not districts. Written 16 Dec 2026 from `factpack.md` only.

**Length: 1283 Hindi words, about 9:10 at 140 words a minute (23 beats).** Revised by the Fact Checker, 16 Dec 2026 (see review.md). Real length comes from the Sarvam clips.

## How to read the tags

- `[n]` = numbered claim n in factpack.md.
- `[A1]`...`[B2]` = the dataset table in factpack.md (publisher, year, stated limitation). Used only for definitions and limitations, not for new figures.
- `[S]` = the factpack section "What the sources do not tell us".
- `[H1]`, `[H2]`, `[H3]` = the factpack hypotheses. Every explanation is called a परिकल्पना (hypothesis) in the narration.
- `[परखा जा रहा दावा]` = the claim under test, stated as a claim, not as fact.
- Nothing from the factpack "could not verify" list is used: no reason is given for Bihar's or Jharkhand's dropout fall; Odisha and Tripura girls' GER are not shown; no NFHS figures.

## Two rules for this episode

1. The girls' Class 11-12 enrolment figure (about 61 for India; about 40 Bihar, 42 Nagaland, 45 Meghalaya) is our own derived estimate. Each time it is spoken it is called हमारी गणना / अनुमान, सरकारी आँकड़ा नहीं; each frame that shows it carries the same label.
2. The income link (rho 0.67) is spoken as सह-संबंध, कारण नहीं and as a परिकल्पना; nothing in the script says or implies that income causes girls to stay in school.

## Numbers in the narration

voice.md says Sarvam's handling of years, rupee amounts, lakh figures and decimals in Hindi through `enable_preprocessing` is **not verified**, and Sarvam's best practice is Indic words in native script and `।` at Hindi sentence ends. So every number in narration.txt is written out in Hindi words (दो हज़ार चौबीस-पच्चीस, नौ दशमलव छह प्रतिशत, एक लाख उनचास हज़ार पाँच सौ पंद्रह रुपये), which reads the same with preprocessing on or off and leaves no decimal point for the sentence splitter. UDISE+ is written यू-डाइस प्लस and GER जी ई आर so they are not read as words. The only Latin text is "Sarvam AI" (a brand name; Latin script per Sarvam's guidance). On screen, figures stay in Western digits (theme.json).

## Production holds before lock

- **UPLOAD BLOCKER: the spreadsheet link promised in the outro must be live before upload** (description still has a placeholder).
- A4 year label: **resolved 16 Dec 2026** by the Fact Checker. RSUQ_536_en.pdf's first table carries two year blocks, 2022-23 and 2023-24 (that is the "2023-24" the fetch tool saw); the continuation table is headed 2024-25 and holds India 78.7 / 58.4 and every other value used here. Details in review.md.
- Spot-checks: one or more rows of every table (RSUQ 538, 3723, 536, RBI Table 1, RBI Table 9) were checked against the source pages on 16 Dec 2026; all matched. LSUQ 5964 was not refetched (it is the cross-check table; analysis.py section 0 shows 0 mismatches).

---


## Format slot 0:00: हुक: सवाल और वह एक चार्ट


### [0:00–0:17] `hook` (title, 40 शब्द, ~17.1 s)

*Stage note: Everyday moment and the question; promise of what will be proved. No numbers in the first sentences.*

दसवीं का आख़िरी पेपर देकर एक लड़की स्कूल से निकलती है। क्या वह ग्यारहवीं में लौटेगी? माना जाता है कि ड्रॉपआउट कम है, तो लड़कियाँ स्कूल में टिकी हैं। [परखा जा रहा दावा] बिहार के सरकारी आँकड़े दिखाते हैं कि यह आधी कहानी है। [5]


### [0:17–0:38] `hook-chart` (chart, 49 शब्द, ~21.0 s)

*Stage note: The one chart. Planned visual: grouped bars per State/UT (girls' dropout and girls' GER, Class 9-10, 2024-25), sorted by GER, Odisha and Tripura left out. Renderer has single-series bars only, so this version shows GER for four rows with dropout in the sub line.*

दो हज़ार चौबीस-पच्चीस में बिहार में नौवीं-दसवीं की लड़कियों का ड्रॉपआउट छह दशमलव आठ प्रतिशत था, देश के नौ दशमलव छह प्रतिशत से कम। [5][1] पर उनका नामांकन अनुपात चौवन दशमलव आठ था, छत्तीस राज्यों और केंद्र शासित प्रदेशों में सबसे कम। [5] ये दोनों बातें एक साथ कैसे सच हैं?


## Format slot 0:30: आँकड़े कहाँ से, किस साल के, क्या नहीं बताते


### [0:38–0:58] `sources` (flow, 47 शब्द, ~20.1 s)

*Stage note: Where the numbers come from; the pipeline we actually ran.*

आँकड़े शिक्षा मंत्रालय की यू-डाइस प्लस प्रणाली के हैं, जो संसद में दिए गए उत्तरों की राज्यवार तालिकाओं में छपे, दो हज़ार बाईस-तेईस से दो हज़ार चौबीस-पच्चीस तक। [A1-A4] नौवीं से बारहवीं का नामांकन, और राज्यों की प्रति व्यक्ति आय, रिज़र्व बैंक की राज्य सांख्यिकी पुस्तिका से है। [B1][B2]


### [0:58–1:20] `definitions` (title, 51 शब्द, ~21.9 s)

*Stage note: Two terms defined. Ink background is allowed for method and limits (theme.json).*

दो शब्द। ड्रॉपआउट रेट बताता है कि स्कूल में दर्ज बच्चों में से कितने पढ़ाई छोड़ गए। [A2] नामांकन अनुपात, यानी जी ई आर, बताता है कि उस उम्र की आबादी के मुक़ाबले कितने बच्चे दर्ज हैं। यह आबादी के अनुमान पर टिका है, और सौ से ऊपर भी जा सकता है। [A1]


### [1:20–1:44] `limits` (title, 56 शब्द, ~24.0 s)

*Stage note: Three limitations on one title card. Ink background (limits section). Last sentence is an open loop back to the hook.*

और तीन सीमाएँ। ये आँकड़े राज्यों के हैं। ज़िलेवार तालिकाएँ हम पढ़ नहीं पाए, और राज्य का औसत ज़िलों का फ़र्क़ छिपा लेता है। [S] ड्रॉपआउट रेट सिर्फ़ दाख़िल बच्चों को गिनता है। [A2] और इन आँकड़ों में यह नहीं है कि किसी लड़की ने स्कूल क्यों छोड़ा। [S] इन्हें ध्यान में रखकर, अब बिहार की पहेली खोलते हैं।


## Format slot 1:30: विश्लेषण, क़दम 1: पूरे देश की तस्वीर


### [1:44–2:03] `national-trend` (chart, 46 शब्द, ~19.7 s)

*Stage note: Line chart of girls' Class 9-10 dropout, India, three years; boys' 2024-25 point in the note.*

अब विश्लेषण, तीन क़दमों में। पहला क़दम, पूरे देश की तस्वीर। नौवीं-दसवीं में लड़कियों का ड्रॉपआउट दो हज़ार बाईस-तेईस में पंद्रह दशमलव चार प्रतिशत था, और दो हज़ार चौबीस-पच्चीस तक घटकर नौ दशमलव छह रह गया। [2] उसी साल लड़कों का ड्रॉपआउट तेरह दशमलव तीन प्रतिशत था। [1]


### [2:03–2:12] `boys-girls` (chart, 21 शब्द, ~9.0 s)

*Stage note: Boys vs girls dropout. Planned visual: dumbbell, one row per State/UT. Here: three pairs; vermilion on Lakshadweep girls (the one exception).*

छत्तीस में से पैंतीस राज्यों और केंद्र शासित प्रदेशों में लड़कियाँ लड़कों से कम स्कूल छोड़ती हैं। अपवाद सिर्फ़ लक्षद्वीप है। [3]


### [2:12–2:27] `pivot` (title, 35 शब्द, ~15.0 s)

*Stage note: The turn: the claim needs a second number. Light title card.*

यहाँ तक कहानी अच्छी है। पर क्या कम ड्रॉपआउट का मतलब है कि लड़कियाँ स्कूल में हैं? [परखा जा रहा दावा] इसके लिए दूसरी संख्या चाहिए, नामांकन। देश में नौवीं-दसवीं में लड़कियों का नामांकन अनुपात अस्सी दशमलव दो है। [4]


## Format slot 1:30 (cont.): क़दम 2, राज्यों की तुलना


### [2:27–3:02] `rank-test` (title, 80 शब्द, ~34.3 s)

*Stage note: Hypothesis 1 (H3 in the fact pack) tested. Planned visual: scatter of 36 States/UTs, dropout vs GER. Renderer has no scatter, so a title card carries the result (kinetic avoided per brand.md).*

दूसरा क़दम, राज्यों की तुलना, और पहली परिकल्पना: कम ड्रॉपआउट वाले राज्यों में नामांकन ऊँचा होगा। [H3] हमने छत्तीस राज्यों और केंद्र शासित प्रदेशों को दोनों पैमानों पर क्रम में रखकर, स्पीयरमैन रैंक सह-संबंध निकाला: माइनस शून्य दशमलव एक सात। [7] यह माप माइनस एक से एक तक जाता है, और शून्य के पास का मतलब है लगभग कोई रिश्ता नहीं। [7] यह इतना कमज़ोर है कि इसे संयोग से अलग नहीं किया जा सकता। यानी ड्रॉपआउट देखकर नामांकन का अंदाज़ा नहीं लगता। [7]


### [3:02–3:20] `bihar-up` (chart, 42 शब्द, ~18.0 s)

*Stage note: Bihar and UP: low dropout, lowest enrolment. Dropout bars here (the hook chart already showed GER).*

बिहार और उत्तर प्रदेश इसे साफ़ दिखाते हैं। उत्तर प्रदेश में लड़कियों का ड्रॉपआउट पाँच दशमलव एक प्रतिशत है, और नामांकन चौंसठ दशमलव तीन, जो देश में दूसरा सबसे कम है। [6] बिहार की तरह, ड्रॉपआउट औसत से कम, और नामांकन सबसे नीचे। [1][5][6]


### [3:20–3:51] `change-over-time` (chart, 74 शब्द, ~31.7 s)

*Stage note: Hypothesis 2 (H2) tested: dropout change vs GER change. Bars: Bihar and Jharkhand girls' GER 2022-23 vs 2024-25; the correlation result moves to the next card. No explanation of why dropout fell (could-not-verify list).*

अब दूसरी परिकल्पना: ड्रॉपआउट में बड़ी गिरावट का मतलब है, ज़्यादा लड़कियाँ स्कूल में। [H2] दो हज़ार बाईस-तेईस से दो हज़ार चौबीस-पच्चीस के बीच बिहार में लड़कियों का ड्रॉपआउट अट्ठाईस दशमलव आठ से छह दशमलव आठ प्रतिशत पर आया, पर नामांकन सड़सठ दशमलव नौ से घटकर चौवन दशमलव आठ रह गया। [19] झारखंड में ड्रॉपआउट पच्चीस दशमलव पाँच से दो दशमलव चार प्रतिशत पर आया, और नामांकन तिरसठ दशमलव तीन से बढ़कर पचहत्तर दशमलव आठ हुआ। [19]


### [3:51–4:06] `change-test` (title, 34 शब्द, ~14.6 s)

*Stage note: Result of H2 on its own card, so the 46 s scene is split in two. Planned visual (Video Engineer): scatter of changes, Bihar (-22.0, -13.1) and Jharkhand (-23.1, +12.5) labelled, caption rho = -0.12 (own calculation).*

सभी राज्यों में इन दोनों बदलावों का सह-संबंध माइनस शून्य दशमलव एक दो है, यानी लगभग कोई रिश्ता नहीं। [18] ड्रॉपआउट इतना क्यों गिरा, यह ये आँकड़े नहीं बताते, और हम इसका अंदाज़ा नहीं लगाएँगे। [S]


## Format slot 1:30 (cont.): क़दम 3, दसवीं के बाद


### [4:06–4:37] `after-class-10` (chart, 72 शब्द, ~30.9 s)

*Stage note: All students, Class 9-10 vs 11-12. Planned visual: slope chart, all States/UTs grey; India, West Bengal, Meghalaya, Kerala highlighted. A4 year label checked by the Fact Checker on 16 Dec 2026: these values sit under the "2024-25" heading of RSUQ_536_en.pdf (see review.md).*

तीसरा क़दम, दसवीं के बाद। लड़कियों का ग्यारहवीं-बारहवीं का राज्यवार आँकड़ा हमें अलग से प्रकाशित नहीं मिला, [S] इसलिए पहले सभी छात्रों को देखते हैं। देश में नौवीं-दसवीं का नामांकन अनुपात अठहत्तर दशमलव सात है, और ग्यारहवीं-बारहवीं का अट्ठावन दशमलव चार, यानी बीस अंक से ज़्यादा की गिरावट। [8] पश्चिम बंगाल में यह निन्यानवे दशमलव चार से इक्यावन दशमलव पाँच पर आता है, और मेघालय में छियासी दशमलव दो से उनतालीस दशमलव सात पर। [9]


### [4:37–4:55] `girls-9-12` (chart, 42 शब्द, ~18.0 s)

*Stage note: Girls vs boys, Class 9-12 combined (RBI table).*

रिज़र्व बैंक की पुस्तिका नौवीं से बारहवीं, चारों कक्षाओं का एक साथ नामांकन अनुपात देती है। [B1] इसमें लड़कियाँ सत्तर दशमलव पाँच पर हैं, और लड़के छियासठ दशमलव आठ पर। [10] छत्तीस में से चौंतीस राज्यों और केंद्र शासित प्रदेशों में लड़कियाँ आगे हैं। [11]


### [4:55–5:22] `method-estimate` (flow, 63 शब्द, ~27.0 s)

*Stage note: Method box. Every frame showing the derived figure carries the label 'हमारी गणना / अनुमान, सरकारी आँकड़ा नहीं'. Ink background (method section).*

अब हमारा अपना हिसाब। सभी छात्रों के आँकड़ों में, नौवीं से बारहवीं का प्रकाशित अनुपात, सैंतीस की सैंतीस पंक्तियों में, नौवीं-दसवीं और ग्यारहवीं-बारहवीं के औसत से एक अंक के भीतर मिलता है। [12] यही नियम लड़कियों पर लगाएँ, तो ग्यारहवीं-बारहवीं में उनका अनुपात लगभग इकसठ बैठता है। [13] ध्यान रहे, यह सरकारी आँकड़ा नहीं है। यह प्रकाशित आँकड़ों से हमारी अपनी गणना है, एक अनुमान। [13]


### [5:22–5:38] `estimate-lowest` (chart, 38 शब्द, ~16.3 s)

*Stage note: Lowest derived estimates. Heading, sub and footer all say estimate / our calculation. Odisha and Tripura excluded from the estimate.*

इसी गणना से सबसे नीचे बिहार है, लगभग चालीस, और फिर नागालैंड, लगभग बयालीस। [14] ये भी हमारे अनुमान हैं, सरकारी आँकड़े नहीं। [14] यानी बड़ी गिरावट दसवीं के बाद आती है, और नौवीं-दसवीं का ड्रॉपआउट रेट उसे नहीं दिखाता। [8][A2]


## Format slot 5:30: दो राज्य आमने-सामने, परिकल्पना दूसरे स्रोत पर परखी गई


### [5:38–6:09] `side-by-side` (flow, 71 शब्द, ~30.4 s)

*Stage note: Bihar vs West Bengal (states, not districts: district tables not captured). Planned visual: two-column card with claim 20 and 15 figures.*

अब दो राज्य आमने-सामने: बिहार और पश्चिम बंगाल। पश्चिम बंगाल में लड़कियों का ड्रॉपआउट सोलह दशमलव सात प्रतिशत है, बिहार से कहीं ज़्यादा। [20] पर वहाँ नौवीं-दसवीं में नामांकन अनुपात एक सौ चार दशमलव आठ है, और नौवीं से बारहवीं में अस्सी दशमलव छह। बिहार में ये चौवन दशमलव आठ और सैंतालीस दशमलव छह हैं। [20] यानी ज़्यादा ड्रॉपआउट वाले राज्य में, उम्र की आबादी के अनुपात में, कहीं ज़्यादा लड़कियाँ दर्ज हैं। [20][A1]


### [6:09–6:45] `income` (chart, 84 शब्द, ~36.0 s)

*Stage note: Hypothesis 3 (H1) introduced, tested against the second dataset (RBI/NSO state accounts). Bars show per capita NSDP; India bar is per capita NNI and labelled so.*

क्या यह फ़र्क़ किसी दूसरे आँकड़े के साथ चलता है? यहाँ तीसरी परिकल्पना है, निष्कर्ष नहीं: जिन राज्यों की औसत आय ज़्यादा है, वहाँ ज़्यादा लड़कियाँ बारहवीं तक स्कूल में दर्ज रहती हैं। [H1] इसे हमने एक अलग स्रोत पर परखा: रिज़र्व बैंक की पुस्तिका में राज्य की प्रति व्यक्ति आय, जो राष्ट्रीय सांख्यिकी कार्यालय के आँकड़ों से है। [B2] दो हज़ार तेईस-चौबीस में यह बिहार में साठ हज़ार एक सौ अस्सी रुपये थी, और पश्चिम बंगाल में एक लाख उनचास हज़ार पाँच सौ पंद्रह रुपये। [15]


### [6:45–7:21] `income-test` (title, 86 शब्द, ~36.9 s)

*Stage note: Result of H1: rho 0.67. Correlation, not cause, said in narration and printed on screen. Title card now (kinetic avoided per brand.md); planned visual: scatter of 33 points (x = per capita NSDP 2023-24, y = girls' GER 9-12, 2024-25), caption 'rho = 0.67; correlation, not cause'.*

तैंतीस राज्यों और केंद्र शासित प्रदेशों में, इस आय और लड़कियों के नौवीं से बारहवीं के नामांकन का रैंक सह-संबंध शून्य दशमलव छह सात है। ऊँची आय वाले राज्यों में यह नामांकन आम तौर पर ऊँचा मिलता है। [16] पर यह सह-संबंध है, कारण नहीं। इससे यह साबित नहीं होता कि आय की वजह से लड़कियाँ स्कूल में रहती हैं। यह अब भी एक परिकल्पना है। [16][H1] यह आय राज्य का औसत है, छात्राओं के परिवारों की नहीं, और स्कूल वाले साल से एक साल पहले की है। [B2]


### [7:21–7:53] `income-exceptions` (chart, 73 शब्द, ~31.3 s)

*Stage note: Where income does not fit. Vermilion on Sikkim (highest income of the 33).*

और यह मेल हर जगह नहीं बैठता। सिक्किम की प्रति व्यक्ति आय इन राज्यों में सबसे ज़्यादा है, पर वहाँ लड़कियों का नौवीं से बारहवीं का नामांकन तिरसठ दशमलव सात है, और गुजरात में इकसठ दशमलव चार। [17] हिमाचल प्रदेश, छियानवे दशमलव पाँच पर, अपनी आय के क्रम से उम्मीद से बेहतर है। [17] यानी आय के साथ एक मेल दिखता है, पर यह कारण नहीं बताता, और हर राज्य पर लागू भी नहीं होता। [16][17][H1]


## Format slot 7:30: जवाब बदल सकता है अगर..., सार, स्प्रेडशीट, एआई-आवाज़ की सूचना


### [7:53–8:28] `answer` (title, 83 शब्द, ~35.6 s)

*Stage note: The verdict on the claim, and the payoff of the hook question (how both Bihar facts are true). The after-Class-10 fall is split into the published all-student figure and our girls' estimate, labelled as such.*

तो दावे का जवाब: कम ड्रॉपआउट रेट का मतलब यह नहीं कि लड़कियाँ स्कूल में टिक रही हैं। ड्रॉपआउट रेट सिर्फ़ दाख़िल लड़कियों को गिनता है, इसीलिए बिहार में कम ड्रॉपआउट और सबसे कम नामांकन, दोनों एक साथ सच हो सकते हैं। [A2][5] राज्यों में इन दोनों संख्याओं का लगभग कोई रिश्ता नहीं मिला, [7] बिहार में ड्रॉपआउट के साथ नामांकन भी घटा, [19] और बड़ी गिरावट दसवीं के बाद आती है: सभी छात्रों के सरकारी आँकड़ों में, [8] और हमारे अनुमान के मुताबिक़ लड़कियों में भी। [13]


### [8:28–8:51] `would-change` (title, 52 शब्द, ~22.3 s)

*Stage note: What would change the answer. Ink background (limits).*

यह जवाब किन बातों से बदल सकता है? अगर ज़िलेवार आँकड़े कोई और तस्वीर दिखाएँ। अगर ग्यारहवीं-बारहवीं में लड़कियों का सरकारी आँकड़ा प्रकाशित हो, और हमारे अनुमान से अलग निकले। या अगर पता चले कि ड्रॉपआउट रेट गिनने का तरीक़ा इन सालों में बदला है। यह आख़िरी बात हम जाँच नहीं पाए। [S]


### [8:51–9:10] `outro` (title, 44 शब्द, ~18.9 s)

*Stage note: Sources pointer, sheet link, AI-voice line.*

सारी तालिकाएँ, हमारी पायथन स्क्रिप्ट और स्प्रेडशीट का लिंक डिस्क्रिप्शन में है, ताकि आप हर संख्या ख़ुद दोबारा निकाल सकें। स्रोतों की पूरी सूची भी वहीं है। और एक बात: यह नैरेशन एक एआई आवाज़ में है, जिसे Sarvam AI से बनाया गया है।


---

Total: 1283 words, about 9:10.
