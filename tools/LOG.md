## 2026-12-24 modelis v7 ir tvarkos peržiūra
- Modelis atkurtas: tools/model3.py (mokymas iš hist/g 2016–2025, ridge OLS, 11 požymių, 12 tikrinimo taškų), tools/redo.py (prognozės → patarimai, kortų planas, koeficientai, rinkos).
- Istorinis testas po 14 turo (MAE): 2023/24 2,54, 2024/25 2,63, 2025/26 2,92 (senasis model2: 2,52 / 2,63 / 2,80).
- Šio sezono testas, rungtynės kai žaidė: 17 t. 6,58 (senas 6,61), 18 t. 6,25 (6,22), 19 t. 6,13 (6,15). Namų/varžovo daugikliai 12–19 t.: 6,415 → 6,376.
- Komandos daugiklis 1,0561 palikta: 10–19 t. MAE 31,29 su 1,0561, 31,45 su 1,081.
- Neįtraukta: amžius, komandos draugų poveikis, poilsis (nėra duomenų arba nepatikrinta).
- Tvarkos peržiūra: SECT_DROP index.html (15 skilčių paslėpta), SECT_RENAME.
## 2026-12-25 tarp 19 ir 20 turo
- 3 mainai (tools/tr20.py), kreditai = BN, traumų ataskaita 12.24 (tools/inj_1224.txt, inj_tr.py vertimas), model3: BN būsena be ataskaitos įrašo naudojama per p.inj.
- 6c: naujų požymių nebandyta (nėra naujų sužaistų rungtynių, testas būtų tas pats kaip vakar).
## 2026-12-25 kreditų vertė mainuose
- tools/credits.py: rinkos k = 0,413 kr. už 1 FPTS·turą (viršutinis kvartilis, 36 įsigijimai nuo 8 t., mediana 0,111). Kreditų vertė = godus iki 3 laisvųjų agentų pirkinių pagerinimas su tiek kreditų. Mainų ev: pl (žaidėjai) + cr (kreditai) FPTS per turą.
- 20 t. mainai: Klitorius +1,5 / Rasnorkes +3,2 (žaidėjai −1,5, kreditai +4,6); Streakis −1,1 / Klitorius +1,5; Rejectų Gauja +4,1 / Rasnorkes −3,3 (528 kr. vertė 0, nes jau turėjo pakankamai).
- normalize(): a_pays < 0 mainuose pusės sukeistos (3 mainai), kad kortelėse nebūtų „+ −200 kreditų“.
- 12-25 12:04: mainai Bombardajev↔Rejectų Gauja (Mirotic, Wright IV ↔ Klintman, Horton-Tucker + 81 kr.); credits.py vertina mainus nuo vėliausių atgal (grandinės).
## 2026-12-25 II
- Tikimybė žaisti (Uncertain/Doubtful) pagal praleistų turų seriją: 1 t. 0,47, 2 t. 0,29, 3 t. 0,20, 4-5 t. 0,21, 6-9 t. 0,11, 10+ 0,10, niekada nežaidęs 0,08 (5345 atvejai). Uncertain, žaidęs paskutinį turą: 0,6. Grįžimo langas iš teksto turi pirmenybę.
- tools/inj_snap.py: injuries.snap kiekvieno atnaujinimo metu (vėlesniam kalibravimui).
- Minučių perskirstymas (model3.redistribute): MAE 6,431 -> 6,411 (12-19 t., žinomas žaidimas); rr0/p 6,376 -> 6,372.
- Komandos daugiklis atskirai: atmesta (31,46 prieš 31,47).
- Kortų vertė odds: cardplan max(rows.tc), max(rows.bb) kiekvienai komandai (odds.cardv).
- backtest3 (12-19 t., lygos žaidėjai, nežaidus 0): MAE 7,36, vidurkio 8,20, nuokrypis -0,96.
## 2026-12-25 III: koeficientų kalibravimas
- KLAIDA ankstesniuose testuose: istoriniai turai buvo prognozuojami su šiandienos traumomis, o žaidėjai atrinkti pagal dabartinį savininką. model3.project(cut=...) dabar šiandienos traumų nenaudoja (vietoj jų praleistų turų serija). tools/calib.py savininką ima pagal p.own.
- Švarus backtest3 (10-19 t., tuo metu komandose, nežaidus 0): MAE 7,45, vidurkio 8,25, nuokrypis -0,43 (n 1265).
- Žaidėjų daugiklis komandose (x1,08): nuokrypis -1,10 -> -0,12, MAE 7,134 -> 7,162. Atmesta.
- Klubo pakeitimas: +1,72 (se 1,10), n 29 nuo 2010 m. Atmesta.
- Komandos daugiklis atskirai (švariai): 31,08-31,74 prieš 31,61. Neįdiegta, pertikrinti po ~25 t.
- Išsibarstymas: vieno turo SD 36 (paskelbtos linijos), 40 (modelis); kelių turų kaita 18-27 FPTS/turą. redo.py: SDE 34, SDP 18, SD 38,5. Vietų po 19 t. log-tikėtinumas -2,26 (SDP 0) -> -1,89 (SDP 18).
- odds.teams.opp/opp5 dabar skaičiuojami iš naujo (anksčiau buvo kopijuojami iš praėjusio įrašo).
