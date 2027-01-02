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

## 2026-12-25 IV: „darom visus“ (5 idėjos)
- Gyvas turas atkurtas: `tools/live_pull.js` (naršyklė) + `tools/live.py` + `tools/test_live.py`. 19 turo testas: visų 10 komandų taškai lygūs BN, prieš startą gyva linija skiriasi nuo paskelbtos iki 0,010. live_pull.js dar nepaleistas gyvame ture (BN skirtukas tuo metu buvo atsijungęs): pirmą kartą paleisti ir patikrinti prieš 20 turą.
- 80 % taisyklė: praleidus 1 turą be pranešimo 50 % (20 iš 39), po 2+ 10 % (1 iš 21).
- `tools/el_stats.py` perskaičiuoja visą Eurolygos statistiką iš oficialių protokolų (`tools/raw/el2026.json.gz`, surinkimas `tools/el_pull.js`). Metodas atkurtas pagal senus 13 turų duomenis: sąveikos poveikis sutampa 0,1 tikslumu, teisėjų modelis = ridge su 4, lūkestis be pačių rungtynių (LOO).
- Rasta ir ištaisyta: 14 turo protokolų kodai buvo sumaišyti (9 iš 10 nuorodų vedė į kitas rungtynes); EFS–PAR 17 ir 31 turo šeimininkai sukeisti; OLY–PBB (23 t.) perkelta į sausio 26 d.; „20 turo linijos“ rodė 15 turą; klubų `next` buvo ištuštėję; „Rezultatyviausias turo žaidėjas“ (`ptop`) neperskaičiuotas nuo seno; „Duomenų patikra“ buvo statinė.
- Vienas varžovo poveikis visur: `proj.opp` = varžovas × aikštė; `teamOpp()` svetainėje = `oppf` redo.py; `clubs.next/def/ease` iš to paties modelio (`club_sched`).
- Tvarka: SECT_MERGE/SECT_DROP su `komanda-*`, `foldRows`; komandos puslapis telefone 25,5 → 16,4 tūkst. px.
- Po kiekvieno turo: el_pull → el_stats.py → redo.py → inj_snap.py → `stale.py` (turi rodyti 0).

## 2026-12-26: „darom visus“ (6 idėjos)
- **Publikuojama suspausta versija:** `node tools/build/build.cjs` (vieną kartą `cd tools/build && npm i`) → į artifaktą kaip `index.html` keliamas `dist/index.html`. Šaltinis `index.html` lieka skaitomas. Tikrinti `tools/crawl.py` ir su dist.
- **Po kiekvieno turo po redo.py leisti `python3 tools/tests.py`** (lentelė „Kas veikia“, `proj_meta.known`), tada inj_snap, stale. `stale.py` tai tikrina.
- Žvaigždės (e ≥ 16): 8–19 t. surinko +1,54 (SE 0,57) daugiau, bet pakėlus prognozę MAE 7,79–7,90 prieš 7,81; 2016–2026 istorijoje (LOO) 16–24 grupės nuokrypis −0,1…+0,2, 24+ −1,5 (n 279). Atmesta.
- KLAIDA: `proj.sc` (Traumų skiltis „Kas perima minutes“) nuo modelio v7 nebuvo perrašomas. Dabar = `mf` iš redistribute.
- `luCore`: 6 pozicijų deriniai vietoj 1287 penketų (4000 atsitiktinių sudėčių, 0 neatitikimų). Analitika Mainai 16,9 s → <0,7 s, Žaidėjai 4,7 → 1,05 s (4x sulėtintas CPU).
- Ištrintas paslėptų skilčių kodas (24 skiltys), šriftų lotynų priedas apkarpytas. Pirmas vaizdas beveik nepakito (~2,0 → ~1,9 s).
- `SECT_FOLD` (index.html): kurios skiltys suskleidžiamos ir kiek eilučių rodoma.

## 2026-12-26: „darom visus“ (6 idėjos, II)
- **Turo favoritas 2 iš 18:** laukta 3,35, P(≤2) = 32 %, todėl atsitiktinumas. 11–19 t.: vidutinis log-loss 2,459 (vienodi šansai 2,303), taigi šansai gali būti kiek per drąsūs (jei modelis teisingas, tiek ar blogiau 4,4 %), bet mažinant skirtumus taškų MAE blogėja. Komandos nuokrypio priedas (k = 20): porų log-loss −0,010 (SE 0,005), MSE −38 (SE 22), bet be Kornelijaus nauda dingsta (+0,6 %), todėl NEPRITAIKYTA. Sudėčių efektyvumas (act/opt) nekartojasi (r 0,22 tarp pusių). Pakartoti po ~25 turo. Eilutė „Turo favorito šansai“ tests.py.
- `advice().moves`: riba MVMIN = 1 FPTS per turą, `from` = pirmas turas su bent +0,5, ką tik (nuo NR) gauto žaidėjo atsisakyti nesiūloma.
- `keepCols` / `keepSet`: telefone plačios lentelės (11+ stulpelių) rodo svarbiausius, eilutės paspaudimas atidaro kitus (`tr.kd`). Naujai plačiai lentelei pridėti rinkinį į `keepSet`.
- `shortNotes`: visose `p.note` nuo 24 žodžių lieka pirmas sakinys, kita po „Kaip skaičiuojama“. Todėl pirmas sakinys turi būti svarbiausias.
- Mažiausias tekstas komandų ir žaidėjų puslapiuose 11 px, nuorodos lentelėse telefone bent 24 px.

## 2026-12-26: „darom visus“ (6 idėjos, III)
- **live_pull.js išbandytas BN skirtuke** (19 ir 20 turai). Rastos ir ištaisytos 2 klaidos: prieš turą BN grąžina `null` sudėtims, kurios dar nepateiktos (dabar imama mūsų siūloma, `suggested`), ir `pointsTotal` 0 vietoj sezono sumos. Rezultatas dabar trumpos eilutės su kontroline suma `H|` (~11 KB vietoj šimtų KB), `live.parse`. 19 turo BN duomenys (140 eilučių) sutapo su mūsų simbolis į simbolį, visų 10 komandų taškai lygūs; 20 turo linija prieš startą skiriasi nuo paskelbtos iki 0,008.
- `uniqMoves`: jei komandai lieka tik jau kitam pasiūlyti žaidėjai, rodomas geriausias jos variantas ir „dar naudingesnis: X“.
- `keepSet` papildytas (protokolai, prognozė, agentai, reitingas, klubai, sezonai, rekordai, teisėjai, kapitonai). Kompiuteryje `deskFit`: tarpai, tada stulpeliai pagal `KDROP`. Neliesta: drafto lenta, „Kuris baigs aukščiau“, „Kapitonai kiekviename ture“ (matricos).
- `SECT_CLOSE`: telefone suskleistos komandos puslapio skiltys (`.scl`, `sectOpen`).

## 2026-12-26: 2–6 idėjos (1 atmesta: žaidėjų sąrašų rikiavimo pagal prognozę nesiūlyti)
- Traumos pagal BN 12.26 15:11 (Bolmaro smegenų sukrėtimas, S. Brown nežais, Lee ir Lo pasiruošę, kas nežaidė vietinėse lygose). Mainų ir FA ėjimų po 12.25 nėra, kreditai = BN. BasketballSphere 20 turo patarimai dar nepaskelbti: expert.round lieka 19.
- `navDock`: nuo 1100 px rodyklės ir `#aibtn` šoninės juostos apačioje (`.sdock`). Telefone `.sdn` slepia #aibtn ir .totop slenkant žemyn.
- Žaidėjo puslapis telefone 11,4 → 7,2 ekrano (statistikos blokas po Forma, SECT_CLOSE), Analitika Žaidėjai 12,3 → ~5, Sąveika 12,6 → 8,6.
- `glTName` ima trumpą vardą iš hist.json teams; sezono lentelėse data be metų.

## 2026-12-26: „darom visus“ (6 idėjos, IV)
- **Vietinė lyga ir tikimybė žaisti (Sofascore, 324 žaidėjai, 1-19 t., 1396 atvejai po praleisto turo): PRITAIKYTA.** Kitame ture žaidė: po 1 praleisto 58 % (žaidė vietinėje), 39 % (nebuvo rungtynių), 32 % (nežaidė); po 2-3 31/19/15 %; 4-5 35/18/6 %; 6+ 15/6/5 %. Testas į priekį pagal savaites: log-loss 0,486 → 0,475 (skirtumas −0,0088, SE 0,0039), Brier 0,158 → 0,154. <10 min. vietinėje nieko nereiškia. Kas žaidė Eurolygoje, bet praleido vietinę: 83 % prieš 91 %, bet sveikiems paliekama 100 %.
- **Kiekvieno atnaujinimo metu prieš turą:** `python3 tools/dom.py ids` → `tools/dom_pull.js` Sofascore skirtuke → `python3 tools/dom.py "<DOM>"` → redo.py. `d.dom` galioja tik kitam turui (`r`).
- Šriftai: palikti tik kern/locl/tnum (192 → 137 KB). 9 nuotraukos `cardx` iš data.json perkeltos į data-x.json (`cxi` = sąrašas, `cxFill`): naujas nuotraukas dėti į data-x.json `cardx` ir data.json `cxi`.
- hjIndex: dabartinių žaidėjų vardai istorijoje kaip BasketNews, senas variantas `p.al` paieškai.
- `keepSet` 21 naujas rinkinys, trumpos 3–6 stulpelių lentelės telefone eilutėmis (`krow`), jei telpa. 720–1099 px: `.sdock` apačioje per visą plotį.
- tools/build prieš publikavimą; šviesaus režimo spalvos bloke „html[data-theme=light] .eff.p…“.
- PAO rungtynės 12.26 Sofascore dar nebuvo baigtos, todėl Yabusele ir Hayes-Davis (0 min.) įrašyti pagal BN sąrašą („DNP in domestic league“). BN tekstą visada sutikrinti su d.dom.

