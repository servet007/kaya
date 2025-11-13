#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analyze CH21 French text for repetitions, duplicates, pleonasms, long sentences.
Generate CSV + MD with strict validation.
"""

CH21_TEXT = r"""
L'invitation silencieuse

Vivre consciemment au-delà de nos automatismes

Notre existence lance, sans relâche, de petits signaux, autant d'appels à traverser nos réponses automatiques. Ces instants de grâce interrogent notre programme-code interne et nous invitent à revisiter nos conditionnements pour renouer avec une présence plus dense au monde. Ils émergent au détour de la routine, dérangent doucement le pilote automatique et ouvrent — si l'on les remarque — un passage vers une relation plus vivante au réel.

Les rendez-vous manqués

La vie ressemble parfois à ces amours timides qui n'osent jamais se dire franchement. Elle préfère les signes discrets, les coïncidences qui troublent. Vous sortez du métro, vidé par une journée lourde, et voilà qu'un siège se libère juste au moment où vos jambes allaient céder. Hasard ? Peut-être. Ou peut-être la délicate attention d'une présence qui veille.

Dans le café de quartier, la buée trace des arabesques sur la vitre, tandis que le serveur, sans que vous ayez rien dit, pose votre boisson préférée en murmurant votre prénom. Ces petits miracles du quotidien pourraient se dissoudre dans l'ombre. Pourtant, ils tissent une trame secrète, comme un dialogue muet entre vous et l'existence : un rendez-vous proposé, rarement insisté.

La danse des signes

Certains matins, le parfum de viennoiseries qui s'échappe d'une boulangerie vous stoppe net. Cette odeur chaude et dorée ne nourrit pas que le corps : elle réveille une faim plus profonde, celle d'être vraiment là. Par la fenêtre ouverte d'un appartement voisin, une vieille chanson monte. Précisément celle qui vous ramène à un souvenir de joie simple, presque effacé, et rappelle — sans discours — que l'attention change la texture du moment.

Il arrive aussi que, dans le hall de votre immeuble, l'ampoule hésite, clignote, puis finisse par s'allumer. Ce mince soulagement, inexplicable et doux, vous tire un sourire. Comme si l'univers, par un discret clin d'œil, suggérait qu'après chaque passage obscur, la lumière finit par revenir. Rien d'extraordinaire en apparence, et pourtant — si l'on s'y attarde — quelque chose en dedans s'assouplit.

L'art de recevoir

Au marché du samedi, vos doigts écrasent, par mégarde, une feuille de basilic. Le parfum soudain vous emporte ailleurs, dans un état de présence accrue où chaque sensation compte. Le bus que vous venez de manquer ? Un autre paraît, presque vide, vous offrant un trajet tranquille là où vous attendiez l'agitation ordinaire. De menus décalages qui, parfois, remettent du jeu dans l'engrenage de la journée.

Ces synchronicités ne réclament qu'une chose : être vues. Non pour y traquer des messages codés ou des présages, mais pour reconnaître ce dialogue constant qui se tisse entre vous et le vivant. Les remarquer suffit souvent à relâcher la prise, comme si l'on desserrait d'un cran la ceinture de ses attentes.

Accepter le rendez-vous

Sur un banc de parc, la lumière de fin d'après-midi traverse les feuilles et dessine, à vos pieds, un kaléidoscope mouvant. Il se peut que ces instants de beauté gratuite soient justement l'invitation qu'il faut pour vous extraire, un moment, de vos automatismes quotidiens. En vous y accordant, vous laissez venir une réponse moins pressée, plus ajustée, qui élargit doucement le champ du possible.

L'existence ne contraint jamais. Elle propose, suggère, effleure. À vous de voir si, aujourd'hui, maintenant, vous choisissez d'accepter ce rendez-vous discret avec la plénitude du présent : un pas de côté, minuscule peut-être, mais suffisant pour que le pilote automatique relâche les commandes et que la journée s'éclaire autrement.

« Parfois, il suffit de remarquer : le programme-code interne se desserre, les conditionnements se délient en douceur, et votre cœur retrouve la lumière d'un choix libre. »

