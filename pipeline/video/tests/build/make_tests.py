"""Builds the four 15-second channel test storyboards (tests/chN/storyboard.json) and their
dry-run narration clips. Data comes from the channels' own ep001 files; nothing is typed in by hand
except the IRCTC and RFC figures quoted from the fact packs / raw output."""
import csv, json, os, subprocess, sys
V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # .../video
REPO = os.path.dirname(os.path.dirname(V))                                          # repository root
ENG = os.path.join(REPO, 'pipeline', 'voice')                                       # tts_sarvam.py
CH = os.environ.get('STUDIO_CHANNELS') or os.path.join(REPO, 'channels')
T = os.path.join(V, 'tests')

def rows(path):
    with open(path, encoding='utf-8') as f: return list(csv.DictReader(f))
HI = {'Bihar': 'बिहार', 'Uttar Pradesh': 'उत्तर प्रदेश', 'West Bengal': 'प. बंगाल', 'Meghalaya': 'मेघालय', 'India': 'भारत', 'Kerala': 'केरल',
      'Lakshadweep': 'लक्षद्वीप', 'Jharkhand': 'झारखंड', 'Rajasthan': 'राजस्थान', 'Assam': 'असम', 'Karnataka': 'कर्नाटक', 'Mizoram': 'मिज़ोरम',
      'Tamil Nadu': 'तमिलनाडु', 'Gujarat': 'गुजरात', 'Punjab': 'पंजाब', 'Madhya Pradesh': 'मध्य प्रदेश', 'Odisha': 'ओडिशा', 'Haryana': 'हरियाणा',
      'Maharashtra': 'महाराष्ट्र', 'Chandigarh': 'चंडीगढ़', 'Sikkim': 'सिक्किम', 'Himachal Pradesh': 'हिमाचल प्रदेश'}

def tts(ch, name, text, lang, voice):
    d = os.path.join(T, ch, 'audio'); os.makedirs(d, exist_ok=True)
    src = os.path.join(d, name + '.txt')
    open(src, 'w', encoding='utf-8').write(text + '\n')
    subprocess.run([sys.executable, os.path.join(ENG, 'tts_sarvam.py'), src, lang, voice, '--dry-run', '--group', 'sentence', '--out', os.path.join(d, name)], check=True, stdout=subprocess.DEVNULL)
    return 'audio/' + name + '.wav'