## 2026-12-26: „darom visus“ (6 idėjos, V)
- **Kortų planas (`card_rows`)**: vėlesniuose turuose nežaidimas (7 %) simuliuojamas ir renkamasi iš žaidžiančių, o ne mažinama prognozė. 9–19 t. testas (h = 1–5 turai į priekį): TC prognozė minus tikrovė −2,2…−1,1 → −0,9…+0,2, artimiausio turo −1,1 → −0,9. Vakario TC rekomendacija pasikeitė iš 20 į 38 t., Tito ir Emilio liko 20 t. `h2` = geriausia turų pora (ne tas pats turas).
- `cardsLeft(id)`: po 19 turo nepanaudotos pirmos pusės kortos nebeskaičiuojamos (Kornelijus rodė 3 iš 4, turi 2).
- **`python3 tools/audit.py 1/2` ir `2/2` prieš kiekvieną publikavimą** (kai veikia 8765 serveris): neįmanomos reikšmės visuose 145 puslapiuose ir ~1800 skaičių sutapimas su data.json, plius duomenų sumos. Turi rodyti 0 (išskyrus „Versija 5.0“).
- Pašalintos dubliuotos skiltys (SECT_DROP), 32 paaiškinimai pradedami svarbiausiu sakiniu.

## 2026-12-27: „darom visus“ (6 idėjos, VI)
- **Grįžimo kreivė (`RET`, `ret_p` model3.py; testas `tools/ret_test.py`)**: praleidusio žaidėjo tikimybė vėlesniems turams pagal praleistų turų seriją, ne šuolis į 93 %. 8–18 t. testas į priekį (h 1–6): log-loss 1,537 → 0,666 (skirtumas −0,871, SE 0,082), prognozė 43 %, faktas 43 %. Pritaikyta. Kreivę perskaičiuoti po ~25 turo.
- **Mainų skaičiuoklė (`tools/trade_test.py`)**: 43 tikri mainai, ryšio tarp prognozės ir rezultato nematyti (nuolydis −0,05, SE 0,42; pusė pataikyta 53 %), imtis per maža. 11 478 tos pačios pozicijos porų: nuolydis 1,0, nuokrypio nėra, todėl korekcija nereikalinga. Pataikymas pagal skirtumą <1/1–2/2–4/4–7/7+: 54/59/67/77/90 % (rodoma `tcResult`).
- `srLive`: paieška gerbia SECT_DROP, SECT_MERGE, SECT_RENAME. `LAB_G`: 10 Analitikos grupių, maršrutai tie patys. `colPick`: table.board, .capx, .h2x telefone po vieną komandą (`S.cpk`).
- **Greitis**: stabdė ne sąrašų piešimas, o `fixInk` (kontrastas kiekvienam elementui) ir `scrollHeight` matavimas prieš suskleidžiant. Dabar fono atmintis per praėjimą ir 8 ms gabalai, aukštis nematuojamas, kai tekstas > 9400 ženklų. 13 ilgiausių puslapių, 4x lėtesnis procesorius: iki paskutinio stabdymo mediana 1122 → 559 ms. Matuoti: Profiler per CDP.

## 2026-12-27: „darom visus“ (5 idėjos, VII)
- **Žaidėjo sklaida (`tools/spread.py`, testas `tools/sd_test.py`)**: 9–19 t. į priekį, 1274 atvejai: 30+ spėta 5,1 %, buvo 7,8 %, dabar 8,0 %; log-loss 0,2728 → 0,2564 (−0,0163, SE 0,0042); <10 be esminio skirtumo; 80 % ribos 77 → 83 %. SD = sezono SD ir (A+B*prognozė) mišinys k=15, forma empirinė (dešinė uodega ilgesnė už normaliąją). proj.sd, lo, hi, p30, p10; `ptop` irgi iš jų. redo.py leidžia pats.
- **Komandos ribos**: koeficientai jau naudojo SD 38,5 (80 % ribose 79 % iš 180), tik „Kito turo patikra“ ribas skaičiavo iš žaidėjų sumos (±40, pataikydavo 71 %). Dabar visur `teamSd()`. Koeficientų keisti nereikėjo.
- Traumos: vienas sąrašas (`S.injAll`), pašalinta Daugiausiai praleidę ir Grįžimo datų patikimumas. `labPlayers`: pašalinta Serijos, Klubų priklausomybė, Keitę savininkus, Koreliacija, Panašūs žaidėjai (yra žaidėjo puslapyje).

## 2026-12-27: „darom visus“ (5 idėjos, VIII)
- **Kapitonas (`tools/cap_test.py`, 6–19 t., 137 sudėtys)**: vienas kapitonas pagal prognozę 22,26; sezono vidurkis +0,31 (SE 0,83), forma 3 −2,07, prognozė+0,5sd −0,22, be varžovo +0,31 (SE 0,50): nė viena taisyklė nepagerina. Dienų planas (pirma anksčiau žaidžiantis, keisti, jei surinko mažiau už likusio plano vertę) +2,20 (SE 0,62) = 24,46; dalyvių kapitonai 23,78. Pritaikyta `capplan` redo.py → `advice[t].cplan`, svetainėje `capPlanHtml`. TC raiščio perkelti negalima.
- **Laisvieji agentai (`tools/fa_test.py`, po 6–16 t.)**: rodomi patarimai (≥1 FPTS) žadėjo +1,81, davė +1,34 (SE 0,72), pasiteisino 65 % iš 269. Skirtumas neįrodytas, formulė nekeista, patikimumas rodomas (`faRel`). tests.py abu testus paleidžia pats.
- Telefone: `togPick` (daugiau nei 8 mygtukai → select), `.gmore` turo rungtynėse, `foldKids` komandos puslapyje. Turo patarėjas ne turo metu veda į #analitika-patikra (`#turo-patarejas~komanda`).

## 2026-12-27: „Nedarom tik 3“ (4 idėjos, IX)
- **KLAIDA (mano, tarp 17:45 ir šio įrašo)**: spread.run() kviečia model3.project praeitiems turams ir perrašo globalų `PK`, todėl card_rows dalijo prognozę iš senos tikimybės (Dominykas TC +37 vietoj +20). Pataisyta: PK išsaugomas ir grąžinamas, advice() turi assert. Naujas kodas, kviečiantis project(), PK turi grąžinti.
- **Kortos (`tools/card_test.py`, 6–19 t., 140 sudėčių)**: TC nauda = kapitonas ×1,0561 − 0,5 × teorinio kapitono plano pranašumo (raiščio perkelti negalima; pranašumo pasitvirtina 47 %). Sena formulė žadėjo 20,4, nauja 18,9, tikra 19,7 (SE 1,3), koreliacija 0,226 → 0,244: vidurkis buvo beveik teisingas, keičiasi tik pasiskirstymas. Bench Boost ×1,09 (22,1 → 24,1, tikra 24,2; skirtumas buvo +2,04, SE 0,54; pusėmis 1,06 ir 1,13).
- Kapitono plano vertė `cplan.v` taip pat su puse pranašumo.
- Mainų skaičiuoklė: kito turo skaičiai be daugiklio 1,0561, pataisyta; telefone `data-tcadd`, `data-tcdel`. Laisvieji agentai: `faWorth` vietoj `faRadar`.
- **Vartotojui netiko (3 idėja): Mano komandos puslapio perrikiavimas pagal svarbą.** Išvada: Mano puslapio skilčių tvarkos nekeisti ir nesiūlyti pagrindinių puslapių perdėliojimo pagal mano nuomonę apie svarbą; tinka klaidų taisymas, tikslesni skaičiai, pasikartojimų sujungimas, trumpesni įvedimai.

## 2026-12-27: „darom visus“ (5 idėjos, X)
- **Centrai (`tools/pos_test.py`)**: vid. +1,9–2,0 FPTS virš prognozės, bet 6–12 t. daugiklis 1,106, 13–19 t. 1,058 = bendras 1,053. MSE pokytis −0,16 (SE 0,16). ATMESTA. Bendrą 1,053 komandoms jau atstoja SC.
- **Namų nauda**: šį sezoną namie/išvykoje 1,095 (SE 0,044), 2021–2025 m. ~1,16, geriausias ±0,04, MSE −0,21 (SE 0,26). NEPATVIRTINTA, tests.py tikrina po kiekvieno turo (pradės rodyti „Veikia“, kai pagerėjimas viršys 2 SE; tada taikyti model3 home_factor).
- **Mainų pasiūlymai (`tools/idea_test.py`)**: 1 už 1 žadėta +0,64, gauta +0,14, pasiteisino 49 % (325); 2 už 2 +1,16, +0,21, 52 % (316). Rodoma `ideaRel`.
- **Gyvas kapitono patarimas**: `capSteps` (JS = redo.capplan), `capLive`. Raištis tik tarp žaidimo dienų. `python3 tools/cap_live_test.py` tikrina sutapimą ir 4 turo būsenas (0 problemų). Senas pilnas patarėjas (livetips.teams) išjungtas, todėl #turo-patarejas turo metu veda į #komanda-<mano>, kitu metu į #analitika-patikra.
- **`python3 tools/same.py` prieš kiekvieną publikavimą**: 140 reikšmių (prognozė, sezono tempas, šansai, kortos, kapitono planas) 9 puslapiuose turi sutapti su data.json. Rasta ir pataisyta: streso testas, labTrades ir AI mainų vertinimas be daugiklio 1,0561.

