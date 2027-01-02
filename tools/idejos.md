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

- 2027-01-02, visi 6 pasiūlymai (skaičiai LOG.md): traumų žymos iš vieno šaltinio ir 0 min. = praleista; nukeltų rungtynių žaidėjams sezono vidurkis (OLY–PBB, 23 t.) ir turo užbaigimas be jų protokolo; mainų datos per Naujuosius ir patikimumas pagal √k; Triple Captain turai visur; paieška (klubo traumos, žaidėjo rekordas, „mano ...“); audit.py klaidos kodas ir enhErr.

## Pasiūlyta
Nieko nelaukia.

## Kodo sklandumas
Įgyvendinta 12-28 (enhErr, dvi plRow) ir 01-02 (audit.py klaidos kodas, 15 tuščių catch).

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
