/* v6.89.0 승조원 말투 — 화면 글은 그대로 두고, 음성으로 넘기는 사본만 '함내에서 실제로 부르는 말'로 바꾼다.
   방위·침로는 군 숫자(하나 둘 삼 넷 오 육 칠 팔 아홉 공)로 한 자리씩, 거리·심도·속력은 한자어 수로,
   발·척·명·번째는 고유어 수로 읽는다. */
window.EPSpeech = (function(){
  const MIL = ['공','하나','둘','삼','넷','오','육','칠','팔','아홉'];
  const SD = ['','일','이','삼','사','오','육','칠','팔','구'];
  const NATIVE1 = ['','한','두','세','네','다섯','여섯','일곱','여덟','아홉'];
  const NATIVE10 = ['','열','스물','서른','마흔','쉰','예순','일흔','여든','아흔'];
  function mil(ds){ return String(ds).split('').map(c=>MIL[+c]).join(''); }
  function sino4(n){ /* 0 < n < 10000 */
    let s='',u=['천','백','십',''],d=[Math.floor(n/1000)%10,Math.floor(n/100)%10,Math.floor(n/10)%10,n%10];
    for(let i=0;i<4;i++){ if(!d[i]) continue; s+=(d[i]===1&&i<3?'':SD[d[i]])+u[i]; }
    return s;
  }
  function sinoInt(n){
    n=Math.floor(Math.abs(n)); if(n===0) return '영';
    const parts=[[100000000,'억'],[10000,'만']]; let s='';
    for(const [v,u] of parts){ const q=Math.floor(n/v); if(q){ s+=(q===1&&u==='만'?'':sino4(q))+u+' '; n%=v; } }
    if(n) s+=sino4(n);
    return s.trim();
  }
  function sino(str){
    str=String(str).replace(/,/g,'');
    const neg=str[0]==='-'; if(neg) str=str.slice(1);
    let [a,b]=str.split('.'); if(b) b=b.replace(/0+$/,'');
    let s=sinoInt(Number(a||0));
    if(b) s+=' 점 '+b.split('').map(c=>c==='0'?'영':SD[+c]).join('');
    return (neg?'마이너스 ':'')+s;
  }
  function native(n){
    n=Number(n); if(!(n>0&&n<100&&n===Math.floor(n))) return sino(String(n));
    if(n===20) return '스무';
    return NATIVE10[Math.floor(n/10)]+NATIVE1[n%10];
  }
  const LETTER={A:'에이',B:'비',C:'씨',D:'디',E:'이',F:'에프',G:'지',H:'에이치',I:'아이',J:'제이',K:'케이',L:'엘',M:'엠',N:'엔',O:'오',P:'피',Q:'큐',R:'알',S:'에스',T:'티',U:'유',V:'브이',W:'더블유',X:'엑스',Y:'와이',Z:'제트'};
  const NUM = '(\\d[\\d,]*(?:\\.\\d+)?)';
  function convert(text){
    let s=String(text==null?'':text);
    s=s.replace(/\*\*/g,'').replace(/[—–]/g,', ').replace(/[·•]/g,', ').replace(/[()（）\[\]]/g,', ');
    /* 고유 명칭 */
    s=s.replace(/\bU[- ]?boat\b/gi,'유보트').replace(/\bASDIC\b/g,'애즈딕').replace(/\bHF\/DF\b/gi,'에이치에프 디에프');
    s=s.replace(/\bG7a\b/g,'지칠 에이').replace(/\bG7e\b/g,'지칠 이').replace(/\bMk\s?(\d+)/g,(m,d)=>'마크 '+sino(d));
    /* 접촉 번호 — C3 → 씨 삼(무전처럼 한 자리씩) */
    s=s.replace(/\bC(\d+)\b/g,(m,d)=>'씨 '+mil(d)+' ');
    /* 방위 변화율 0.13°/s */
    s=s.replace(new RegExp(NUM+'\\s*°\\s*/\\s*s\\b','g'),(m,d)=>'초당 '+sino(d)+' 도');
    /* 오차 ±10° */
    s=s.replace(new RegExp('±\\s*'+NUM+'\\s*(?:°|도)?','g'),(m,d)=>'오차 '+sino(d)+' 도');
    /* 방위·침로 — 세 자리 군 숫자 */
    s=s.replace(/(방위|침로|진로|방위각)(\s*(?:가|는|를)?\s*)(\d{1,3})(?:\s*(?:°|도))?(?!\d|\s*(?:노트|kn|m\b|미터|%))/g,(m,l,sp,d)=>l+' '+mil(d.padStart(3,'0'))+' ');
    /* 남은 세 자리 각도도 방위로 본다 (예: 방위 안정, 301°) */
    s=s.replace(/(^|[^\d.])(\d{3})\s*°/g,(m,p,d)=>p+mil(d)+' ');
    s=s.replace(new RegExp(NUM+'\\s*(?:°|도)(?![가-힣])','g'),(m,d)=>sino(d)+' 도');
    /* 단위 */
    s=s.replace(new RegExp(NUM+'\\s*(?:kn|kts|kt)\\b','gi'),(m,d)=>sino(d)+' 노트');
    s=s.replace(new RegExp(NUM+'\\s*노트','g'),(m,d)=>sino(d)+' 노트');
    s=s.replace(new RegExp(NUM+'\\s*km\\b','gi'),(m,d)=>sino(d)+' 킬로미터');
    s=s.replace(new RegExp(NUM+'\\s*m(?![a-zA-Z])','g'),(m,d)=>sino(d)+' 미터');
    s=s.replace(new RegExp(NUM+'\\s*rpm\\b','gi'),(m,d)=>sino(d)+' 알피엠');
    s=s.replace(new RegExp(NUM+'\\s*%','g'),(m,d)=>sino(d)+' 퍼센트');
    s=s.replace(new RegExp(NUM+'\\s*톤','g'),(m,d)=>sino(d)+' 톤');
    /* 고유어 단위 */
    s=s.replace(/(\d{1,2})\s*(번째)/g,(m,d,u)=>(d==='1'?'첫':native(d))+' '+u);
    s=s.replace(/(\d{1,2})\s*(발|척|명|개|시간|군데|대)(?![가-힣]*관)/g,(m,d,u)=>native(d)+' '+u);
    s=s.replace(/제\s*(\d+)\s*/g,(m,d)=>'제'+sino(d)+' ');
    /* 남은 수 */
    s=s.replace(new RegExp(NUM,'g'),(m,d)=>' '+sino(d)+' ');
    /* 남은 단독 대문자 */
    s=s.replace(/\b([A-Z])\b/g,(m,c)=>LETTER[c]||c);
    s=s.replace(/\s*,\s*(,\s*)+/g,', ').replace(/,\s*([.!?])/g,'$1').replace(/\s+([,.!?])/g,'$1').replace(/^[,\s]+|[,\s]+$/g,'').replace(/\s+/g,' ');
    return s.trim();
  }
  return {convert, mil, sino, native};
})();