## 2026-12-27: „darom visus“ (5 idėjos, XI)
- **Sudėtis (`tools/lu_test.py`, 140 sudėčių, 6–19 t.)**: rikiavimas pagal sezono vidurkį −0,38 (SE 0,94), formą 5 −1,53, minutes −3,68, mišinius iki +0,27 (SE 0,73): nė vienas aiškiai negerina, formulė palikta. Su kapitono planu 149,5, dalyviai 150,3 (skirtumas −0,8, SE 1,9). Rodoma `luRel`.
- **Dvikovų šansai**: istorinė linija favoritui davė 58 %, laimėjo 63 %, bet su dabartiniu modeliu 60,2 % ir 59,3 %: kalta buvo senesnių prognozių versija. NEKEISTA.
- **Traumų būsenos (`tools/injh_test.py`, git istorija prieš 16–19 t.)**: neaišku ir žaidė praėjusį turą 14 iš 19 (0,6 → 0,7), abejotinas nežaidęs 22 % iš 36, tikėtina 14 iš 16, nežais 6 % iš 190, ne sąraše ir žaidę praėjusį 93 % iš 904 (vartotojo taisyklė: rodome 100 %).
- **AI**: fantasy_team grąžina captain_plan, cards, reliability; pataisyta kortų taisyklė (du kartus per sezoną, ne vieną). `python3 tools/ai_test.py` tikrina sutapimą su data.json. Paties AI atsakymų iš čia išbandyti negalima.
- Mainų pasiūlymai tik skaičiuoklėje, `labTrades` variklis pašalintas.

## 2026-12-27: prognozių ir skaičiavimo pataisos (20 tyrėjų ciklas, 1 paketas)
- **`proj.n5`** buvo paskutinių 5 rungtynių vidurkis, dabar kitų 5 turų `rr` vidurkis (model3.apply). Testas į priekį: MAE 4,96 → 4,06 (−0,90, SE 0,07). Modelio f5 požymis nepakeistas. AI laukas `next5_per_round`.
- **Grįžimo turai (`tools/ret_date.py`)**: iš teksto (data + trukmė) ir klubo datų. Guduric 21, Malcolm 22, Perrin 24, Dossou-Yovo 24, Nebo, Pons, Deck 29, Djurisic 21. stale.py neleidžia įrašyti ankstesnio. Iki `back` tikimybė 0.
- **Nuo grįžimo turo `ret_p(1, …)`** (55 %, 62 %, 67 %…) vietoj 93 %: 41 atvejis, faktas 63 %, log-loss 1,019 → 0,584 (pagal turą −0,473, SE 0,161; pagal žaidėją −0,766, SE 0,33). „Neaišku“ be termino (Yabusele) gauna tą pačią kreivę kaip kiti neaiškūs.
- **Laisvųjų agentų vėlesni turai (`FA_P`, `tools/later_test.py`)**: n 7401, faktas 81,3 %, spėta 81,7 %; prieš 93 % log-loss −0,087 (SE 0,007), FPTS kvadratinė paklaida −0,73 (SE 0,20). Komandų žaidėjams 93 % lieka. Patarimų testas: žadėta/gauta 1,8/1,3 → 1,7/1,6, patarimų 269 → 176.
- **`advice.per` nuo antro turo** = card_rows simuliacija su pakeitimais: nuokrypis −11,1 → −1,8, MAE −1,35 (SE 0,58). Be bendro lygio komandas atskiria beveik taip pat (−0,13, SE 0,10). Mainų skaičiuoklės ir AI bazė = `advice.season`.
- **credits.py**: visi likę turai vietoj kas trečio; laisvojo agento ėjimai po mainų nebelaužo. `tools/credits_test.py`: 20 langų, 0 blogų (sena versija 19).
- **`redo.hindsight`**: visiems turams viena taisyklė, geriausias kapitonas iš to turo penketo, su TC ×2. Lyga 1468 → 1407,5 (1639,5 būtų iš visų 13, bet kapitonas gali būti tik iš penketo). `card` tik TC/BB.
- **lineup.py**: 1–3 centrai, sutampa su pilnu perrinkimu (600 iš 600); lygiosiose stipresnis penketas.
- **`redo.owners`**: drafto „Kur dabar“ (55 iš 130 buvo neteisingi) ir roster_avg su vieta. stale.py tikrina abu.

## 2026-12-27: turo užbaigimas, patikros, klubai ir istorija (20 tyrėjų ciklas, 2 paketas)
- **Turo užbaigimas: `tools/fin.py`** vietoj fin19a–e ir hist19 (hist/g papildo el_stats.py). Po 20 turo:
  1. BN duomenis surinkti į raw.json (forma fin.py viršuje; BN turai nuo 0, todėl 20 turui `sc` raktai „18“ ir „19“);
  2. `python3 tools/fin.py 20 raw.json` (lentelė, sudėtys, kortos, taškai; neatitikimas sustabdo ir data.json nepakeičiamas);
  3. `python3 tools/el_stats.py` (naujas tools/raw/el2026.json.gz), naujas BN traumų sąrašas (`injuries.entries`, `ref` = kitas turas), `redo.py > failas`, `tests.py`, `inj_snap.py`, `stale.py`, `audit.py`, `same.py`.
  Kol 21 turo mainai neįrašyti: sudėtys svetainėje turi būti tokios, kokios buvo 20 ture. Kortos ir nauda iš BN įrašo ir sudėties, laisvos kortos iš `specials` pagal pusę (iki 19, nuo 20). Gyvo turo įrašai pakeičiami.
- **`tools/fin_test.py`** (~90 s, „greitai“ 3 s): imituotas kitas turas be gyvo įrašo ir su juo: 2 naujos kortos, „liko 1 iš 4“, 6 sugadinti BN failai sustabdo. Senieji scenarijai: 0 iš 2 kortų, su gyvu Bench Boost lūždavo. 19 turas iš r19_final.json: lentelė, sudėtys, žaidėjų taškai sutampa su data.json (skiriasi tik vėliau ranka pataisyto Rogkavopoulos 16–18 t.).
- **`tests.py`** sustoja, kai nulūžta pagalbinis testas; **`stale.py`** tikrina visų patikimumo lentelių turą, klubų tempą, istorijos rekordų turą, 0–0 sezonus.
- **`same.py`**: reikšmė ieškoma tos komandos eilutėje su skaičiaus ribomis, nepagauna 16 iš 790 svetimų reikšmių (buvo 143 iš 798; `same.py jautrumas`), dar tikrina klubų reitingus abiejuose puslapiuose.
- **`audit.py duomenys`** (be naršyklės) ir **`tools/mut_test.py`**: 23 iš 23 sugadinimų pagauta (buvo 0 iš 11). Prognozė = lygis × tikimybė × varžovas × minutės (paklaida iki 0,1), savininkas, vieta ir taškai = sudėtis. Patikra rado tikrą klaidą: Sissoko 1 ture priklausė Emiliui, bet nebuvo įrašytas; pataisyta.
- **Laisvųjų agentų patarimai iš visų likusių turų: NETAIKYTA** (−0,20, SE 0,10 = 1,9 SE, riba 2; pirmas patarimas gauta 0,91 → 0,14). `redo.advice` lieka kas trečias turas, `fa_test.py` dabar atrenka taip pat (anksčiau vertino kitą, visų turų, variantą). Pakartoti po ~25 turo.
- **Klubų tempas ir reitingai (`el_stats.rates`)**: vienintelis šaltinis protokolai, atakos per 40 min. ir taškai per 100 tikrų atakų. BN atakos skaičiuoja ir pratęsimus (ryšys su pratęsimų skaičiumi 0,79). Buvo skirtingi 20 iš 20 klubų, dabar 0. Teisėjų skaičiai per 40 min.: tarp 8 didžiausių nuokrypių pratęsimų 4 → 0, rungtynių su pratęsimu nuokrypis +35,8 → +5,3 FPTS.
- **Tikėtinas penketas** (`x5.rotation[..][5]`): startai su svoriu 0,5 už kiekvieną ankstesnį turą: atspėta 3,21 → 3,66 iš 5 (+0,454, SE 0,077); tikriausiai nežaisiantys neįtraukiami. Pasikeitė 28 iš 100 žymų.
- **Eurolygos lentelės simuliacija**: lygiosios pagal tarpusavio pergales, tarpusavio skirtumą, bendrą skirtumą, atsiskyrus vienam pradedama iš naujo; pratęsimų taškai neskaičiuojami. Olympiacos 1 vieta 68,0 → 61,5 %, Žalgirio top 10 46,6 → 51,6 %.
- **Istorija (`tools/el_hist.py`, kviečia el_stats.py)**: rekordai ir karjeros perskaičiuojami iš hist/g (140 061 → 141 402 žaidėjų rungtynės, 31 klaidingas karjeros rekordas, 13 suskaidytų ar laikinų žaidėjų raktų sujungta). Legendos = visi žaidėjo profilio sezonai (Mike James 6827 → 7032), todėl sutampa su žaidėjo puslapiu. Šio sezono karjeros žurnalą svetainė ima iš hist/g/2026.json (hist/pg baigiasi 13 turu, nekeisti).
- **Klubų sezonai**: užpildyta 73 (02/03, 03/04, 07/08, Napoli 06/07), 05/06 ir 06/07 pridėtas Top 16, 22/23 Panathinaikos 9–23 → 11–23. 8 klubų kodai susieti ranka (taškai sutampa tiksliai). 21/22 neliesta: CSKA, Zenit, UNICS lieka 0–0. Neaiškių kodų neliko.

