# Svetainės idėjų žurnalas
Skaito kiekvienas idėjų subagentas, pildo orkestratorius (skill'as svetaines-idejos). Skaičiai ir testai: tools/LOG.md.

## Išvada iš pasirinkimų
- TINKA: tikslesni skaičiai, patikrinti testu su šio sezono duomenimis; klaidų ir prieštaravimų taisymas; pasikartojančių skilčių sujungimas; trumpesni, greitesni puslapiai telefone; patarimai su nurodytu patikimumu; automatinės patikros.
- NETINKA: nauji valdikliai, laikmačiai, ženkleliai, žaidimai, gidai; skilčių perdėliojimas pagal mūsų nuomonę apie svarbą; žaidėjų sąrašų rikiavimo keitimas; skaičių slėpimas.

## Atmesta vartotojo (niekada nesiūlyti, nei artimų)
- Pirmo apsilankymo gidas; sudėčių užrakinimo laikmatis; sezono apdovanojimai; tarpusavio dvikovų lyga; spėjimų lentelė; rungtynių kortelės laiko įrankis; keitimų skaičiuoklė; duomenų šviežumo ženklelis; momentinis mainų pažymys; traumų sąrašo pokyčiai; prognozės intervalo rodinys kaip nauja skiltis.
- Žaidėjų sąrašų rikiavimas pagal prognozę vietoj vidurkio (12-26).
- Mano komandos puslapio tvarka pagal svarbą (12-27).
- Patarimai, kiek kreditų siūlyti už laisvąjį agentą; pinigų tikėtina vertė (EV) prizams.

## Negalima
- BN prisijungimai ar veiksmai narių vardu, Instagram vidinis API, blokavimų apėjimas, vartotojo el. paštas, BasketNews kritika, ilgasis brūkšnys, nauji artefakto failai (511 iš 512), KU lyga.

## Patikrinta ir atmesta testu (nekartoti iki ~25 turo, nebent su naujais duomenimis)
- Centrų prognozių didinimas, mažesnė namų nauda, žvaigždžių didinimas, komandų žaidėjų ×1,08, komandos daugiklis atskirai, varžovo gynyba prieš poziciją, minučių tendencija, favorito priedas, dviguba savaitė, klubo keitimas, dvikovų šansų didinimas.
- 12-27: komandos žaidėjų tikimybė 0,87 (komandos MAE +2,51 SE 0,78); proveržio žaidėjai; naujo klubo ar be praėjusio sezono priedai; startas ar suolas pagal vietą; laisvųjų agentų vertės priedai; greitesnis atsitiktinių skaičių generatorius (-53 ms SE 64).
- 01-01: trenerio keitimo priedas ir didesnis svoris rungtynėms po keitimo (+0,40 SE 0,42 prieš silpnus klubus be keitimo).
- 12-31: varžovo praleidžiančių žaidėjų suma (ΔMAE +0,0003, n 45 573).
- 12-28: 30+ priedas kapitono pagalbininko rikiavime +0,03 FPTS (SE 0,04), naudos neduoda.
- 2027-01-02: mažesnė prognozė pirmai rungtynei po pertraukos (šis sezonas −0,102, SE 0,101; su nežaidusiais blogiau; 2019–2026 m. −0,319, SE 0,026, todėl kartoti po ~25 t.); Elo prieš modelį dvikovose (Brier +0,0007, SE 0,0043); savo grįžimo išėmimas iš minučių daugiklio (MSE −0,16, SE 0,08, su bendru daugikliu −0,04).
- Kapitonas: sezono vidurkis, forma 3, 30+ tikimybė, be varžovo. Sudėties rikiavimas: vidurkis, forma 5, minutės, mišiniai.
- 12-28: minučių perskirstymas pagal tuometinį klubą MSE −1,93 (SE 1,14, n 107), naudą duoda vienas klubas.

## Įgyvendintos (12-25–12-27, išsamiai LOG.md)
- 12-27 „darom visus 20“: visi 20 krypčių radiniai (1a–20c, žr. LOG.md 4 paketus), išskyrus žemiau „Kiti kandidatai“. Trumpai: kitų 5 turų prognozė, grįžimo turai ir kreivė, mainų nauda iš visų turų, vėlesnių turų tempas, kapitono praradimai viena taisykle, drafto savininkai, fin.py, mut_test, klubų reitingai ir istorija, turo metu oddsNow, vienodi mainai ir kreditai, AI įrankiai, telefono ir planšetės vaizdai, paieška su linksniais, kontrastas ant gradientų, Esc ir klaviatūra, greitis.
- Grįžimo po traumos kreivė, 30+ tikimybės ir ribos, kapitono planas prieš turą ir turo metu, kortų vertė, laisvųjų agentų, mainų ir sudėties patarimų patikimumas, viena traumų lentelė, vienas laisvųjų agentų sąrašas, 10 Analitikos grupių, pasirinkimo laukeliai telefone, mainų skaičiuoklė telefone, AI su svetainės patarimais, same.py, cap_live_test.py, ai_test.py.
- 12-28–12-29, „darom visus 20“, 4 paketai (skaičiai LOG.md): 0 min. = nežaidė, nežaidę šiemet, „Nežais“ be termino; kortų kalendorius, palyginimai be kortų, trenerio ir turo pažymiai, rinkos indeksas be atšauktų mainų, pozicijų stiprumas, kapitono pagalbininkas, Kreditų patarėjas pašalintas; dvitaškiai, klubą pakeitę žaidėjai, PIR, istorijos sezonai ir dvigubi įrašai, stale.py; gyvas turas, laikraščio mainai, forma, paaiškinimai, Klausk AI įrankiai; paieška, nuorodos į skiltis, lentelių plotis, grafikai telefone, kontrastas, klaviatūra, nutrūkęs ryšys, dubliai, nekviečiamos funkcijos.

## Pasiūlyta
2027-01-02 (20 krypčių; matavimus pakartojo ir orkestratorius):
1. **Traumų žymos**: žyma imama iš seno `p.status`, ne iš `p.inj`. 14 iš 343 žaidėjų be įrašo, su 100 % ir žaidę 20 ture, turi žymą (Walker IV, Rhoden, Cordinier, E. Ndiaye „Nežais“), dar 34 žyma kitokia nei sąraše. `missing()` skaičiai: Emilis 3 (turi 2), Aidenas 1 (turi 2). Kartu: `absences()` ir `el_stats.injuries()` 0 min. laiko grįžimu (41 klaidingas grįžimas, praleista 300, turi 309); `pageInsights` „Grįžta po traumų“ 1 iš 6. Patikra: stale.py status ir inj.
2. **OLY–PBB (23 t.) perkelta į 01-26**: `model3` 23 turui duoda pilną prognozę 12 žaidėjų, 8 komandoms per daug 0,9–32,3 FPTS (Dovydas 170,68 → 138,34), Vakario Bench Boost 23 → 36 t. `fin.py boxes()` po 23 turo sustotų (`protokolų 9`), `stale.py` laukia 10*R. Prieš taisant BN taisyklėse patikrinti, ar perkeltų rungtynių taškai vėliau įskaitomi.
3. **Mainų vertinimas**: (a) `tradeTree()` ir `credits.py run()` datas be metų lygina kaip tekstą, „01-03“ < „12-31“, todėl pirmas sausio ėjimas 21 turo lange iškris iš grandinės; (b) `tcResult()` patikimumas išmatuotas tik 1 už 1: 4–7 FPTS skirtumui rašo 77 %, tikrai 2 už 2 70,3 % (SE 0,9), 3 už 3 64,7 % (0,8). Pataisa pd / √k: Brier ×1000 −6,3 (SE 0,5), už bendrą daugiklį geriau 2,5 (0,8).
4. **Triple Captain turai (slot T) praleidžiami**: `managerProfile` „Mėgstamiausias kapitonas“ 6 iš 10 klaidingi (Titas Bryant 6, turi 7), `recordHunt` kapitono rekordas 113, turi 123, `srSmart` „N turo kapitonas“ 12 iš 200 užklausų, `pageNews` „Turo didvyris“. Kartu: 6th man klaida su Bench Boost (`labCheck`, 22,75 FPTS, turi 0). Rado dvi kryptys nepriklausomai.
5. **Paieška**: „Žalgirio traumos“ rodo žaidžiančius (0 iš 94 traumuotų, 20 klubų), „Nunn rekordas“ rodo lygos turo rekordą (0 iš 320), „mano mainai“ ir dar 7 žodžiai tušti; Maccabi Tel-Aviv atpažįstama kaip Hapoel. Kopijoje pataisius 94 iš 94, 302 iš 320, tuščių 0.

## Kodo sklandumas
Įgyvendinta 12-28: Dvi funkcijos `plRow` tuo pačiu vardu sugadino Žaidėjai > Lentelė (130 „[object Object]“, 1 eilutė vietoj 13, 13 langelių vietoj 22); patikros mygtukų nespaudžia, o `enhanceView` 7 tušti catch ir stale.py, ai_test, cap_live_test, crawl be klaidos kodo klaidas nutyli.

Pasiūlyta 2027-01-02 (6): `audit.py` radęs klaidų baigiasi kodu 0 ir visai netikrina „Optimalios sudėties“ prognozių (sugadinus 10, rado 0; pataisius 10); 12 iš 12 puslapio užbaigimo žingsnių klaidų nutylima (15 tuščių catch → `enhErr`).

## Kiti kandidatai
2027-01-02 tyrimo likę radiniai (kiekvienas pamatuotas subagento, orkestratoriaus nepakartota):
- Koeficientai: „Sezono prizai“ 1 vietos koeficientas kitoks nei „Laimės lygą“ 8 iš 10 (Tadas 472, turi 540; `oddsX5`, `oddsOf`); turo metu lažybų top 3 tikimybė iš `markets.final`, ne `oddsNow()` (vid. 2,7 proc. p.).
- Žymos „Veikia“ be 2 SE: žvaigždžių didinimas (+0,005, SE 0,038), klubo lyderis nežaidžia (+0,44, SE 0,32) ir grįžta (+0,49, SE 0,42); `proj_meta.backtest3` sustojęs ties 19 turu.
- Klubo puslapio „verta statyti gynėjus“ (9 iš 20) prieštarauja testui: +0,29 (SE 0,50).
- `cntFor`: pakartotinai paimto agento taškai dukart, 5 iš 10 komandų (Titas 308, turi 251).
- `recordHunt`: Dainjai 7 % sumušti lygos rekordą, naudoti `proj.sd` (log-loss −0,019, SE 0,004).
- `labOnOff` „Kas laimi iš traumų“ poveikis per didelis: × r[8] (MSE −3,78, SE 1,01); `shiftSection` grįžęs atima minutes iš savęs (16 iš 24).
- „4+“ pražangos neįskaito 5 (Sestina 7, turi 10); pažangi statistika iš dalies rungtynių dėl dviejų vardų (Rogkavopoulos 6 iš 11, Warren, Duarte, Mills); drafto likutis „iš 12“ (Lukas, Aidenas); „iki 19 turo panaudota 21 iš 20“ kortų.
- Istorija: 60 % riba nuo ilgiausio kelio (563 sezonai be vietos, 12/13 MVP turi būti Baynes, ne Khryapa), AI sezono pirmas kitoks 4 iš 27; klubo lyderiai su perėjusiais žaidėjais (33 iš 89 klubų); klubo geriausi pasirodymai nepilni (5 iš 61).
- Gyvas turas: pradžios langelis po 1 dienos „Iki pradžios“; `todayBox` turui pasibaigus 17 iš 106; baigtas turas vadinamas prognoze 4 vietose.
- Dubliai: „Dažniausios sudėties klaidos“ = „Efektyvumas“, stulpelyje „Suolas“ ir kapitono klaidos; „Asmeniniai rekordai“ = „Vietos“.
- Vaizdas: telefone nukirpti vardai „Sudėtis ture“ (30 iš 130, 390 px) ir dvi 9 stulpelių lentelės be prognozės; kompiuteryje tuščias plotas komandos puslapyje (10 iš 10), „vid.“ užrašas ant stulpelių, `cols2` su viena skiltimi; Tab fokusas po lipniomis juostomis (20 iš 420), šviesių linijų kontrastas (6 iš 10), 22 laukeliai be vardo; linksniai prie skaičių (36 vietos).
- Greitis: Analitika laukia `data-x.json`, nors reikia 3 iš 17 skirtukų: −308 ms (SE 65), lėtu ryšiu −1731 (SE 100); kartu taisyti `labIndex`.
- AI: istorijoje neranda linksnių (0 iš 20); `trade_eval` sezono nauda kitokia nei skaičiuoklėje (vid. 0,26).
- `stale.py`: pastaba, kai `dom.e` tuščias prieš turą.
- Laisvųjų agentų patarimai iš visų likusių turų (12-27: 1,9 SE, netaikyta; pakartoti po ~25 turo).
- 14 ir 5–6 turų apžvalgų skaičiai prieš BN pataisas (autoriaus tekstas, tik vartotojui sutikus).
- Mainų skaičiuoklės turo stulpelis turo metu be jau surinktų taškų (neaišku, nuo kurio turo galioja mainai).
- „Nežais neribotą laiką“ vėlesni turai 60 %, faktas po 1–3 turų 15–20 % (maža imtis).
- Tamsiame režime kortelių pozicijos užrašas 3,4–4,0 kontrasto.
- Apžvalgų 7 idealios sudėties skaičiai (15, 16, 17, 19 t.) kitokie nei sudėčių analizėje: tik vartotojui sutikus, autoriaus tekstas.
- 0 min. taisyklė komandų žaidėjams: tiesiogiai tik 6 atvejai (žaidė 5), pritaikyta pagal artimą grupę (>= 10 min., n 72). Pakartoti po ~25 turo.
