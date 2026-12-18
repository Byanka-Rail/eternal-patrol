/* v6.93.0 승조원 말풍선 — P0·P1 보고를 짧은 말(음성 대본의 첫 줄)로 받아 4초 동안 들고 있는다.
   배 단면 그림이 이것을 읽어 그 사람 머리 위에 띄운다. 음성을 꺼 두어도 말풍선은 나온다. */
(function(){
  const LIST = [];
  function short(r){
    try { const sc = window.EPSpeechScript && window.EPSpeechScript.script(r);
      if (sc && sc.length) return { who: sc[0].who, text: String(sc[0].text).replace(/<[a-z]+>\s*/g, '').trim() };
      if (sc && !sc.length) return null; } catch (e) {}
    let t = String(r.text || '').replace(/\*\*/g, '').split(/\s—\s|\.\s/)[0];
    if (t.length > 26) t = t.slice(0, 25) + '…';
    return { who: r.who, text: t };
  }
  function add(r){
    if (!r || !r.who || r.who === 'obs') return;
    if (r.priority !== 'P0' && r.priority !== 'P1') return;
    const s = short(r); if (!s || !s.text) return;
    LIST.push({ who: s.who, text: s.text, pri: r.priority, at: performance.now() });
    while (LIST.length > 6) LIST.shift();
  }
  function recent(){
    const now = performance.now(), out = [], seen = new Set();
    for (let i = LIST.length - 1; i >= 0 && out.length < 3; i--) {
      const m = LIST[i], age = (now - m.at) / 1000; if (age > 4.2) continue;
      if (seen.has(m.who)) continue; seen.add(m.who);
      out.push({ who: m.who, text: m.text, pri: m.pri, fade: age < 3.4 ? 1 : Math.max(0, 1 - (age - 3.4) / 0.8) });
    }
    return out;
  }
  function hook(){ const U = window.UBOAT; if (!U || !U.on) return setTimeout(hook, 500); U.on((k, d) => { if (k === 'report') add(d); }); }
  hook();
  window.EP_CREWSAY = { recent, add, list: () => LIST.slice() };
})();
