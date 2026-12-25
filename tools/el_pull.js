/* Eurolygos protokolai. Paleisti basketnews.com arba fantasy.basketnews.com skirtuke. N = 10 * sužaistų turų skaičius.
   Pildo window.FG (box score) ir window.FP (play-by-play); ~4 min. Tada OUT1, OUT2 (po ~500 tūkst. ženklų gabalais) išsaugoti kaip box.json, pbp.json. */
window.FG = {}; window.FP = {}; window.FL = {}; window.FDONE = 0;
(async (N, gap) => { const U = 'https://feeds.incrowdsports.com/provider/euroleague-feeds/v2/competitions/E/seasons/E2026/games/';
  for (let k = 0; k < 4; k++) for (let c = 1; c <= N; c++) for (const [o, s] of [[FG, ''], [FP, '/play-by-play']]){ if (o[c]) continue;
    try { const r = await fetch(U + c + s); FL[r.status] = (FL[r.status] || 0) + 1; if (r.ok) o[c] = (await r.json()).data; else await new Promise(z => setTimeout(z, 5000)); } catch (e){ await new Promise(z => setTimeout(z, 8000)); }
    await new Promise(z => setTimeout(z, gap)); }
  const pc = c => String(c || '').trim().replace(/^P/, ''), NM = {};
  const BX = Object.values(FG).map(g => ({c: g.code, r: g.round.round, d: g.date, R: g.referees.map(x => [x.code, x.name, x.country && x.country.code]), t: ['home', 'away'].map(s => [g[s].tla, g[s].score, Object.values(g[s].quarters), g[s].players.map(p => { const z = p.stats || {}; NM[pc(p.code)] = p.name;
    return [pc(p.code), z.timePlayed || 0, z.points, z.fieldGoalsMade2, z.fieldGoalsAttempted2, z.fieldGoalsMade3, z.fieldGoalsAttempted3, z.freeThrowsMade, z.freeThrowsAttempted, z.defensiveRebounds, z.offensiveRebounds, z.assists, z.steals, z.turnovers, z.blocksFavour, z.blocksAgainst, z.foulsCommited, z.foulsReceived, z.valuation, p.startFive ? 1 : 0, z.plusMinus].join(','); })])}));
  window.OUT1 = JSON.stringify({NM, BX}); const ids = Object.keys(NM), ix = {}; ids.forEach((k, i) => ix[k] = i);
  const keep = ['2FGA','2FGM','3FGA','3FGM','FTM','FTA','AS','O','D','ST','TO','FV','AG','CM','OF','RV','IN','OUT','CMU_DI','CMU_FL','CMT1','C','B','BP','EP','EG','CMT2','CMD'];
  window.OUT2 = JSON.stringify({ids, keep, P: Object.values(FP).map(g => [g.gameCode].concat(['q1','q2','q3','q4','ot'].map((q, qi) => (g[q] || []).filter(e => !e.deleted).map(e => { const t = keep.indexOf(e.playType.trim()); if (t < 0) return ''; const m = (e.markerTime || '').split(':'); return t + '.' + (ix[pc(e.playerCode)] ?? '') + '.' + (m.length > 1 ? (+m[0] * 60 + +m[1]) : '') + (qi == 4 ? '.' + e.minute : ''); }).filter(Boolean).join(' '))))}); window.FDONE = 1; })(190, 120);
/* sched: .../games?phaseTypeCode=RS&limit=400 -> [kodas, turas, namai tla, svečiai tla, ts]
   adv, teams: basketnews.com/advanced-stats/team-profile/players.json ir overview.json (POST ajax=true&league_id=25&season=2026)
   sofa: www.sofascore.com/api/v1/event/<id>/lineups -> {id: [[ [sid, vardas, reitingas, sekundės, tšk., atk., perd.] namai], [svečiai]]}
   Visi šeši failai sudedami į tools/raw/el2026.json.gz {box, pbp, adv, sched, teams, sofa}, tada python3 tools/el_stats.py, tools/redo.py, tools/inj_snap.py, tools/stale.py. */
