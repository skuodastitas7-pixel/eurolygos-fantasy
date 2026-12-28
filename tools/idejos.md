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
- 12-28: 30+ priedas kapitono pagalbininko rikiavime +0,03 FPTS (SE 0,04), naudos neduoda.
- Kapitonas: sezono vidurkis, forma 3, 30+ tikimybė, be varžovo. Sudėties rikiavimas: vidurkis, forma 5, minutės, mišiniai.

## Įgyvendintos (12-25–12-27, išsamiai LOG.md)
- 12-27 „darom visus 20“: visi 20 krypčių radiniai (1a–20c, žr. LOG.md 4 paketus), išskyrus žemiau „Kiti kandidatai“. Trumpai: kitų 5 turų prognozė, grįžimo turai ir kreivė, mainų nauda iš visų turų, vėlesnių turų tempas, kapitono praradimai viena taisykle, drafto savininkai, fin.py, mut_test, klubų reitingai ir istorija, turo metu oddsNow, vienodi mainai ir kreditai, AI įrankiai, telefono ir planšetės vaizdai, paieška su linksniais, kontrastas ant gradientų, Esc ir klaviatūra, greitis.
- Grįžimo po traumos kreivė, 30+ tikimybės ir ribos, kapitono planas prieš turą ir turo metu, kortų vertė, laisvųjų agentų, mainų ir sudėties patarimų patikimumas, viena traumų lentelė, vienas laisvųjų agentų sąrašas, 10 Analitikos grupių, pasirinkimo laukeliai telefone, mainų skaičiuoklė telefone, AI su svetainės patarimais, same.py, cap_live_test.py, ai_test.py.

## Pasiūlyta
12-28 (20 krypčių ciklas po 19 turo; matavimai pakartoti orkestratoriaus, laukia vartotojo pasirinkimo):
1. **0 minučių turas = nežaidė** (model3 `missed_streak`, `played_last`). Po 0 min. turo kitame žaidė 39 % (n 152), svetainė rodo 100 %. Į priekį MAE -1,72 (SE 0,19), Brier -0,359 (SE 0,066); visi žaidėjai MSE -0,179 (SE 0,080). Tarp komandų žaidėjų tik 6 atvejai, žaidė 5: jiems neįrodyta (dabar toks tik T. Jones, Dominykas). Lygio e nekeisti (forma be 0 min. rungtynių blogiau +0,26, SE 0,07).
2. **Gyvas turas**: klubų FPTS dalijami iš rungtynių su jau naujais rezultatais (`analysis`: po 1 dienos klaidingi 10 iš 20, po turo 20 iš 20, iki -7,7); Eurolygos lentelės prognozė lieka prieš turą (Dubajus top 6 69,1 %, turi būti 85,4 %; live.py nekviečia `el_stats.sim`); galios reitingas persirikiuoja (`powerTable` ima gyvą advice.next).
3. **Pažymiai**: trenerio mainų balas su atšauktais mainais (`tradeNet`: Vakaris -1253, tikra +731,7; Dovydas +879, tikra -775); turo pažymys (`roundGrades`) 25 % iš neminimų žaidėjų gavimo taškų, lygiosios pagal vietą lentelėje, „geriausiai sudėliojo“ ne tas 11 iš 19 turų (19 t. rašo Martynas 94,1 %, Tadas 100 %).
4. **Žaidėjų statistika**: dvitaškiai p.bs nesutampa su taškais 190 iš 312 žaidėjų (15-18 turuose įskaityti tritaškiai; Bonga 58 %, tikra 47 %); klubą pakeitusių Butler, Baldwin, Silva senos rungtynės priskirtos naujam klubui (HTA 143,1, tikra 135; 11 iš 20 klubų vieta kita).
5. **Paieška ir nuorodos**: 16 iš 50 meniu pavadinimų paieška neranda savo puslapio (9 visai tušti, tarp jų „Mano komanda“, „Tvarkaraštis“); „Tito mainai“ tipo užklausos tuščios 60 iš 60; telefone 26 iš 50 nuorodų į skiltį palieka ją suskleistą (`srScroll`, `sectOpen`).

