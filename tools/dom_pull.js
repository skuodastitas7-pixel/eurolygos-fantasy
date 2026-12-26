/* Vietinės lygos rungtynės po paskutinio Eurolygos turo (kas žaidė, kas ne). Paleisti Sofascore skirtuke (https://www.sofascore.com, tik skaitymas).
   IDS: python3 tools/dom.py ids   → sąrašas. Po ~70 s `DOM` = "sofaId:minutės,..." (0 = klubas žaidė, žaidėjas ne). Tada: python3 tools/dom.py "<DOM>" */
window.DOM = window.DOM_ERR = null;
(async function(IDS){
  const PE = {}, T0 = Date.now() / 1000 - 30 * 86400;
  for (const id of IDS){
    const r = await fetch(`/api/v1/player/${id}/events/last/0`); if (r.status === 403 || r.status === 429) throw new Error('riba ' + r.status);
    if (r.status === 200){ const j = await r.json(); PE[id] = (j.events || []).filter(e => e.startTimestamp > T0 && e.status.type === 'finished').map(e => [e.id, e.startTimestamp, (e.tournament.uniqueTournament || {}).id || 0, (j.playedForTeamMap || {})[e.id] || 0, ((j.statisticsMap || {})[e.id] || {}).secondsPlayed || 0, e.homeTeam.id, e.awayTeam.id]); }
    await new Promise(z => setTimeout(z, 150));
  }
  const E = {}, cl = new Set(), o = [];
  for (const [p, L] of Object.entries(PE)) for (const [id, ts, ut, tm, sec, h, a] of L){ const e = E[id] = E[id] || {ts, ut, h, a, pl: {}}; if (sec > 0 && tm) e.pl[p] = [tm, sec]; if (ut === 138){ cl.add(h); cl.add(a); } }
  const ev = Object.values(E).sort((x, y) => x.ts - y.ts);
  for (const c of cl){ const g = ev.filter(e => e.h === c || e.a === c), L = g.filter(e => e.ut === 138).pop(), d = g.filter(e => e.ut !== 138 && e.ts > L.ts && Object.values(e.pl).filter(z => z[0] === c).length >= 4).pop(); if (!d) continue;
    for (const p of Object.keys(PE)){ const ap = ev.filter(e => e.pl[p] && cl.has(e.pl[p][0])); if (ap.length && ap[ap.length - 1].pl[p][0] === c && !L.pl[p]) o.push(p + ':' + (d.pl[p] ? Math.round(d.pl[p][1] / 60) : 0)); } }
  return o.join(',');
})(IDS).then(x => { window.DOM = x; }).catch(e => { window.DOM_ERR = String(e); });
