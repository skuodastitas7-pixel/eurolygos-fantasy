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
- Kapitonas: sezono vidurkis, forma 3, 30+ tikimybė, be varžovo. Sudėties rikiavimas: vidurkis, forma 5, minutės, mišiniai.
- 12-28: minučių perskirstymas pagal tuometinį klubą MSE −1,93 (SE 1,14, n 107), naudą duoda vienas klubas.

## Įgyvendintos (12-25–12-27, išsamiai LOG.md)
- 12-27 „darom visus 20“: visi 20 krypčių radiniai (1a–20c, žr. LOG.md 4 paketus), išskyrus žemiau „Kiti kandidatai“. Trumpai: kitų 5 turų prognozė, grįžimo turai ir kreivė, mainų nauda iš visų turų, vėlesnių turų tempas, kapitono praradimai viena taisykle, drafto savininkai, fin.py, mut_test, klubų reitingai ir istorija, turo metu oddsNow, vienodi mainai ir kreditai, AI įrankiai, telefono ir planšetės vaizdai, paieška su linksniais, kontrastas ant gradientų, Esc ir klaviatūra, greitis.
- Grįžimo po traumos kreivė, 30+ tikimybės ir ribos, kapitono planas prieš turą ir turo metu, kortų vertė, laisvųjų agentų, mainų ir sudėties patarimų patikimumas, viena traumų lentelė, vienas laisvųjų agentų sąrašas, 10 Analitikos grupių, pasirinkimo laukeliai telefone, mainų skaičiuoklė telefone, AI su svetainės patarimais, same.py, cap_live_test.py, ai_test.py.
- 12-28–12-29, „darom visus 20“, 4 paketai (skaičiai LOG.md): 0 min. = nežaidė, nežaidę šiemet, „Nežais“ be termino; kortų kalendorius, palyginimai be kortų, trenerio ir turo pažymiai, rinkos indeksas be atšauktų mainų, pozicijų stiprumas, kapitono pagalbininkas, Kreditų patarėjas pašalintas; dvitaškiai, klubą pakeitę žaidėjai, PIR, istorijos sezonai ir dvigubi įrašai, stale.py; gyvas turas, laikraščio mainai, forma, paaiškinimai, Klausk AI įrankiai; paieška, nuorodos į skiltis, lentelių plotis, grafikai telefone, kontrastas, klaviatūra, nutrūkęs ryšys, dubliai, nekviečiamos funkcijos.

## Pasiūlyta
Nieko nelaukia.

## Kodo sklandumas
Įgyvendinta 12-28: Dvi funkcijos `plRow` tuo pačiu vardu sugadino Žaidėjai > Lentelė (130 „[object Object]“, 1 eilutė vietoj 13, 13 langelių vietoj 22); patikros mygtukų nespaudžia, o `enhanceView` 7 tušti catch ir stale.py, ai_test, cap_live_test, crawl be klaidos kodo klaidas nutyli.

## Kiti kandidatai
- Laisvųjų agentų patarimai iš visų likusių turų (12-27: 1,9 SE, netaikyta; pakartoti po ~25 turo).
- 14 ir 5–6 turų apžvalgų skaičiai prieš BN pataisas (autoriaus tekstas, tik vartotojui sutikus).
- Mainų skaičiuoklės turo stulpelis turo metu be jau surinktų taškų (neaišku, nuo kurio turo galioja mainai).
- „Nežais neribotą laiką“ vėlesni turai 60 %, faktas po 1–3 turų 15–20 % (maža imtis).
- Tamsiame režime kortelių pozicijos užrašas 3,4–4,0 kontrasto.
- Apžvalgų 7 idealios sudėties skaičiai (15, 16, 17, 19 t.) kitokie nei sudėčių analizėje: tik vartotojui sutikus, autoriaus tekstas.
- 0 min. taisyklė komandų žaidėjams: tiesiogiai tik 6 atvejai (žaidė 5), pritaikyta pagal artimą grupę (>= 10 min., n 72). Pakartoti po ~25 turo.