## Kodo sklandumas
Pasiūlyta 12-28: 6. Dvi funkcijos `plRow` tuo pačiu vardu sugadino Žaidėjai > Lentelė (130 „[object Object]“, 1 eilutė vietoj 13, 13 langelių vietoj 22); patikros mygtukų nespaudžia, o `enhanceView` 7 tušti catch ir stale.py, ai_test, cap_live_test, crawl be klaidos kodo klaidas nutyli.

## Kiti kandidatai
- Laisvųjų agentų patarimai iš visų likusių turų (12-27: 1,9 SE, netaikyta; pakartoti po ~25 turo).
- 14 ir 5–6 turų apžvalgų skaičiai prieš BN pataisas (autoriaus tekstas, tik vartotojui sutikus).
- Mainų skaičiuoklės turo stulpelis turo metu be jau surinktų taškų (neaišku, nuo kurio turo galioja mainai).
- „Nežais neribotą laiką“ vėlesni turai 60 %, faktas po 1–3 turų 15–20 % (maža imtis).
- Tamsiame režime kortelių pozicijos užrašas 3,4–4,0 kontrasto.
- 12-28 ciklas (subagentų matavimai; * = pakartota orkestratoriaus):
  - *Kortų kalendoriaus „Sudėtis“ be 1,0561 ir pakeitimų: 190 iš 190 langelių, vid. -16,7 (redo.advice: rows.v = advice.per).
  - *„Virš prognozių“ su kortų taškais: 6 iš 10 vietų kitokios, 15 ir 19 t. ne ta nuvylusi ar nustebinusi komanda (`luckRows`, `surpriseSection`).
  - *Rinkos indeksas su atšauktais mainais (Valančiūnas 9, tikra 4).
  - *Turo laikraščio „Rinka“ rodo 1 ir 2 turų mainus (`pageNews` slice(-2)); „Dabar žaidžia geriau“ 33 seniai nežaidžiantiems; Eurolygos lygiųjų paaiškinimas pasenęs; „100 % niekas nepasieks“ (pasiekta 2 iš 190).
  - AI: neatpažintas klubas ar savininkas tyliai grąžina visus (Barcelona = 342); trade_eval netikrina savininko, spėja pavardę, patikimumas iš kito testo.
  - Šiemet nežaidę vėlesniems turams 93 % (faktas 10-22 %); „Nežais“ be termino 21 turui 55 vietoj 47 %.
  - Istorija: sezonų lentelėse trūksta rungtynių (04/05-06/07), 16/17 FPTS -1,96, geriausias sezonas Tomasevic 45,15; 151 žaidėjas dviem įrašais.
  - data-x.json prašymui nutrūkus 13 iš 36 puslapių neatsidaro (`needX`, xErr); elg-, elc- be reikalo laukia data-x (-2 s lėtame ryšyje).
  - Planšetėje atidarytos skilties lentelės nepritaikomos (768 px 33 iš 125); telefone nukirpti dvikovų vardai 10 iš 10 ir vaidmuo prie rungtynių 59 iš 60; grafikų tekstas 4-5 px; fokusas dingsta perpiešus; savininkų vardai po grafikais 1,8 kontrasto.
  - Pozicijų stiprumas skiriasi puslapiuose 29 iš 30; kapitono „stabilus“ ir „rizikingas“ tam pačiam; du PIR žaidėjo puslapyje (145 iš 306); pažangi statistika tik iš vieno klubo.
  - Dubliai: „Raiščio sąskaita“, trys „Geriausios prognozės“, „Serijų kalendorius“, „Kortų laiko juosta“.
  - stale.py nemato pamirštų traumų ref, dom.r, apžvalgos; atnaujink skill'e nėra dom.py žingsnio.
  - 28 nekviečiamos funkcijos (24,5 KB šaltinyje, dist nesikeičia).
  - Kreditų patarėjo stulpelis „Siūlyti“ laisvųjų agentų puslapyje (visoms 15 eilučių „8, 2-20“), prieštarauja vartotojo atmetimui.
  - Apžvalgų 7 idealios sudėties skaičiai kitokie nei hindsight (tik vartotojui sutikus).