## 2026-12-27: turo metu vieni skaičiai, mainai, minutės, paaiškinimai (20 tyrėjų ciklas, 3 paketas)
- **Turo metu `oddsNow()`** (gyva linija arba linija prieš turą), `fcSd`, `pOver`, `pBeat` (svyravimas mažėja su likusia prognozės dalimi, kaip live.py), `lockClubs`, `rndStarted`, `rndDone`. `liveAvg` turo metu perrašo `advice[t].next` ir `rank_next`. Prognozės MAE turo viduryje 32,4 → 20,7 (−11,7, SE 2,4). Naujas puslapis turi imti `oddsNow()`, ne `odds.history` paskutinį įrašą.
- **`tools/live_state_test.py`** (prieš turą, po 1 dienos, po 10/10; data.json nekeičia): po 1 dienos nesutapo per 100 vietų, dabar 0 iš 260; prieš turą 0 iš 270. Tikrina ir varžovą šalia turo prognozės (`rndInfo`) bei kapitono kandidatus.
- **Rekordų medžioklė** iš likusios dalies, žaidusieji praleidžiami. Streso testas turui prasidėjus nerodomas.
- **Kaimynų dvikovos**: turo tikimybė (Martynas ir Vakaris 72 → 60 %, Lukas ir Dominykas 73 → 49 %). **Kelias į prizus**: žymė pagal top 3 tikimybę iš koeficientų (Emilis „Neįmanoma“ → 11 %, Tadas → 5 %).
- **Kapitono planas**: žingsniui ne iš penketo rašoma „Prieš tai perkelk“; po 1 paketo tokių 0 iš 10, nes visi žingsniai jau penkete.
- **Mainai**: Analitika ir Mainų puslapis iš `tradeInfo` grandinės (12 iš 52 laimėtojų skyrėsi); `tradeDeals()` skaičiuoja sandorius (52 → 59; „Traderis“ 109 perėjimai → 23 mainai). Kreditų stulpelis = `tin − tout` (skyrėsi 7 iš 10; dalis atšauktų mainų kreditų negrąžinta, todėl jie įskaitomi). Žinutė ir lentelė iš tų pačių skaičių: 594 mainų patikra, 0 nesutapimų.
- **Minutės `mpgOf`**: visos rungtynės su FPTS, ir 0 min. (skyrėsi 77 žaidėjams). `exactAvgs`: vidurkis neapvalinamas dukart (10 žaidėjų, 2 komandų vid. vieta); data.json avg nekeistas.
- **Klubo puslapis**: vienas tvarkaraštis, `next[3]` arba `clubOpp` (varžovas ir aikštė) ir pergalės tikimybė (47 iš 100 skyrėsi ženklu). Pašalinta medalių lentelė ir kapitono kandidatų skiltis analizėje.
- **AI**: `aiSeason` („2023“ = 22/23 su pastaba, neatpažintas grąžina klaidą su sąrašu), lentelė su ease5, luck su taškais virš prognozių (`luckRows`), player_detail visi likę turai, club_detail FPTS pagal pozicijas.
- same.py papildyta mainų, prizų kelio ir minučių patikromis, stale.py mainų skaičiumi ir kreditais, ai_test.py sezonais.

## 2026-12-27: telefonas, planšetė, paieška, įskaitomumas, greitis (20 tyrėjų ciklas, 4 paketas)
- **Telefonas**: mygtukai po komandos ar žaidėjo pavadinimu (uždengta 360 px 8 iš 10 → 0, 390 px 3 → 0, 412 px 1 → 0; žaidėjai 12 iš 30 → 0). Protokolo „Tšk.“ nukirptas 34 iš 38 → 0 (360 px), 9 → 0 (390 px). Analitikos etiketė „Pralaimėta turų“.
- **Kompiuteris, planšetė**: `secTitle` nebegrąžina tuščio (rungtynių juosta 24 iš 24 → 0). Tvarkaraščio kortelės (telefono išdėstymas) ir 720–979 bei 1100–1279 px: perteklius iki 155 px → 0, nukirpti klubų vardai iki 7 → 0. Dvikovų procentai krašte (134 px → 0). Pasukus planšetę `deskFit` parenka stulpelius iš naujo (1024→768 lentelės perteklius iki 255 px → kaip atidarius).
- **Paieška (`tools/search_test.py`)**: `srStem`, `srEq`, `SR_CLUB`. Linksniai 383 iš 385, klubai 40 iš 40 (ir „kada žaidžia X“), bendrapavardžiai 30 iš 30, vadovai 80 iš 80. `search_test.py lyginti SENAS.html`: iš 2108 užklausų pasikeitė 86, visos anksčiau rodė ne tą žaidėją ar klubą arba vietoj tvarkaraščio žaidėjų sąrašą. Linksniai ieškomi tik kai įprasta paieška nieko neranda.
- **Įskaitomumas**: `inkBg` skaičiuoja gradiento spalvų vidurkį, slenkstis 3 tik nuo 24 px arba 18,6 px paryškinto. 14 puslapių, 390 px, pagal nuotraukos taškus: šviesiai 81 iš 873 → 1, tamsiai 239 iš 2194 → 5 (4 iš jų matavimo klaida: nukirptas tekstas). `fixInk` +2–33 ms su 4x lėtesniu procesoriumi, dalimis po 8 ms. Komandų eilutės su žyma nebeblunka (taisyklė skirta traumuotiems). `contrast.py` matuoja ir tekstą ant gradientų.
- **Langai (`tools/keys_test.py`)**: Esc uždaro, Tab lieka lange, fokusas grįžta (`dlgIn`, `dlgBack`). Lentelės rikiuojamos Enter ir tarpu, `aria-sort`; numatytoji tvarka ta pati.
- **Greitis** (4x lėtesnis procesorius, poromis): pirmas atidarymas 1344 → 818 ms, paieškos atidarymas 1287 → 634 ms, ilgiausias stabdymas 1185 → 311 ms. Puslapių tekstas sutampa (79 puslapiai × 2 pločiai), išskyrus skilčių juostos pavadinimus ir etiketę. 1–3 paketai: puslapių laikai svyruoja, pakartojus 12 kartų nė vienas nelėtesnis daugiau nei 20 % (didžiausias „eurolyga-turas-14“ 148 → 172 ms).
- **Po peržiūros (5 pataisos)**: `fixInk` praleidžia elementus, kurių spalva dar keičiasi, ir patikrina po to, mygtukai po paspaudimo matuojami iš naujo („Visi“ 1,2 → bent 4,5). Temai pasikeitus (paros laikas, sistema) spalvos skaičiuojamos iš naujo (buvo 36 rūšių vietų, dabar 0). Kertant 719 px ribą `softRender` perpiešia puslapį ir grąžina skiltį bei vietą joje, rašant ar esant langui palaukia (`tools/rot_test.py`). Atėjus šriftui netelpančios lentelės parenkamos iš naujo.
- **Paieška**: miestai (`SR_CITY`), „Luko centrai“ rodo tos komandos žaidėjus, „Tito 5 turo kapitonas“, nesužaisti turai, „Luko Lekavičiaus rekordas“, vėliau atėjusios apžvalgos. „Val Sabak kapitonas“ anksčiau rodė Valencijos žaidėjus.
- `contrast.py` spaudžia mygtukus, keičia temą ir baigiasi klaida radęs problemų (senoji versija: 36–38 rūšys, dabar 0). Visi puslapiai 390 ir 1280 px abiem režimais (~4 min. kiekvienas). Traumuotųjų eilutės pritemdomos spalva, o ne permatomumu; tamsiame režime juostos po skaičiais blankesnės, 3 vietos ženkliuko tekstas tamsus.
- `crawl_dist.py` dar tikrina tuščius juostos mygtukus, nukirptą protokolą ir mygtukus ant pavadinimo.

