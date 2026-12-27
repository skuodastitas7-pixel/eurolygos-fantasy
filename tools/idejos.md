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
- Kapitonas: sezono vidurkis, forma 3, 30+ tikimybė, be varžovo. Sudėties rikiavimas: vidurkis, forma 5, minutės, mišiniai.

## Įgyvendintos (12-25–12-27, išsamiai LOG.md)
- Grįžimo po traumos kreivė, 30+ tikimybės ir ribos, kapitono planas prieš turą ir turo metu, kortų vertė, laisvųjų agentų, mainų ir sudėties patarimų patikimumas, viena traumų lentelė, vienas laisvųjų agentų sąrašas, 10 Analitikos grupių, pasirinkimo laukeliai telefone, mainų skaičiuoklė telefone, AI su svetainės patarimais, same.py, cap_live_test.py, ai_test.py.

## Pasiūlyta
2026-12-27 (20 tyrėjų ciklas; visus šešis matavimus orkestratorius pakartojo pats):
1. **Kitų 5 turų prognozė** (19a): `proj.n5` yra paskutinių 5 rungtynių vidurkis (317 iš 317), bet agentų lentelėje, rikiavime „5 turams“, žaidėjų palyginime ir AI rodomas kaip 20–24 turų prognozė. Skirtumas > 3 FPTS 110 žaidėjų; Gabriel 18,5, Montero 23,9 (turi būti 0), Perrin 28,3 (6,8). Imti `proj.rr[0..4]` vidurkį. Tyrėjo testas į priekį: MAE 4,96 → 4,06, -0,90 SE 0,07 (/tmp/sv19/fwd.py).
2. **Grįžimas po traumos** (2a, 2b): 7 žaidėjams grįžimo turas per ankstyvas (Guduric 20→21, šiandien 10,2 FPTS vietoj 0), o nuo grįžimo turo duodama 93 %, faktas 63 % (n 41, 10 žaidėjų). Esama kreivė `ret_p` nuo grįžimo turo: log-loss -0,473 SE 0,161 (pagal turą), -0,766 SE 0,33 (pagal žaidėją).
3. **Mainų nauda iš visų turų** (5a): `credits.per_round` step=3 ima 7 iš 19 likusių turų; Emilis -1,01 → +1,43, Aidenas +1,03 → -2,28 (keičiasi laimėtojas), Vakaris +4,58 → +3,94.
4. **Turo metu skaičiai iš gyvos linijos** (18a, 18b): Mano komanda, komandos puslapis, Lentelė ir Patikra rodo šansus prieš turą; imitacijoje po 10/10 rungtynių laimėjęs Titas 15 % ir „trūksta 53,6“. Testas į priekį: MAE 32,4 → 20,7, -11,71 SE 2,37. Kartu: 69 iš 130 sudėčių žaidėjų 20 t. prognozė šalia 21 t. varžovo.
5. **Pasenę duomenys po mainų** (7a, 17b): drafto „Kur dabar“ sustojęs ties 14 turu, neteisingi 55 iš 128; `roster_avg` neteisingas 5 iš 10, vieta 3 iš 10. Skaičiuoti iš sudėčių ir tikrinti stale.py.

## Kodo sklandumas
2026-12-27 pasiūlyta:
6. **Turo užbaigimas nuo 20 turo** (17a, 5b): imituotame 20 ture panaudotos kortos neįrašomos (0 iš 2) ir vėl laisvos; gyvas Bench Boost sustabdo skriptą; `credits.py` nulūžta, kai ką tik išmainytas žaidėjas paleidžiamas dėl laisvojo agento (12 iš 17 praėjusių langų). Veikianti credits.py versija /tmp/sv5/w/tools/credits.py.

Kiti kodo radiniai (dar nepasirinkti): audit.py duomenų dalis nepagauna nė vieno iš 11 sugadinimų, su pataisa 9 (20c); same.py praleidžia 143 iš 798 pakeistų reikšmių, su pataisa 14 (20b); tests.py nutyli nulūžusį testą (20a); telefone (4x CPU) pirmas atidarymas 1737 → 846 ms, paieškos stabdymas 1170 → 311 ms (16a–c); lineup.py leidžia tik 1 centrą (4c).

## Kiti kandidatai
2026-12-27 (matavimai tyrėjų, prieš siūlant pakartoti):
- Skaičiai: laisvųjų agentų tikimybė vėlesniems turams 0,93 prieš faktą 0,81 (1a, MSE -0,75 SE 0,22); vėlesnių turų komandos tempas per žemas -11,1 → -1,9 (3a, pakartota: MAE -1,32 SE 0,58); „20 turo dvikovos“ rodo sezono šansus (3b); prizų kelias „Neįmanoma“ prie 10,2 % (3c); kapitono praradimai trimis būdais, lyga 1468 → 1639,5 (4a, pakartota); kapitono plane žaidėjas ne iš penketo (4b); mainų laimėtojai dviejuose puslapiuose skiriasi 12 iš 55 (5c); Yabusele kreivė (2c).
- Logika: klubų tempas 20 iš 20 skiriasi ir pratęsimai iškreipia reitingus (6a, 10c); minutės dviem būdais (6b); „Svyravimas“ dviem prasmėm (6c); Mainų puslapio kreditų balansas neteisingas 7 iš 10 (7b, likučio formulė pakartota); „kurie jose žais“ su 9 nežaidžiančiais (7c); klaidingi paaiškinimai koeficientuose ir lentelėje (9a), taisyklių pavyzdys iš 9, ne 19 turo (9b, pakartota), 4 tekstai (9c); tikėtinas penketas pagal paskutinius startus +0,454 SE 0,077 (10a); Eurolygos lygiųjų taisyklė (10b); klubo puslapyje du tvarkaraščiai, 47 iš 100 priešingas ženklas (8a); medalių lentelė ir kapitono kandidatai pasikartoja (8b, 8c); istorijos rekordai sustoję ties 13 turu, 76 klubų sezonai 0–0 (11a, 11b, pakartota); 14 ir 5–6 turų apžvalgų skaičiai prieš BN pataisas (11c, klausti vartotojo).
- Naudojimas: telefone mygtukai užstoja pavadinimą 8 iš 10 (360 px), protokole nukirptas Tšk. 68 iš 76 (12a, 12b), etiketė (12c); tuščias mygtukas rungtynių puslapyje 23 iš 23, tvarkaraštis planšetėje, dvikovų procentai (13a–c); paieška be linksnių 0 iš 385 → 376, klubai, bendrapavardžiai (14a–c); kontrastas ant gradientų 113 + 229 vietų (15a), Esc ir fokusas (15b), rikiavimas klaviatūra (15c).
- Procesas: rekordų medžioklė turo metu (18c); AI istorijos sezonas „2022/23“ tyliai duoda 26/27 (19b); AI įrankiai žada, ko negrąžina (19c).