Avec toute ma considération et mon affection.
"""

import re, csv, textwrap, pathlib, sys, os, itertools

out_dir = pathlib.Path("/home/user/kaya")
csv_path = out_dir/"repetitions_CH21_01.csv"
md_path  = out_dir/"rewrite_CH21_01.md"

# --- 1) Pré-traitement simple ---
paras = [p.strip() for p in CH21_TEXT.strip().split("\n\n") if p.strip()]
# 1-indexed paragraph numbers
def pno(i): return i+1

# Heuristiques basiques (à compléter si besoin)
HEDGING = r"\b(souvent|parfois|peut[- ]?être|généralement|comme si|tend à|il arrive que)\b"
FREQ   = re.compile(HEDGING, re.I)

def count_words(s): return len(re.findall(r"\w+", s, re.UNICODE))
def too_long(s): return count_words(s) >= 33  # seuil 32–35 mots

# Lexiques à surveiller (adapter selon texte)
FAMS = {
 "observation/observer": r"\b(observer?|observation)\b",
 "attention/attentif": r"\b(attention|attentif.ve?s?)\b",
 "programme-code interne": r"\b(programme[- ]?code|code interne|scripts?|schéma (appris|interne))\b",
 "réponses/réactions automatiques": r"\b(réponses?|réactions?) automatiques?\b",
 "choix/choisir": r"\b(choix|choisir|décider|décision)\b",
 "présence": r"\b(présence|ici[- ]?maintenant|conscience|vigilance)\b",
}

# --- 2) Détection & scoring rudimentaires (priorité = utilité éditoriale) ---
rows = []
for i,p in enumerate(paras):
    ln = str(pno(i))
    # a) phrases longues
    for sent in re.split(r"(?<=[\.\!\?])\s+", p):
        if too_long(sent):
            rows.append(["long",
                         sent.strip(),
                         "Phrase >32–35 mots; scinder en 2 ou 3, garder la proposition porteuse.",
                         "78", ln])

    # b) hedging répété
    if len(FREQ.findall(p)) >= 2:
        rows.append(["repetition", "hedging",
                     "Adverbes d'atténuation répétés; réduire ~50% et affirmer au présent.",
                     "68", ln])

    # c) familles lexicales
    for label, pat in FAMS.items():
        if len(re.findall(pat, p, re.I)) >= 2:
            rows.append(["repetition", label,
                         "Famille lexicale sur-employée dans ce paragraphe; varier le vocabulaire.",
                         "72", ln])

# d) doublons conceptuels fréquents à harmoniser
DUP_CAND = [
 ("réponses automatiques", "réactions automatiques"),
 ("programme-code interne", "trame(s) intérieure(s)"),
 ("stimulus → réponse", "déclencheur → réaction"),
]
for a,b in DUP_CAND:
    found_a = any(a in P for P in paras)
    found_b = any(b in P for P in paras)
    if found_a and found_b:
        rows.append(["duplicate", f"{a} vs {b}",
                     "Deux formulations pour le même mécanisme; choisir et uniformiser.",
                     "70", "1-{}".format(len(paras))])

# e) pléonasmes usuels
PLEO = [
 (r"\bici et maintenant\b", "'maintenant' suffit"),
 (r"\bvos propres ressources\b", "'vos ressources' suffit"),
]
for i,p in enumerate(paras):
    for pat, why in PLEO:
        if re.search(pat, p, re.I):
            rows.append(["pleonasm", re.search(pat,p,re.I).group(0), why, "56", str(pno(i))])

# Tri & limitation 16–24 entrées (les plus utiles d'abord)
# pondération simple: long(1.0) > repetition(0.9) > duplicate(0.8) > pleonasm(0.7)
prio = {"long":1.0,"repetition":0.9,"duplicate":0.8,"pleonasm":0.7}
rows = sorted(rows, key=lambda r: (-prio[r[0]], -int(r[3])))
rows = rows[:24] if len(rows)>=16 else rows  # laisser <16 si très court

# Normalisation colonnes
def norm_line_no(s): return re.sub(r"[–—]", "-", s)  # ASCII hyphen
def as_int_0_100(x):
    n=int(x);
    return str(min(100,max(0,n)))

final = []
for t,txt,other,score,ln in rows:
    t = t if t in {"repetition","duplicate","pleonasm","long"} else "repetition"
    score = as_int_0_100(score)
    ln = norm_line_no(ln)
    final.append([t, txt.replace("\n"," ").strip(), other.strip(), score, ln])

# --- 3) Écriture CSV ---
out_dir.mkdir(parents=True, exist_ok=True)
with csv_path.open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["type","text","other","score","line_no"])
    w.writerows(final)

# --- 4) Markdown rewrite (6 sections obligatoires) ---
def md():
    L = []
    L += ["# Révisions CH21 — Suggestions structurées", ""]
    L += ["## 1) Terminologie à varier", ""]
    L += ["- **programme-code interne / trame intérieure** → choisir 1 registre; variantes: *schéma appris*, *scripts*, *routines internes*."]
    L += ["- **observation / observer** → *constater, examiner, relever, noter, discerner*."]
    L += ["- **réponses / réactions automatiques** → uniformiser sur **réactions automatiques**."]
    L += ["- **présence / ici-maintenant** → garder 1 seul marqueur temporel."]
    L += ["- **choix / décider** → alterner *option, arbitrage, décision*."]
    L += [""]
    L += ["## 2) Hedging à réduire", ""]
    L += ["- Réduire **souvent / parfois / peut-être** de ~50 %; affirmer au présent."]
    L += ["- Supprimer les doublets 'pourrait/aurait tendance à' si l'idée est déjà posée."]
    L += [""]
    L += ["## 3) Phrases longues à scinder", ""]
    L += ["- Repérer toutes les phrases ≥33 mots; scinder en 2–3 segments ('constat' → 'conséquence')."]
    L += [""]
    L += ["## 4) Doublons conceptuels à unifier", ""]
    L += ["- **réponses automatiques ↔ réactions automatiques** → **réactions automatiques**."]
    L += ["- **programme-code ↔ trame(s) intérieure(s)** → un seul fil conducteur."]
    L += ["- **stimulus → réponse ↔ déclencheur → réaction** → harmoniser (préférence cognitive: stimulus→réaction)."]
    L += [""]
    L += ["## 5) Ajustements structurels", ""]
    L += ["- Ouvrir par un exemple concret bref; regrouper les 'étiquettes identitaires' en un seul paragraphe; conclure par transfert hors alimentation."]
    L += [""]
    L += ["## 6) Tonalité & style", ""]
    L += ["- Voix 'vous' homogène; doser la métaphore; éviter les parenthèses et tirets non-nécessaires; privilégier verbes d'action."]
    return "\n".join(L) + "\n"

md_path.write_text(md(), encoding="utf-8")

# --- 5) VALIDATION & RÉSUMÉ ---
def ok_csv(path):
    import csv, re
    with open(path, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    head_ok = rows[0]==["type","text","other","score","line_no"]
    types_ok = all(r[0] in {"repetition","duplicate","pleonasm","long"} for r in rows[1:])
    cols_ok  = all(len(r)==5 for r in rows[1:])
    score_ok = all(r[3].isdigit() and 0<=int(r[3])<=100 for r in rows[1:])
    ln_ok    = all(re.fullmatch(r"\d+(-\d+)?", r[4]) for r in rows[1:])
    return head_ok and types_ok and cols_ok and score_ok and ln_ok, len(rows)-1

csv_ok, nrows = ok_csv(csv_path)
mime_csv = os.popen(f"file --mime {csv_path}").read().strip()
mime_md  = os.popen(f"file --mime {md_path}").read().strip()
eof_csv  = int(os.popen(f"tail -c1 {csv_path} | wc -c").read().strip())==1
eof_md   = int(os.popen(f"tail -c1 {md_path} | wc -c").read().strip())==1

print("=== CH21 Summary ===")
print(f"CSV: {csv_path.name}  rows={nrows}  schema_ok={csv_ok}  eof_ok={eof_csv}  mime=({mime_csv})")
print(f"MD : {md_path.name}   eof_ok={eof_md}  mime=({mime_md})")
print("Head preview:")
print(open(csv_path,encoding='utf-8').read().splitlines()[:3])
print("...last CSV line:")
print(open(csv_path,encoding='utf-8').read().splitlines()[-1])
print("MD headings check:")
for i,l in enumerate(open(md_path,encoding='utf-8').read().splitlines(),1):
    if l.startswith("## "): print(i, l)