## 2026-12-28: prognozės ir duomenys (20 krypčių ciklas po 19 turo, 1 paketas)
- **Žaidėjai > Lentelė** buvo sugadinta: dvi `function plRow` tuo pačiu vardu (130 „[object Object]“, eilutėje 13 langelių vietoj 22). Pirmoji dabar `plTabRow`. **`tools/click.py`** spaudžia visų puslapių jungiklius, tikrina „[object“, „undefined“, „NaN“, langelių skaičių ir dvigubas funkcijas (`--html SENAS.html` senai versijai: randa).
- **0 minučių = nežaidė** (`model3.on_court`, JS `onCourt`). Po 0 min. kitame ture žaidė 39 % (svetainės tekste n 152, teste n 158, žaidėjų rungtynės 6–19 t.). Kitas turas: Brier −0,359 (SE 0,066), MSE −6,85 (SE 1,97); visi žaidėjai MSE −0,244 (SE 0,074). Tikimybė po tokio turo `miss_p` (47 %, 29 %, 20 %…), kaip teste. „Neaišku“ 70 % tik tikrai žaidusiam.
  - Komandų žaidėjai: tiesiogiai tik 6 atvejai (žaidė 5, FPTS 4,8, sena prognozė 10,0, nauja 5,1): vieni neįrodo (MSE −1,6 SE, Brier +0,3 SE). Artima grupė, vidutinės minutės ≥10 nepaisant savininko: n 72, žaidė 46 %, MSE −10,7 (SE 3,3), Brier −0,27 (SE 0,08), todėl kitam turui taikoma. Pagal minutes ar savininką atskirai neskirstoma (≥15 min. 48 %, n 23).
  - Vėlesni turai: laisviesiems `min(hp, ret_p)` (Brier −0,087, SE 0,018); komandų žaidėjams palikta 93 % (n 24, žaidė 88 %, mažesnė tikimybė Brier +0,06, SE 0,04).
  - Minučių perskirstymas ima tikimybę iki šios taisyklės (`pm`, serija pagal BN įrašus). Su nauja tikimybe lygos komandų žaidėjų MAE +0,074 (SE 0,029), o Titas gautų +2,1, Emilis +1,1 FPTS be pagrindo. Palikus ją tik pailgėjusioms serijoms (Moore, Aksu, Ugurlu, Sanz) MSE +0,58 (SE 0,17, n 137), todėl ir jiems imama sena. Dabar kitų žaidėjų prognozės nesikeičia: pakitusių 0, `sc` skirtumų 0.
- **Šiemet nežaidę** ir ne sąraše: kitam turui 0,30 → 0,08, vėlesniems 0,93 → 0,15. 2–6 turai po: n 2952, žaidė 15 %, Brier −0,580 (SE 0,020), MSE −14,4 (SE 2,3).
- **„Nežais“ be termino** (`later_ie`): kito turo praleidimas įskaitomas į seriją (S. Brown 21 t. 55 → 47 %). Log-loss −0,045 (SE 0,005, n 4329), bet vienas bendras daugiklis duotų tiek pat (+0,004, SE 0,003).
- **Komandų kito turo prognozė**: Dominykas −1,94 (T. Jones 100 → 47 %), kitos 9 nepasikeitė. Kapitonų planai ir kortų turai nepasikeitė.
- **Kortų kalendoriaus „Sudėtis“** = `advice.per` (skyrėsi 190 iš 190, vid. −16,7).
- **Prognozė prieš faktą be kortų** (`cardGain`, `cardTxt`): „Virš prognozių“, turo prognozė ir faktas, „Vid. nuokrypis“, AI. Naujas puslapis, lyginantis komandos taškus su prognoze, turi atimti `cardGain`.
- **Trenerio įvertinimas**: mainų balas iš `tradeBalances().rec[t].net` (Vakaris −1253 → +731,7, Dovydas +879,3 → −775,1), laisvasis agentas iki kito savo ėjimo, lygiems vidutinė vieta (`rankGr`). `liveMoves(p)` = ėjimai be atšauktų mainų (rinkos indeksas, mėnuo, žaidėjo puslapis, paieška): Valančiūnas 9 → 4.
- **Turo pažymys** = (sudėtis × 2 + kapitonas) / 3; antraštė ir „Turo treneris“ pagal didžiausią sudėties procentą (`bestLineup`): anksčiau 11 iš 19 turų rodė ne tą.
- **Pozicijų stiprumas** `posVal` (4 G, 4 F, 3 C) komandos puslapyje, „Komandų poreikiuose“, palyginime. **Kapitono pagalbininkas** pagal prognozę, rizika `capRisk` (0,30 ir 0,45) ta pati Analitikoje. Streso testo bazė = `advice.next`.
- **Kreditų patarėjas pašalintas** (vartotojas tokius patarimus atmetęs): be stulpelio „Siūlyti“ liko tik sąrašas, kurio 12 iš 15 žaidėjų jau pirmoje to paties puslapio lentelės dalyje, visi 15 pilnoje.
- Patikros: same.py 329 reikšmės (0 nesutapimų, senoje versijoje 47; `--html`, `--data`), stale.py 4 naujos (senuose duomenyse randa visas), mut_test 2, ai_test.

## 2026-12-28: turo užbaigimas, patikros, Eurolygos statistika (20 krypčių ciklas po 19 turo, 2 paketas)
- **Sezono sumos `p.bs`** rašo `el_stats.players` iš protokolų (BSK tvarka, tik rungtynės aikštelėje). Buvo: 190 iš 312 žaidėjų taškai nelygūs 2×m2 + 3×m3 + fm (15–18 t. į m2 įskaityti tritaškiai, Bonga 58 → 47 %), 5 žaidėjams trūko rungtynių (Abass 1 → 6). Dabar 0. `fin.py` tokią eilutę sustabdo, bx eilės tvarka aprašyta viršuje.
- **Klubas praėjusiame ture**: `p.cl = {turas: klubas}` tik keitusiems (Butler, Baldwin, Silva), JS `clubAt(p, r)`, model3 `club_at`. Praėjusiam turui niekada neimti `p.club`. Klubo žaidėjų FPTS: HTA 143,1 → 135,0, CZV 127,0 → 135,2, BAY 110,8 → 112,8, MTA 113,9 → 111,8, FEN 134,0 → 134,2, PAR 121,7 → 121,5. Taip pat pergalės ir pralaimėjimai, klubų poveikis, lyderio grįžimas, praleisti turai, turo rungtynių žaidėjai, rotacija (išvykęs neberodomas).
- **Minučių perskirstymas pagal tuometinį klubą: ATMESTA po peržiūros.** Klubas prieš tą turą, 12–19 t., n 107: MSE −1,93 (SE 1,14), MAE −0,037 (SE 0,059), 12–15 t. MAE blogiau +0,032 (SE 0,012), visą naudą duoda CZV gynėjai. `redistribute` liko senas.
- **Pažangi statistika**: keitusiems klubą sujungiamos abi eilutės (`adv_sum`: per rungtynes pagal rungtynes, dalys pagal minutes, taiklumas iš protokolų), PIR visiems iš protokolų (Baldwin 11,1 → 8,9). Du PIR puslapyje: 134 iš 300 žaidėjų, dabar 0.
- **hist/g/2026.json** kaskart perrašomas iš naujausių protokolų: anksčiau 1–13 ir 15–18 t. likdavo be vėlesnių oficialių pataisų (204 eilutės) ir su laikinais „n...“ kodais (46 eilutės). FPTS kaip BasketNews.
- **Istorijos sezonai (`el_hist.tables`)** iš visų protokolų, Sofascore tik reitingas, pozicija, nuotrauka: žaidėjų pasirodymų 124 186 → 127 433, eilučių 8149 → 8366, 16/17 FPTS +1,96. Geriausias sezonas Tomasevic 00/01 45,15 (10 rungt., riba 60 % = 6). MVP pasikeitė 00/01 (Fucka → Tomasevic) ir 04/05 (Parker → Beard). Mike James 7032 → 7147.
- **Dvigubi istorijos žaidėjai**: 13 → 214 `gl.same` įrašų (186 seni „e“ raktai, 7 dvigubi Sofascore profiliai, 8 laikini kodai). Taisyklė: vardas ir gimimo data (±3 d.); kitokia rašyba (Đorđević ir Djordjevic) tik ranka patikrintame `ALIAS`, nes yra dvynių (Lavrinovičiai, Harrisonai, Kalaitzakiai). Keturi ALIAS įrašai (Rađa, Khizhniak, Marciulionis, McGhee) be sutampančios datos: sutampa vardas, klubas, sezonai ir rungtynių skaičius. `keys` sustoja, jei tas pats žaidėjas tą pačią dieną dviejose rungtynėse: 0. Nesujungti: Corchiani, Meneghin, N. Markovic, J. White, Akrivos (data nesutampa ar nežinoma). 94 žaidėjai be Sofascore profilio turi raktą „e...“ ir savo puslapį; 19 niekada nežaidusių pašalinta.
- **`stale.py`** baigiasi kodu 1 radęs pasenusių ir tikrina: sumas, klubą, PIR, istorijos sezonus, dvigubus žaidėjus, o turui pasibaigus ir rankinius žingsnius (traumų ref, dom.r, inj_snap, apžvalga, adv.gp). Turo metu (`live`) 0 klaidingų pranešimų (buvo iki 43 dėl R+1 rezultatų). Exit kodą turi ir ai_test, cap_live_test, crawl, crawl_dist (puslapiai be skilčių antraščių nurodyti `NS`).
- **`same.py`** 402 reikšmės: turo antraštė ir pažymys visiems turams, trenerio svoriai, laisvieji agentai iš sudėčių, kortos, lygiųjų vieta, onCourt, klubų FPTS iš protokolų, vienas PIR, istorijos nuorodos. Visi 6 peržiūros sugadinimai pagauti. `mut_test.py` 43 sugadinimai, visi pagauti.

## 2026-12-28: gyvas turas, tekstai, Klausk AI (20 krypčių ciklas po 19 turo, 3 paketas)
- **Klubų FPTS turo metu** (`analysis`): rungtynės tik iki `rounds_played`. Po 1 dienos buvo klaidingi 10 iš 20 klubų, po turo 20 iš 20 (Žalgiris 136,3 → 129,5). Tas skaičius ir klubo puslapyje, „Leidžia varžovams“, AI club_detail.
- **`live.run(d, raw)`** = `build` + `el_update` + `el_sim` + `redo.owners`; tą patį kviečia `live_state_test.py`. `el_sim` po naujų rezultatų perskaičiuoja `x5.sim` (kartu `pairs`) ir `x5.clubs` (po pergalės, ilgos kelionės...); prieš turą rezultatas identiškas paskelbtam. Imituota: Dubajus top 6 69,1 → 85,4 %, Milanas prieš Paryžių po turo 41 → 31 %. `x5.lines` nekeičiamos. Vykstančio turo pratęsimo protokolo dar nėra, todėl jo skirtumas iki užbaigimo imamas visas. `redo.owners`: sudėties vidurkis iš tų pačių žaidėjų vidurkių.
- **`el_update`**: žaidusio klubo `next` = kiti 5 turai, `ease3` ir `ease5` iš jų (buvo 4 turai ir palankumas su jau sužaistu). Žaidėjo „Kiti trys turai“, `oppEase`: `oppNext(p, k)`.
- **Tvarkaraščio puslapis**: langelis = turas (po 1 dienos 10 iš 20 klubų eilučių buvo pasislinkusios per stulpelį), palankumas iš matomų langelių.
- **Galios reitingas** (`powerTable`) iš `oddsBase()`, kaip parašyta („atnaujinamas po kiekvieno turo“); turo metu etiketė „Prognozė prieš N turą“. Pradžios puslapis tas pats.
- **`avgR(p)`**: turo metu `p.avg` jau su vykstančio turo FPTS, `p.pts` dar be jų. Lyginant su forma ar ribomis imti `avgR` arba `liveExt(p)`. Pataisyta: formos rodyklės, „Forma ir sezono vidurkis“, „Tipinės rungtynės“, namų ir išvykos skirtumai, stebimų žaidėjų žymės, lyderių sąrašas (`retCalc` po turo rodė 442 atvejus vietoj 410).
- **Klubų puslapis**: formos žemėlapis su vykstančiu turu (kaip P–Pr stulpelis), „Klubų forma ir fantasy taškai“ tik iš baigtų turų.
- `live_state_test.py` 387 patikros būsenai (po peržiūros pataisų apie 860), `--html SENAS.html` (senoje versijoje po 1 dienos 42 nesutapimai). Imituoti vidurkiai dabar su to turo FPTS, kaip BasketNews. `stale.py` turo metu tikrina `sim`, `margin`, `ease3`, lažybų poras.
- **Laikraščio „Rinka“**: mainai, kurių turas >= paskutinio (buvo 1 ir 2 turų). **Forma**: 57 žaidėjai praleido bent 2 turus (0 min. = nežaidė), 38 iš jų buvo rašoma „žaidžia geriau ar prasčiau“; dabar „Paskutinį kartą žaidė N ture“.
- **Paaiškinimai**: Eurolygos lygiosios kaip `el_stats.tie`; 100 % sudėtis pasiekta 2 kartus iš 190, todėl „pasiekiama retai“; Pagalboje „Sprendimai“ buvo pavadinti patarimais sudėčiai.
- **AI**: `aiFindClub`, `aiFindTeam`, `aiFindPlayer` neradus ar keliems tinkant meta klaidą su sąrašu (anksčiau Barcelona = visi 342, dabar 17); lietuviški vardai ir linksniai per `srEq`, `SR_CLUB`, `SR_CITY`. Dviprasmės pavardės nebespėjamos, pavardė pirmiau už vardą. `trade_eval` tikrina savininkus, patikimumas `ideaRel(1|2)` arba `faRel()` (buvo 54–90 % iš atsitiktinių porų testo). `el_history` klubui klaida su sąrašu. Sisteminiame tekste pridėta viena korta per turą ir 0 min. ai_test.py: senoje versijoje 47 klaidos, dabar 0. Paties modelio atsakymai netikrinti.
- **Po peržiūros, `live.py`**: vykstančių rungtynių daliniai BN taškai įskaitomi tik į patikrą su BN suma (anksčiau skaitymas sustodavo). Jei rungtynės vyksta ir skiriasi iki 15 FPTS, tik perspėja (suma ir sudėtis perskaitytos skirtingu metu), kitaip sustoja. Laisvasis agentas BN sudėtyje skaičiuojamas su savo prognoze, o kai BN sudėtis nesutampa su svetaine, spausdinamas PERSPĖJIMAS. Atšaukta korta grąžinama į „turi“.
- **`el_update`**: klubo sumos ir serija iš viso `results` sąrašo, todėl pataisytas ar atšauktas vykstančio turo rezultatas nesikaupia dvigubai. Taip pat naudoja `fin.py`.
- **`liveForm(p)`** (forma, tipinės rungtynės, AI form3): gyvas turas, išskyrus 0 FPTS (BN duoda 0 ir nežaidusiam ar nebaigusiam). Seniai nežaidusiam 5 rungtynės iki paskutinio žaisto turo, be vėlesnių 0 min. nulių: 11 žaidėjų skaičius pasikeitė (Edwin Jackson −0,3 → 3,2).
- **Vykstančio turo kortos** (`specials.live`) neįskaitomos į trenerio balą, komandų kortų sumą, „geriausia / prasčiausia“ žymes. `cardGain` kviečiamas tik baigtiems turams.
- **AI**: `player_detail` turo metu su vykstančiu turu (`liveExt`), po žaistų rungtynių `proj_next` = kitas turas (`proj_round`). Brūkšnelis, kablelis ir tarpas vardui lygūs; `search_players` neradęs ieško pagal linksnius; „Olimpia“ = Milanas; `team_b` „FA“, „none“ = be komandos; `el_history` „Tel Aviv“ = abu klubai.
- **`test_live.py`** perrašytas: imituotas BN tekstas (nepateiktos sudėtys, vykstančios rungtynės, laisvasis agentas, kortos, pakartotinis paleidimas, pataisytas rezultatas), senų failų nereikia; 10 sugadinimų, visi pagauti. `live_state_test.py` papildytas forma, varžovais, klubų forma, sudėties vidurkiu, kortomis: 11 sugadinimų, visi pagauti.

## 2026-12-28: vaizdas, paieška, greitis (20 krypčių ciklas po 19 turo, 4 paketas)
- **Nuoroda į skiltį ir paieška** (`secGo`, `hashGo`, `srScroll` po `sectDrop`): telefone 26 iš 50 nuorodų į komandos, žaidėjo ir klubo skiltis likdavo suskleistos, 161 iš 260 paieškos skilčių irgi (matuojant, ar turinys atvertas ir lange) → 0. Vieta taisoma iki 0,9 s, kol puslapis dėliojasi, ir dar kartą vėliau atėjus duomenims, jei niekas nepaliesta; grįžus atgal lieka ankstesnė slinkimo vieta. Spąstai: „hashchange“ klausytojai lange kviečiami registravimo tvarka, `capture` nepadeda.
- **Atvertos skilties lentelės** (`secFit`, taip pat kortelių skirtukams ir telefone): netilpo 768 px 35 iš 126, 1024 px 17 iš 123, 390 px 91 iš 125 → 0. `stackTables` nematomos lentelės nebežymi `data-nst`. „Geriausi ir blogiausi dvejetai“ lygiais stulpeliais. `tools/sect_test.py nuorodos | paieska | lenteles`.
- **Nukirptas ir smulkus tekstas** (`tools/fit_test.py`, 81 puslapis): 390 px 313 vietų, 768 px 9 → 0 (360, 390, 768, 1024, 1280). Dvikovų vardai 10 iš 10 ir 3 iš 10, varžovas ir vaidmuo žaidėjo puslapyje, grafikų raidės 4–7 px → bent 9 px (`chW`: pinigų istorija, istorijos linijos, koeficientai komandos puslapyje, turo eiga, prizų fondas, grafikų kūrėjas, arenų žemėlapis). „€“ dešinėje nebenukertamas.
- **Paieška**: meniu pavadinimai 31 → 50 iš 50 (16 savo puslapio nerado, 3 buvo žemiau 3 vietos), vadovas ir žodis 0 → 60 iš 60, žaidėjas ir žodis 0 → 388 iš 390 („Martin“ ir „Musa“ sutampa su „Martynas“ ir „mūsų“). `srStem` pažįsta „jus“ (Kornelijaus). Iš 2101 senos užklausos pasikeitė 16, pirmas atsakymas tas pats.
- **Savininkų vardai po stulpeliais** be komandos spalvos (1,8 → 5+ kontrasto, 422 iš 422), pinigų istorijos vardai 2,0 → 4,5+, skaičiai taškuose vietų grafike tamsūs ant šviesios komandos spalvos. `contrast.py` matuoja svg tekstą ir turi `HTML=` senai versijai.
- **Klaviatūra** (`fkKey`): perpiešus puslapį fokusas lieka tam pačiam valdikliui (dingdavo 17 iš 17, `keys_test.py`).
- **data-x.json**: tylus nutrūkęs siuntimas nebe klaida, puslapis bando iš naujo, nepavykus `errorBox` su mygtuku (`retry-x`). Anksčiau „Šis puslapis nepavyko“ iki perkrovimo. elg-, elc- jos nebelaukia (turinys be jos toks pat), hist.json imamas iškart (`__HP`). `tools/xfail_test.py`.
- **Dubliai pašalinti**: „Raiščio sąskaita“ (uždirbta raiščiu ir dažniausias kapitonas perkelti į Kapitonų suvestinę; prarasta = Kapitono klaidos, taiklumas = Pataikė), trys „Geriausios prognozės“ (filtras tame pačiame puslapyje), „Serijų kalendorius“ (= „Virš ar žemiau vidurkio“ ženklai), „Kortų laiko juosta“ (= Turai, „Specialūs ėjimai“).
- **`enhanceView` žingsnių klaidos** ir `sectDrop` rašomos į `errLog` (`enhErr`): sugadinus `keepCols` crawl_dist.py baigiasi klaida, senoje versijoje tylėdavo.
- **Nekviečiamos funkcijos**: ištrintos 28 (ir 2 lentelės), 24,9 KB šaltinyje; dist jų ir anksčiau neturėjo.
- **Po peržiūros (12-29)**: `f3of` grąžinta (naudoja `watchCompare`, lūždavo „Mano komanda“ su 2+ stebimais žaidėjais; nepaskelbta). crawl ir crawl_dist siauresni nei 1000 px eina kaip narys su stebimais žaidėjais. `headLabels`: telefono kortelių etiketės skaičiuoja rowspan ir colspan (12 t. TC buvo rodoma kaip BB). `HJ`: nutrūkus hist.json prašymas kartodavosi ~700 kartų per 5,5 s, dabar 2 ir mygtukas. Paieška: „lentelė“ pirma lygos lentelė, tikslus vardas prieš panašų.

## 2026-12-29: 20 turas prasidėjo (gyvas atnaujinimas)
- **`redo.py --be-linijos`**: turui prasidėjus, kai po paskelbtos linijos dar buvo mainų ar traumų. Perskaičiuoja prognozes, patarimus, kapitono planą, savininkus ir kreditus, o `odds.history`, `x5.markets`, `x5.lines` ir `x5.ptop` palieka. Leisti PRIEŠ `live.py`, kai `d.live` tuščias.
- **Praleistas žaidėjas**: Dain Dainja (BAR, F) žaidė 18 ir 19 ture (2 ir 51,5 FPTS), bet svetainėje jo nebuvo, nes `el_stats.py` naujų žaidėjų neprideda. Po kiekvieno turo palyginti BN `playersSearchRecordsFromClient` sąrašą su svetaine (vardai skiriasi tik: Beaubois, Yildizli, McKissic, Rogkavopoulos, Carr, Onyema). Naujam: įrašas `free_agents`, pts ir min iš BN bei protokolo, tada `el_stats.py`, `redo.py`.
- **Mainai**: trūko 13 laisvųjų agentų ėjimų (12-24 iki 12-29) ir Kamenjas už Sorkiną (sujungta su Emilio ir Aideno 12-24 mainais). Kreditai = BN visoms 10 komandų. Klubai: Loyd OLY, German BAY.
- **Traumos** 12-29 18:45. `model3`: „Game-time“ = 50 %, „Ready“ su `back` = kitas turas = jau dvyliktuke, 100 %.
- **`live_pull.js` išbandytas tikrame ture**: užklausos veikia. BN komandų sumas ir žaidėjų FPTS pateikia tik baigus rungtynes, iki tol 0 ir tuščia. Skriptą galima paleisti be įklijavimo: `(0,eval)(await (await fetch('https://skuodastitas7-pixel.github.io/eurolygos-fantasy/tools/live_pull.js')).text())`.
- **`same.py` ir `audit.py 2/2` turo metu** rodo skirtumus nuo linijos prieš turą (gyva linija, užrakinti kapitonai): tai ne klaida, turo metu tikrina `live_state_test.py`. Jo „bandomasis laisvasis agentas nerodomas“ reiškia, kad testo žaidėjas nepatenka į pirmus 15 lentelės.
- **`tools/new_test.py`** (1–3 rungtynes sužaidę, 2016–2026 m.): atskiri svoriai MAE −0,056 (SE 0,014), be praėjusių sezonų −0,185 (SE 0,028), bet prisijungusiems po 8 turo −0,039 (SE 0,038) ir nuokrypis didesnis (+0,29 → +0,64). NETAIKYTA dabar; verta įjungti kito sezono 1–8 turams.
- `MKT`: Olympiacos sumų dėsningumas pašalintas (statymų skill 12-28 laiko neutraliu). `refs.next`: 20 turo brigados. Ekspertai: 20 turas.
- **Vieta pagal vidurkį tik nuo 3 rungtynių** (žaidėjo puslapis, analizė, Reitingas: 1–2 rungtynes sužaidę sąrašo gale). Dainja su 2 rungtynėmis buvo 2 iš 318.
- `avg_check.py` ir `audit.py duomenys` turo metu įskaito gyvus FPTS (BN vidurkis jau su jais).

## 2026-12-30: 20 turo pirma diena (5 iš 10 rungtynių, gyvas atnaujinimas)
- **Sudėtis, keista tarp žaidimo dienų**: BN turo suma skaičiuojama pagal vietą žaidžiant (`playedAsCardIdentifier`, `playedAsCaptain`), o turui pasibaigus pagal galutinę sudėtį (`cardIdentifier`, `captain`; 1–19 t. taip sutampa visos komandos, pvz. Titas 17 t.: Bryantas pirmą dieną kapitonas, galutinai suolas ×0,5). `live_pull.js` dabar paima abu, `live.py`: `pts` = BN, `cur` = jau surinkti taškai pagal dabartinę sudėtį (tik jei skiriasi), eilutės ir `live_odds` pagal dabartinę. Be to assert sustodavo 6 komandoms, o Dovydo laukiama suma būtų 204 vietoj 173 (dvigubas kapitonas).
- **`tools/lock.py`** (`injuries.lock`): jau žaidusių klubų turo prognozė lieka kaip prieš rungtynes (`p.ph` ir „prognozė prieš faktą“ nesikeičia), o 21+ turai skaičiuojami žinant, kas žaidė. Eiga: lock.py raw.txt box.txt → traumų įrašai → `redo.py --be-linijos` (atšaukus gyvą turą ir nieko nepakeitus, rezultatas sutampa su ankstesniu) → live.py. `stale.py` užrakintų netikrina.
- **„Ready“ 100 % → 85 %** (`tools/ready_test.py`): 12–20 t. žaidė 30 iš 41 (be 13 turo 28 iš 33). 20 t. Key, Mitoglou ir Silva buvo dvyliktuke, bet nežaidė. Kas traumų sąraše tik dėl poilsio vietinėje lygoje (Hifi), į sąrašą nekeliamas.
- 20 t. pirmos dienos prognozės: 111 žaidusių, MAE 6,15, nuokrypis −0,2.
- Traumos BN 12-30 09:48 ir Eurohoops 12-30; mainų ir ėjimų po 12-29 nėra, kreditai = BN; Instagram naujų įrašų nėra; statymų skill Eurolygos skaičiai (`MKT`) nepasikeitė. BN vidurkiai 312 iš 312.
- `test_live.py` turo metu „prieš startą nesutampa su paskelbta“ (2) yra dėl --be-linijos, ne klaida. `ai_test.py` turo metu lūžta ties captain_plan.steps: leisti su duomenimis be gyvo turo. `audit.py 1/2` „vidurkis nesutampa“ klubų ir analizės puslapiuose: ten vidurkis iš baigtų turų.

## 2026-12-31: po 20 turo (pilnas atnaujinimas)
- Turas baigtas 12-30 vakare, užbaigta tą pačią naktį: fin.py, el_stats.py, redo.py, traumos (BN 12-30 20:57, ref = 21; antros dienos klubams 20 turo praleidimas įrašytas iš protokolų), apžvalga. Mainų ir ėjimų po 12-29 nėra, kreditai = BN. BN vidurkiai 313 iš 313.
- **Lažybos `kind: 'f4'`** (Titas prieš Vakarį, Real Finaliniame ketverte, +45 / −30 €): `el_stats.final4` iš tų pačių 20 tūkst. sezono simuliacijų, įkrintamosios 7–10 vietoms ir ketvirtfinaliai iki 3 pergalių; `x5.sim.f4`, `bets_open[].lose` = kiek pralaimėtų pirmasis. Atskiras atsitiktinių skaičių šaltinis, kitos `sim` reikšmės nesikeičia. Real 21,6 %.
- **raw.json fin.py iš Eurolygos feed**: bx galima sudaryti iš `box.json` (el_pull OUT1), live.euroleague.net nereikia. BN pažangios statistikos eilė `adv`: pir, usage, ts, ast %, orb %, drb %, stl %, blk %, tov %, net_rating_ind, fouls_received, time_played.
- **Prognozės**: 20 t. žaidusių 221, MAE 6,37, nuokrypis +0,77 (12–19 t. MAE 6,14–7,17); visi žaidėjai kartu laukta 7,32, gauta 7,32. „Expected“ žaidė 8 iš 11, „Game-time“ 0 iš 2, „Uncertain“ 2 iš 40.
- **Išbandyta ir ATMESTA**: startas penkete ir minučių pokytis paskutinėse rungtynėse kaip liekanos požymis (12–20 t., tikrinta 15–20 t. mokant tik iš ankstesnių, n 1246): ΔMAE 0,000 (SE 0,009).
- **Prognozių puslapis „Laimėti turą“** prieš turą buvo skaičiuojamas atskira 4000 bandymų simuliacija ir 4 komandoms skyrėsi 1 % nuo Koeficientų. Dabar visada `oddsNow()`. Rado `live_state_test.py` (būsena „pries“).
- `fin_test.py`: gyvo turo kortos iš data.json pašalinamos prieš bandymą. `live_state_test.py`: bandomojo laisvojo agento formos riba plečiama, jei tinkamo nėra. „bandomasis laisvasis agentas nerodomas“ ne klaida.
- 21 turo ekspertų patarimų ir teisėjų dar nėra. dom.py: vietinių lygų rungtynių po turo dar nebuvo, prieš 21 turą pakartoti (`dom.py`, tada redo.py).

## 2026-12-31 vakaras: tarp turų (21 turas sausio 6–8 d.)
- **Kompiuteris atsijungęs**, integruotos naršyklės nėra; debesies naršyklę blokuoja ir fantasy.basketnews.com, ir basketnews.com („Your request was blocked“), Instagram prašo prisijungti. Todėl NEPATIKRINTA: mainai ir FA ėjimai po 12-30, kreditai, BN vidurkiai, Instagram, vietinių lygų rungtynės (dom.py). Padaryti kitą kartą.
- Traumos: BN 12-31 07:52 per WebFetch (dviem dalimis, offset 70000), palyginta su visais įrašais. Pakeista: Casarin Out, `back` 22; Giffey pridėtas; Dorsey tekstas (PAOK, 2,5 mln. eurų išpirka). BN eilučių apie Hunter, Akobundu-Ehiogu ir Lo neėmėme: mūsų įrašai naujesni (20 turo protokolai).
- Naujienos: Barça ruošiasi atleisti Sekuličių (oficialiai dar nepaskelbta), kandidatas Galbiati; Vezenkov 20-as turo MVP.
- **Išbandyta ir ATMESTA** (`tools/oppout_test.py`): varžovo praleidžiančių žaidėjų FPTS suma kaip požymis. 2016–2026 m., n 45 573: +0,06 FPTS už 10 trūkstamų FPTS, ΔMAE +0,0003 (SE 0,0004).
- 21 turo ekspertų patarimų ir teisėjų dar nėra; `MKT` (12-30) nepasikeitė.

## 2027-01-01: tarp turų (21 turas sausio 6–8 d.)
- **Naršyklė vėl veikia, patikrinta viskas, kas gruodžio 31 d. liko**: BN vidurkiai 313 iš 313, 20 turo FPTS be pataisų, kreditai = BN visoms 10 komandų, Instagram naujų įrašų nėra, vietinių lygų rungtynių po 20 turo dar nebuvo (dom.py tuščias).
- **Mainai** 12-31 13:03: Dovydas atidavė Ndiaye, Saric, Kabengele, gavo Vezenkov, Evbuomwan, Jekiri (Tadas), be kreditų. Nauja grupė `round: 21`, „Po 20 turo“.
- **Traumos**: BN ataskaita nepasikeitė nuo 12-31 07:52, palyginta visa. Pakeista pagal kitus šaltinius: Campazzo Out, `back` 24 (ABC 4–6 sav., NewsIT apie mėnesį, in.gr 6–8 sav.; klubas termino neskelbia), patikslinti Hayes-Davis, Yabusele, Baldwin, Akobundu-Ehiogu tekstai. eurofantasyhoops 01-01 „Uncertain → Out“ masiškai pakeista be priežasčių ir datų, neperimta.
- **Išbandyta ir ATMESTA** (`tools/coach_test.py`): trenerio keitimas sezono eigoje. 25 keitimai 2017–2026 m., per 6 rungtynes +0,90 FPTS (SE 0,38), silpni klubai be keitimo +0,51 (SE 0,17), skirtumas 0,40 (SE 0,42). Didesnis svoris rungtynėms po keitimo: ×2 ΔMAE −0,045 (SE 0,022, be klasterių), ×3 −0,043 (SE 0,037): per maža. Keitimų datos apytikslės, iš žinių, šaltiniais netikrintos.
- `live_state_test.py` „tadas sena prognozė 144,3“: atsitiktinis sutapimas su kita lentelės reikšme (sudėties vertė), ne klaida.
- Pasikartojantis žingsnis: dom_pull.js Sofascore skirtuke ID gali pasiimti pats iš skuodastitas7-pixel.github.io (data.json + hist.json), įklijuoti nereikia; trunka ~100 s.
- Juostos žyma „Trauma“ dabar tik pagal rodomą pirmą naujienos sakinį, ne visą tekstą.
- 21 turo ekspertų patarimų ir teisėjų dar nėra; prieš turą pakartoti dom.py ir redo.py.

## 2027-01-02: 20 krypčių tyrimas, įgyvendinti 6 pasiūlymai
- **Traumų žymos**: `p.status` vienintelis šaltinis `el_live.inj_status` (kviečia `redo.statuses` ir `fin.finish`); nėra įrašo ar „Pasiruošęs“ = null. Žymų be įrašo 14 → 0, kitokių 34 → 0, `stale.py` tikrina. `absences()` ir `injuries()`: 0 min. = praleista, klaidingų grįžimų 41 → 0, praleista 300 → 309. „Grįžta po traumų“ 1 → 6.
- **Nukeltos rungtynės (OLY–PBB, 23 t. → 01-26)**: lygos taisyklė (vartotojas patvirtino 01-02; BN 2025-26 m. 30 turo straipsnyje taip pat): žaidėjas tame ture gauna savo sezono vidurkį, ne 0. `model3.PPD_RULE = 'avg'`, `el_live.ppd`, `proj_meta.ppd`. Ar vidurkį gauna ir traumuoti, nežinoma (modelis duoda; dabar tai tik laisvieji agentai, komandų nekeičia). Komandų 23 t.: Vakaris 159,28 → 167,30, Dovydas 170,68 → 174,33, Titas 159,95 → 156,64. Emilio Bench Boost 38 → 23 t. Pirmas siūlymas (0 taškų, Dovydas 138,34) buvo klaidingas.
- **fin.py po 23 turo**: protokolo laukiama tik iš ne nukeltų rungtynių; BN taškai rašomi į lineups, cnt ir `p.ppd[23]`, o pts ir min lieka tušti. Vėlesnį protokolą `el_stats.late` įrašo tik į klubų duomenis. Patikrinta imituotais duomenimis (`fin_test.py`).
- **Datos be metų**: `mdKey` (index.html) ir `credits.py md`: sausis po gruodžio. Mainų balansai nepakito.
- **Mainų skaičiuoklė**: patikimumas pagal pd / √k (k už k). Brier ×1000 −6,3 (SE 0,5).
- **Triple Captain (slot T)**: `managerProfile`, `recordHunt` (113 → 123), `pageNews`, `srSmart` (188 → 200 iš 200), `teamLive`; 6th man klaida be Bench Boost turų.
- **Paieška**: klubo traumos, žaidėjo rekordas (bendrapavardžiai visi), „mano ...“; `search_test.py`.
- **Patikros**: `audit.py` grąžina klaidos kodą ir tikrina „Optimalią sudėtį“; 15 tuščių catch → `enhErr`; `mut_test.py` reikia 8765 serverio.
- **Nepriklausoma peržiūra** rado ir ištaisyta prieš publikuojant: 23 t. kapitono žingsnis 01-26 (8 iš 10 komandų), gyvo turo „dar žais“ nukeltiems, „Grįžta į rikiuotę“ po nukelto turo, „Kiek atnešė“, nutekėjimas `project(cut)` nukeltam turui (30 iš 32 žaidėjų), klubas pagal turą (`p.cl`). `live_state_test.py nukeltos`: 175 patikros. 4 seni `live_state_test.py` neatitikimai yra ir senoje versijoje.
- `crawl_dist.py 1280` „protokolas nukirptas“ elg-2026-132: pamatuota per anksti (po 2,5 s 926 = 926), ne klaida.

## 2027-01-02 vidurdienis: tarp turų (21 turas sausio 6–8 d.)
- **Mainai** 01-01 17:30 (pirmieji sausio, datų tvarka per Naujuosius veikia): Dominykas atidavė Horton-Tucker, Nkamhoua ir 100 kr., gavo Hayes-Davis ir Mills (Dovydas). Kreditai = BN visoms 10 komandų (Dominykas 340, Dovydas 100).
- **Traumos** (BN 01-02, visa lentelė iš naršyklės): Baldwin Jr. ASV klube (`cl` 1–20 t. CZV), Hunter ne paraiškoje, Akobundu-Ehiogu išnuomotas (`kind: season`), 8 nežaidžiantys trenerio sprendimu „Abejotinas“ (tikimybė lieka 8–10 %). Neperimta: Campazzo „Uncertain“ ir Dorsey „Doubtful“ (mūsų šaltiniai tikslesni). „Ready“ sąraše tik 20 ture žaidę: nekeliami.
- BN vidurkiai 312 iš 312, 20 t. FPTS be pataisų, Instagram be naujų įrašų, `dom.py` tuščias (vietinių lygų rungtynių po 20 t. dar nebuvo). `MKT` skaičiai statymų skill'e nepasikeitė.
- Prognozių bandymai šios dienos ryte: pirma rungtynė po pertraukos, Elo dvikovoms, savo grįžimo išėmimas, visi atmesti (idejos.md).
- 21 turo teisėjų ir ekspertų patarimų dar nėra; prieš turą pakartoti dom.py ir redo.py.