def save(ch, sb):
    os.makedirs(os.path.join(T, ch), exist_ok=True)
    json.dump(sb, open(os.path.join(T, ch, 'storyboard.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- ch1: the ledger ----------------
save('ch1', {
 'meta': {'slug': 'ch1-test', 'channel': 'ch1', 'lang': 'hi', 'series': 'पन्ना नंबर', 'burnCaptions': True},
 'scenes': [
  {'id': 'ledger', 'type': 'ledger', 'audio': tts('ch1', 'ledger', 'एक ई-टिकट का हिसाब, लाइन दर लाइन। मुनाफ़ा तेईस रुपये सत्तावन पैसे।', 'hi-IN', 'anand_hi_documentary'),
   'minDuration': 4.6, 'heading': 'एक ई-टिकट का हिसाब, *2023-24*', 'unit': '₹ प्रति टिकट · हमारा हिसाब',
   'rows': [{'label': 'कमाई', 'page': 'पृ. 111', 'value': 28.60, 'at': 's0'}, {'label': 'ख़र्च (कमाई − मुनाफ़ा)', 'value': 5.03, 'kind': 'less', 'at': 's0+1.2'},
            {'label': 'सेगमेंट मुनाफ़ा', 'page': 'पृ. 111', 'value': 23.57, 'kind': 'total', 'at': 's1'}], 'decimals': 2,
   'marginNote': {'text': 'प्रति टिकट आँकड़े रिपोर्ट में नहीं छपे: हमारी गणना', 'at': 's1'},
   'stamp': {'text': 'स्रोत: वार्षिक रिपोर्ट 2023-24, पृ. 111', 'at': 's1+0.6'},
   'source': 'IRCTC वार्षिक रिपोर्ट 2023-24, पृ. 111 और 24-25 · ₹1,295.31 करोड़ ÷ 4,529.83 लाख टिकट'},
  {'id': 'citation', 'type': 'citation', 'bg': 'ink', 'duration': 3.3, 'doc': 'वार्षिक रिपोर्ट 2023-24', 'page': 'पृ. 106',
   'lines': ['Risk factors (re-typeset):', '“Any policy modification or unfavourable Ministry of', 'Railways choice could have a detrimental effect', 'on IRCTC\'s earnings”'], 'underline': [2]},
  {'id': 'compare', 'type': 'compare', 'duration': 2.9, 'heading': 'इंटरनेट टिकटिंग: *दो साल*', 'columns': ['2022-23', '2023-24'],
   'rows': [{'label': 'सेगमेंट कमाई, ₹ करोड़', 'note': 'पृ. 111', 'values': [1198.03, 1295.31], 'decimals': 2, 'hi': 1},
            {'label': 'ऑनलाइन टिकट, लाख', 'note': 'पृ. 24-25', 'values': ['नहीं मिला', 4529.83], 'decimals': 2}],
   'marginNote': 'FY23 टिकट संख्या नहीं मिली', 'source': 'IRCTC वार्षिक रिपोर्ट 2023-24'},
  {'id': 'chart', 'type': 'chart', 'chart': 'bar', 'duration': 2.6, 'heading': 'हर ₹100 कमाई पर *सेगमेंट नतीजा*', 'sub': '2025-26, रुपये · हमारा हिसाब: नतीजा ÷ कमाई',
   'data': [{'label': 'कैटरिंग', 'value': 10.4}, {'label': 'इंटरनेट टिकटिंग', 'value': 82.6}], 'decimals': 1, 'highlight': 1,
   'stamp': {'text': 'NSE फ़ाइलिंग, 26 मई 2026', 'at': 1.6, 'x': 300, 'y': 470}, 'source': 'IRCTC नतीजे, NSE फ़ाइलिंग 26 मई 2026 · हमारा हिसाब'}]})

# ---------------- ch2: the survey sheet ----------------
g = {r['state']: r for r in rows(os.path.join(CH, 'ch2/episodes/ep001/data/udise_girls_secondary_ger_dropout.csv'))}
drop = {r['state']: r for r in rows(os.path.join(CH, 'ch2/episodes/ep001/data/udise_dropout_secondary_by_sex_2024_25.csv'))}
ger = {r['state']: r for r in rows(os.path.join(CH, 'ch2/episodes/ep001/data/udise_ger_all_students_sec_hs.csv'))}
rbi = {r['state']: r for r in rows(os.path.join(CH, 'ch2/episodes/ep001/data/rbi_udise_ger_nep_secondary_9to12_by_sex_2024_25.csv'))}
name = lambda s: HI.get(s, s)
pts = [{'label': name(s), 'x': float(r['dropout_sec_girls_2024_25']), 'y': float(r['ger_sec_girls_2024_25'])}
       for s, r in g.items() if s not in ('India', 'Odisha', 'Tripura') and r['ger_sec_girls_2024_25'] and r['dropout_sec_girls_2024_25']]
db_states = ['Lakshadweep', 'West Bengal', 'Bihar', 'Uttar Pradesh', 'Assam', 'Karnataka', 'Gujarat', 'Kerala', 'India']
dumb = [{'label': name(s), 'a': float(drop[s]['dropout_sec_girls_2024_25']), 'b': float(drop[s]['dropout_sec_boys_2024_25'])} for s in db_states if s in drop]
slope = [{'label': name(s), 'a': float(r['ger_sec_all_2024_25']), 'b': float(r['ger_hs_all_2024_25'])} for s, r in ger.items() if r['ger_sec_all_2024_25'] and r['ger_hs_all_2024_25']]
gb_states = ['Bihar', 'Uttar Pradesh', 'Rajasthan', 'Kerala', 'Himachal Pradesh', 'West Bengal']
gb = [{'label': name(s), 'values': [float(rbi[s]['ger_9to12_girls_2024_25']), float(rbi[s]['ger_9to12_boys_2024_25'])]} for s in gb_states if s in rbi]
save('ch2', {
 'meta': {'slug': 'ch2-test', 'channel': 'ch2', 'lang': 'hi', 'series': 'नाप-जोख', 'burnCaptions': True},
 'scenes': [
  {'id': 'scatter', 'type': 'scatter', 'audio': tts('ch2', 'scatter', 'कम ड्रॉपआउट, फिर भी नामांकन कम। बिहार सबसे नीचे।', 'hi-IN', 'roopa_hi_narration'), 'minDuration': 4.2,
   'heading': 'ड्रॉपआउट बनाम *नामांकन*', 'sub': 'लड़कियाँ, कक्षा 9-10, 34 राज्य/UT', 'year': '2024-25',
   'x': {'label': 'ड्रॉपआउट %', 'min': 0}, 'y': {'label': 'नामांकन (GER)'}, 'points': pts, 'highlight': ['बिहार', 'उत्तर प्रदेश'],
   'caption': 'ρ = −0.17 · हमारी गणना', 'source': 'शिक्षा मंत्रालय, UDISE+ (राज्यसभा प्रश्न 538 का अनुलग्नक) · ओडिशा, त्रिपुरा नहीं'},
  {'id': 'dumbbell', 'type': 'dumbbell', 'duration': 3.4, 'heading': 'लड़कियाँ *कम छोड़ती हैं*', 'year': '2024-25', 'series': ['लड़कियाँ', 'लड़के'], 'unit': '%',
   'rows': dumb, 'sort': 'b', 'highlight': ['लक्षद्वीप', 'प. बंगाल'], 'decimals': 1, 'source': 'शिक्षा मंत्रालय, UDISE+ (राज्यसभा प्रश्न 3723) · ड्रॉपआउट, कक्षा 9-10'},
  {'id': 'slope', 'type': 'slope', 'duration': 3.4, 'heading': 'दसवीं के बाद *गिरावट*', 'year': '2024-25', 'columns': ['कक्षा 9-10', 'कक्षा 11-12'],
   'rows': slope, 'highlight': ['भारत', 'प. बंगाल', 'मेघालय'], 'decimals': 1, 'note': 'सभी छात्र, लड़के-लड़कियाँ अलग नहीं',
   'source': 'शिक्षा मंत्रालय, UDISE+ (राज्यसभा प्रश्न 536) · नामांकन अनुपात (GER)'},
  {'id': 'groupedbar', 'type': 'groupedbar', 'duration': 3.0, 'heading': 'कक्षा 9-12: *लड़कियाँ आगे*', 'year': '2024-25', 'series': [{'name': 'लड़कियाँ'}, {'name': 'लड़के'}],
   'rows': gb, 'highlight': ['राजस्थान', 'उत्तर प्रदेश'], 'decimals': 1, 'source': 'RBI, Handbook of Statistics on Indian States, तालिका 1 (UDISE+ 2024-25)'}]})

# ---------------- ch3: the answer sheet ----------------
save('ch3', {
 'meta': {'slug': 'ch3-test', 'channel': 'ch3', 'lang': 'hi', 'series': 'Class 10 Maths · Trigonometry', 'burnCaptions': True},
 'scenes': [
  {'id': 'refcard', 'type': 'refcard', 'duration': 3.0, 'paper': 'CBSE Sample Question Paper 2024-25', 'subject': 'Maths Standard (041)', 'q': 'Q29 · Section C · 3 marks',
   'text': 'If cos θ + sin θ = 1, then prove that cos θ − sin θ = ±1', 'link': 'cbseacademic.nic.in/web_material/SQP/ClassX_2024_25/MathsStandard-SQP.pdf', 'source': 'fact pack claim 7'},
  {'id': 'answersheet', 'type': 'answersheet', 'audio': tts('ch3', 'working', 'पहले दोनों squares जोड़ो। फिर value रखो। Marking scheme में तीन entries हैं।', 'hi-IN', 'tanya_hi_narration'),
   'minDuration': 5.6, 'heading': 'Working, *line by line*', 'ref': 'SQP 2024-25 · Q29',
   'lines': [{'text': '(cos θ + sin θ)² + (cos θ − sin θ)² = 2', 'at': 's0'}, {'text': '1² + (cos θ − sin θ)² = 2      [value रखी]', 'at': 's1'},
             {'text': 'cos θ − sin θ = ±1      Hence proved.', 'at': 's1+1.0'}],
   'ms_strip': {'label': 'Marking scheme में printed entries (इसी order में)', 'entries': ['1½', '1', '½'], 'sum': '= 3', 'note': 'कौन सी entry किस line के सामने: verified नहीं', 'at': 's2'},
   'kalam_note': {'text': 'θ = 0° → +1,  θ = 90° → −1', 'at': 's1+1.6'}, 'source': 'Our solution, checked in code (E1) · CBSE MS 2024-25 Q29'},
  {'id': 'slips', 'type': 'slips', 'duration': 3.1, 'heading': 'जो पूछा, *वही पूरा*', 'left': {'label': 'यहाँ रुक गया', 'lines': ['(cos θ − sin θ)² = 1']},
   'right': {'label': 'पूरा', 'lines': ['(cos θ − sin θ)² = 1', 'cos θ − sin θ = ±1']}, 'reveal': {'right_tick': 1.9},
   'illustration_note': 'Our own illustration, not a real answer.', 'source': 'claim 7 (question wording)'},
  {'id': 'quote', 'type': 'quote', 'duration': 2.5, 'heading': '1 · MCQ', 'quote': 'SECTION: A (Solution of MCQs of 1 Mark each, *no part marks*)',
   'quote_source': 'CBSE Marking Scheme 2026-27, Maths Standard (claim 10)', 'fix': {'text': 'Fix: answer निकालकर option दोबारा मिलाओ', 'at': 1.5}}]})

# ---------------- ch4: the lab notebook ----------------
raw = open(os.path.join(CH, 'ch4/episodes/ep001/experiment/output/raw_output.txt'), encoding='utf-8').read().splitlines()
sec = [l for l in raw if 'RFC 4226 Section 5.4' in l or ('[MATCH]' in l and ('offset' in l or '4 bytes' in l or '6-digit' in l))][:4]
hm = '3df7f498dc194bc7e9b0de2547ba046256f99038'   # node_crosscheck.txt
cells = [hm[i:i + 2] for i in range(0, 40, 2)]
save('ch4', {
 'meta': {'slug': 'ch4-test', 'channel': 'ch4', 'lang': 'en', 'series': 'Raw Output', 'burnCaptions': True},
 'scenes': [
  {'id': 'terminal', 'type': 'terminal', 'audio': tts('ch4', 'terminal', 'We run our code against the RFC example. Every value matches.', 'en-IN', 'girish_en_documentary'), 'minDuration': 4.6,
   'heading': 'RFC 4226 example: *all matched*', 'title': 'experiment/output/raw_output.txt', 'cps': 40,
   'lines': [{'text': '$ python3 run_experiment.py', 'at': 0.3}] + [{'text': l} for l in sec], 'highlight': [3, 4],
   'source': 'Raw output, verbatim: experiment/output/raw_output.txt, section 4'},
  {'id': 'clause', 'type': 'clause', 'duration': 3.2, 'ref': 'RFC 6238 §3', 'title': 'R1 and R2',
   'quote': 'The prover and verifier MUST know or be able to derive the *current Unix time*, and MUST either share the *same secret* or the knowledge of a secret transformation.',
   'source': 'IETF RFC 6238 (2011), Section 3, p.3 · typeset by us', 'result': {'text': 'Our run, no network: code 198885 = Node crypto = PyOTP', 'ok': True, 'at': 2.2}},
  {'id': 'bitgrid', 'type': 'bitgrid', 'duration': 3.3, 'heading': 'Dynamic truncation → *198885*', 'rows': 2, 'cols': 10, 'labels': cells,
   'regions': [{'label': 'last byte 0x38 → offset 8', 'cells': [[1, 9]], 'at': 1.2}, {'label': 'bytes 8–11: e9 b0 de 25', 'cells': [[0, 8, 0, 9], [1, 0, 1, 1]], 'at': 2.2}],
   'source': 'HMAC-SHA1 from node_crosscheck.txt · RFC 4226 §5.3'},
  {'id': 'measure', 'type': 'measure', 'bg': 'paper', 'duration': 2.9, 'heading': 'Our window: *current step + one back*',
   'axis': {'min': 0, 'max': 60, 'step': 10, 'unit': ' s', 'label': 'seconds after the code was made (made at step boundary + 25 s)'},
   'spec': {'from': 0, 'to': 34, 'label': 'accepted (up to 34 s)'},
   'readings': [{'label': 'checked', 'value': 34, 'ok': True, 'at': 1.4}, {'label': 'checked', 'value': 35, 'ok': False, 'at': 1.8}],
   'source': 'raw_output.txt section 9 · our validator only, not any real service'}]})
print('ok')
