/* Gyvo turo duomenys. Paleisti BasketNews Fantasy skirtuke (https://fantasy.basketnews.com, tik skaitymas):
   1) įvykdyti visą failą su reikiamu turu paskutinėje eilutėje; po ~15 s `LIVE` turi tekstą, `LIVE_ERR` klaidą;
   2) išspausdinti gabalais `LIVE.slice(i, i + 6000)`, įrašyti į raw.txt, sutikrinti eilutę `H|`;
   3) python3 tools/live.py raw.txt data.json
   Tarp žaidimo dienų sudėtį pakeitus, BN turo suma dar skaičiuojama pagal vietą žaidžiant (playedAs*), o turui pasibaigus pagal galutinę sudėtį (cardIdentifier, captain; 1–19 t. taip sutampa visos).
   Eilutės: R|turas|data, T|id|komanda|dabar|prieš|kortos, P|id|vieta|C|vardas|FPTS|žaidė vietoje|C žaidžiant (sudėtys; komandos be P eilučių dar nepatvirtino sudėties),
   A|vardas|turo FPTS|sezono vidurkis (tik šį turą žaidę), G|namie|svečiai|laikas|1 baigta|rez.|rez. */
window.LIVE = window.LIVE_ERR = null;
(async function(ROUND){
  const LG = '6a7ae0128b647e038c999860', FL = '6aae45108da78092297b3664', fr = ROUND - 1;
  const gq = async q => { const r = await fetch('/backend/graphql', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({query: q})}); const j = await r.json(); if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 300)); return j.data; };
  const score = async n => { if (n < 0) return {}; const d = await gq(`{allFantasyTeamScoreRecordsFromClient(leagueId:"${LG}",fantasyLeagueId:"${FL}",fantasyRound:${n}){records{pointsTotal fantasyTeam{id title wildcards{identifier fantasyRound}}}}}`); const o = {}; d.allFantasyTeamScoreRecordsFromClient.records.forEach(r => o[r.fantasyTeam.id] = r); return o; };
  const cur = await score(fr), prev = await score(fr - 1), lu = {};
  for (const id of Object.keys(cur)){
    const d = await gq(`{fantasyTeamLineupRecordFromClient(fantasyTeamId:"${id}",fantasyRound:${fr},editMode:false){players{cardIdentifier captain playedAsCardIdentifier playedAsCaptain position player{id firstName middleName lastName health fantasy_pts(leagueId:"${LG}",fantasyRound:${fr},pointCalcSystem:"modern") team(leagueId:"${LG}"){team{abbreviation}}}}}}`);
    lu[id] = (d.fantasyTeamLineupRecordFromClient || {}).players || [];   // null: komanda šio turo sudėties dar nepateikė
  }
  const s = await gq(`{playersSearchRecordsFromClient(leagueId:"${LG}",fantasyRound:${fr}){records{id firstName middleName lastName f:fantasy_pts(leagueId:"${LG}",fantasyRound:${fr},pointCalcSystem:"modern") a:fantasy_pts(leagueId:"${LG}",pointCalcSystem:"modern")}}}`);
  const U = 'https://feeds.incrowdsports.com/provider/euroleague-feeds/v2/competitions/E/seasons/E2026/games/', T = {ZAL: 'ŽAL', VBC: 'VAL', KBA: 'BKN', FBT: 'FEN', VIR: 'VIRT', MIL: 'EA7'}, games = [];
  for (let c = 10 * (ROUND - 1) + 1; c <= 10 * ROUND; c++){ const g = (await (await fetch(U + c)).json()).data; games.push({code: c, home: T[g.home.tla] || g.home.tla, away: T[g.away.tla] || g.away.tla, at: g.date, done: g.status === 'result', hs: g.status === 'result' ? g.home.score : null, as: g.status === 'result' ? g.away.score : null}); await new Promise(z => setTimeout(z, 150)); }
  const nm = p => [p.firstName, p.middleName, p.lastName].map(x => (x || '').trim()).join('~'), v = x => x == null ? '' : x, L = ['R|' + ROUND + '|' + new Date().toISOString().slice(0, 10)];
  for (const [id, r] of Object.entries(cur)) L.push(['T', id, r.fantasyTeam.title, r.pointsTotal, (prev[id] || {}).pointsTotal || 0, r.fantasyTeam.wildcards.filter(w => w.fantasyRound === fr).map(w => w.identifier).join(',')].join('|'));
  Object.keys(lu).forEach((id, i) => lu[id].forEach(x => L.push(['P', i, x.cardIdentifier, x.captain ? 'C' : '', nm(x.player), v(x.player.fantasy_pts), x.playedAsCardIdentifier || '', x.playedAsCaptain ? 'C' : ''].join('|'))));
  s.playersSearchRecordsFromClient.records.forEach(p => { if (p.f != null) L.push(['A', nm(p), p.f, p.a == null ? '' : +(+p.a).toFixed(4)].join('|')); });
  games.forEach(g => L.push(['G', g.home, g.away, g.at, g.done ? 1 : 0, v(g.hs), v(g.as)].join('|')));
  const t = L.join('\n'); let h = 0; for (const c of t) h = (h * 31 + c.codePointAt(0)) % 1000000007;
  return t + '\nH|' + h;
})(20).then(x => { window.LIVE = x; }).catch(e => { window.LIVE_ERR = String(e); });
