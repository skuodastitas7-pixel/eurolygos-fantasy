/* Gyvo turo duomenys. Paleisti BasketNews Fantasy skirtuke (https://fantasy.basketnews.com, tik skaitymas), rezultatą išsaugoti raw.json ir:
   python3 tools/live.py raw.json data.json
   ROUND: vykstantis turas (1 bazės). GAMES: iš oficialaus Eurolygos srauto (protokolų kodai 10*(ROUND-1)+1 … 10*ROUND). */
(async function(ROUND){
  const LG = '6a7ae0128b647e038c999860', FL = '6aae45108da78092297b3664', fr = ROUND - 1;
  const gq = async q => { const r = await fetch('/backend/graphql', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({query: q})}); const j = await r.json(); if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 300)); return j.data; };
  const score = async n => { if (n < 0) return {}; const d = await gq(`{allFantasyTeamScoreRecordsFromClient(leagueId:"${LG}",fantasyLeagueId:"${FL}",fantasyRound:${n}){records{pointsTotal fantasyTeam{id title wildcards{identifier fantasyRound}}}}}`); const o = {}; d.allFantasyTeamScoreRecordsFromClient.records.forEach(r => o[r.fantasyTeam.id] = r); return o; };
  const cur = await score(fr), prev = await score(fr - 1), lu = {};
  for (const id of Object.keys(cur)){
    const d = await gq(`{fantasyTeamLineupRecordFromClient(fantasyTeamId:"${id}",fantasyRound:${fr},editMode:false){players{cardIdentifier captain position player{id firstName middleName lastName health fantasy_pts(leagueId:"${LG}",fantasyRound:${fr},pointCalcSystem:"modern") team(leagueId:"${LG}"){team{abbreviation}}}}}}`);
    lu[id] = {players: d.fantasyTeamLineupRecordFromClient.players};
  }
  const s = await gq(`{playersSearchRecordsFromClient(leagueId:"${LG}",fantasyRound:${fr}){records{id firstName middleName lastName f:fantasy_pts(leagueId:"${LG}",fantasyRound:${fr},pointCalcSystem:"modern") a:fantasy_pts(leagueId:"${LG}",pointCalcSystem:"modern")}}}`);
  const U = 'https://feeds.incrowdsports.com/provider/euroleague-feeds/v2/competitions/E/seasons/E2026/games/', T = {ZAL: 'ŽAL', VBC: 'VAL', KBA: 'BKN', FBT: 'FEN', VIR: 'VIRT', MIL: 'EA7'}, games = [];
  for (let c = 10 * (ROUND - 1) + 1; c <= 10 * ROUND; c++){ const g = (await (await fetch(U + c)).json()).data; games.push({code: c, home: T[g.home.tla] || g.home.tla, away: T[g.away.tla] || g.away.tla, at: g.date, done: g.status === 'result', hs: g.status === 'result' ? g.home.score : null, as: g.status === 'result' ? g.away.score : null}); await new Promise(z => setTimeout(z, 150)); }
  const sc = {prev: Object.values(prev), cur: Object.values(cur)};
  return JSON.stringify({round: ROUND, read: new Date().toISOString().slice(0, 10), sc, lu, pl: s.playersSearchRecordsFromClient.records, games});
})(20)
