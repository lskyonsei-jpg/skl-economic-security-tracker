"""패널 3 해저케이블 — subsea.json 을 쓰고 subsea.html 의 페이지 사양을 돌려준다(틀은 publish_site.page()).

계산은 subsea_core.py(표준 라이브러리). 화면은 같은 산식을 브라우저에서 다시 돌려 코호트 경계·제외 옵션을
바꿔 볼 수 있게 한다. 기본값(1990~2016 vs 2017~2026, 퇴역 포함, 제외 없음)의 수치는 subsea_core 결과와 같아야 한다.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import subsea_core as core
import subsea_pacific as pac

TITLE = "해저케이블 망 변화"

KO = {
    "Albania": "알바니아", "Algeria": "알제리", "American Samoa": "아메리칸사모아", "Angola": "앙골라", "Anguilla": "앵귈라",
    "Antigua and Barbuda": "앤티가 바부다", "Argentina": "아르헨티나", "Aruba": "아루바", "Australia": "호주", "Azerbaijan": "아제르바이잔",
    "Bahamas": "바하마", "Bahrain": "바레인", "Bangladesh": "방글라데시", "Barbados": "바베이도스", "Belgium": "벨기에", "Belize": "벨리즈",
    "Benin": "베냉", "Bermuda": "버뮤다", "Bonaire, Sint Eustatius and Saba": "보네르 등", "Brazil": "브라질",
    "British Indian Ocean Territory": "영국령 인도양", "Brunei": "브루나이", "Bulgaria": "불가리아", "Cambodia": "캄보디아",
    "Cameroon": "카메룬", "Canada": "캐나다", "Cape Verde": "카보베르데", "Cayman Islands": "케이맨제도", "Chile": "칠레", "China": "중국",
    "Christmas Island": "크리스마스섬", "Cocos (Keeling) Islands": "코코스제도", "Colombia": "콜롬비아", "Comoros": "코모로",
    "Congo, Dem. Rep.": "콩고민주공화국", "Congo, Rep.": "콩고공화국", "Cook Islands": "쿡제도", "Costa Rica": "코스타리카",
    "Croatia": "크로아티아", "Cuba": "쿠바", "Curaçao": "퀴라소", "Cyprus": "키프로스", "Côte d'Ivoire": "코트디부아르", "Denmark": "덴마크",
    "Djibouti": "지부티", "Dominica": "도미니카연방", "Dominican Republic": "도미니카공화국", "Ecuador": "에콰도르", "Egypt": "이집트",
    "Equatorial Guinea": "적도기니", "Estonia": "에스토니아", "Faroe Islands": "페로제도", "Fiji": "피지", "Finland": "핀란드",
    "France": "프랑스", "French Guiana": "프랑스령 기아나", "French Polynesia": "프랑스령 폴리네시아", "Gabon": "가봉", "Gambia": "감비아",
    "Georgia": "조지아", "Germany": "독일", "Ghana": "가나", "Gibraltar": "지브롤터", "Greece": "그리스", "Greenland": "그린란드",
    "Grenada": "그레나다", "Guadeloupe": "과들루프", "Guam": "괌", "Guatemala": "과테말라", "Guernsey": "건지", "Guinea": "기니",
    "Guinea-Bissau": "기니비사우", "Guyana": "가이아나", "Haiti": "아이티", "Honduras": "온두라스", "Iceland": "아이슬란드", "India": "인도",
    "Indonesia": "인도네시아", "Iran": "이란", "Iraq": "이라크", "Ireland": "아일랜드", "Isle of Man": "맨섬", "Israel": "이스라엘",
    "Italy": "이탈리아", "Jamaica": "자메이카", "Japan": "일본", "Jersey": "저지", "Jordan": "요르단", "Kazakhstan": "카자흐스탄",
    "Kenya": "케냐", "Kiribati": "키리바시", "Kuwait": "쿠웨이트", "Latvia": "라트비아", "Lebanon": "레바논", "Liberia": "라이베리아",
    "Libya": "리비아", "Lithuania": "리투아니아", "Madagascar": "마다가스카르", "Malaysia": "말레이시아", "Maldives": "몰디브",
    "Malta": "몰타", "Marshall Islands": "마셜제도", "Martinique": "마르티니크", "Mauritania": "모리타니", "Mauritius": "모리셔스",
    "Mayotte": "마요트", "Mexico": "멕시코", "Micronesia": "미크로네시아", "Monaco": "모나코", "Montenegro": "몬테네그로",
    "Montserrat": "몬트세랫", "Morocco": "모로코", "Mozambique": "모잠비크", "Myanmar": "미얀마", "Namibia": "나미비아", "Nauru": "나우루",
    "Netherlands": "네덜란드", "New Caledonia": "뉴칼레도니아", "New Zealand": "뉴질랜드", "Nicaragua": "니카라과", "Nigeria": "나이지리아",
    "Niue": "니우에", "Northern Mariana Islands": "북마리아나제도", "Norway": "노르웨이", "Oman": "오만", "Pakistan": "파키스탄",
    "Palau": "팔라우", "Panama": "파나마", "Papua New Guinea": "파푸아뉴기니", "Peru": "페루", "Philippines": "필리핀", "Poland": "폴란드",
    "Portugal": "포르투갈", "Qatar": "카타르", "Romania": "루마니아", "Russia": "러시아", "Réunion": "레위니옹",
    "Saint Barthélemy": "생바르텔레미", "Saint Helena, Ascension and Tristan da Cunha": "세인트헬레나", "Saint Kitts and Nevis": "세인트키츠 네비스",
    "Saint Lucia": "세인트루시아", "Saint Martin": "생마르탱", "Saint Pierre and Miquelon": "생피에르 미클롱",
    "Saint Vincent and the Grenadines": "세인트빈센트 그레나딘", "Samoa": "사모아", "Sao Tome and Principe": "상투메 프린시페",
    "Saudi Arabia": "사우디아라비아", "Senegal": "세네갈", "Seychelles": "세이셸", "Sierra Leone": "시에라리온", "Singapore": "싱가포르",
    "Sint Maarten": "신트마르턴", "Solomon Islands": "솔로몬제도", "Somalia": "소말리아", "South Africa": "남아프리카공화국",
    "South Korea": "한국", "Spain": "스페인", "Sri Lanka": "스리랑카", "Sudan": "수단", "Suriname": "수리남", "Sweden": "스웨덴",
    "Syria": "시리아", "Taiwan": "대만", "Tanzania": "탄자니아", "Thailand": "태국", "Timor-Leste": "동티모르", "Togo": "토고",
    "Tokelau": "토켈라우", "Tonga": "통가", "Trinidad and Tobago": "트리니다드 토바고", "Tunisia": "튀니지", "Turkey": "튀르키예",
    "Turks and Caicos Islands": "터크스 케이커스", "Uganda": "우간다", "Ukraine": "우크라이나", "United Arab Emirates": "아랍에미리트",
    "United Kingdom": "영국", "United States": "미국", "Uruguay": "우루과이", "Vanuatu": "바누아투", "Venezuela": "베네수엘라",
    "Vietnam": "베트남", "Virgin Islands (U.K.)": "영국령 버진아일랜드", "Virgin Islands (U.S.)": "미국령 버진아일랜드",
    "Wallis and Futuna": "왈리스 푸투나", "Yemen": "예멘",
}

STYLE = """<style>
.ss-controls { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px 22px; align-items: end; }
.ss-controls .f { display: flex; flex-direction: column; gap: 6px; }
.ss-controls .yr { display: flex; gap: 8px; align-items: center; }
.ss-controls .yr select { flex: 1; min-width: 0; }
.ss-controls .tg { display: flex; flex-wrap: wrap; gap: 8px 18px; }
.ss-controls .tg label { text-transform: none; letter-spacing: 0; color: var(--ink); cursor: pointer; }
.ss-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
.ss-svg svg { display: block; width: 100%; height: auto; }
.ss-svg text { fill: var(--ink); }
.ss-svg .m { fill: var(--muted); }
.ss-bar { display: grid; grid-template-columns: 120px 1fr; gap: 10px; align-items: center; margin: 6px 0; }
.ss-bar .track { display: flex; height: 30px; border: 1px solid var(--line); background: var(--surface); }
.ss-bar .track span { display: block; height: 100%; }
.ss-dim { margin-bottom: 22px; }
.ss-sub { margin: -2px 0 10px 130px; }
@media (max-width: 900px) { .ss-sub { margin-left: 0; } }
.ss-dim h3 { margin: 0 0 6px; }
.ss-blocs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }
@media (max-width: 900px) { .ss-blocs { grid-template-columns: 1fr; } .ss-bar { grid-template-columns: 90px 1fr; } }
.ss-bloc { border: 1px solid var(--line); padding: 10px 14px; margin-bottom: 10px; background: var(--surface); }
.ss-bloc b.k { color: var(--title); }
.ss-row-more td { background: var(--surface-2); }
.ss-tag { display: inline-block; padding: 0 8px; border: 1px solid var(--line); margin: 2px 4px 2px 0; background: var(--surface); }
.ss-tag.on { border-color: var(--ink); }
#ss-table td, #ss-cables td { white-space: nowrap; }
#ss-cables td.w { white-space: normal; min-width: 220px; }
.ss-kpi { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
</style>"""

BODY = """
<section class="section"><div class="wrap">
 <div class="panel"><div class="panel-head">비교 조건</div><div class="panel-body">
  <div class="ss-controls">
   <div class="f"><label>앞 시기 (개통연도)</label><div class="yr"><select id="a0"></select><span>~</span><select id="a1"></select></div></div>
   <div class="f"><label>뒤 시기 (개통연도)</label><div class="yr"><select id="b0"></select><span>~</span><select id="b1"></select></div></div>
   <div class="f"><label>지표</label><select id="metric">
     <option value="s">연결강도 (공유 케이블 수의 합)</option><option value="d">상대국 수</option><option value="c">국제 케이블 수</option>
     <option value="b">매개 중심성</option><option value="e">고유벡터 중심성</option></select></div>
   <div class="f"><label>제외·포함</label><div class="tg">
     <label><input type="checkbox" id="retired" checked> 퇴역 케이블 포함</label>
     <label><input type="checkbox" id="ex2a"> 2Africa 제외</label>
     <label><input type="checkbox" id="exbig"> 육양국 15개 이상 케이블 제외</label></div></div>
  </div>
 </div></div>
 <div class="ss-kpi" id="kpi" style="margin-top:18px"></div>
</div></section>

<section class="section"><div class="wrap">
 <div class="panel"><div class="panel-head"><span class="panel-title"><span class="fig">그림 1</span><span id="t1">주요국 순위 변화</span></span></div>
  <div class="panel-body">
   <div class="ss-svg" id="slope"></div>
   <div class="ss-chips" id="chips"></div>
   <div class="tablebox"><table id="ss-top"></table></div>
  </div></div>
</div></section>

<section class="section"><div class="wrap">
 <div class="panel"><div class="panel-head"><span class="panel-title"><span class="fig">그림 2</span><span id="t2">주요국 순위 추이, 5년 단위 개통 시기별</span></span></div>
  <div class="panel-body"><div class="ss-svg" id="trend"></div><div class="legend" id="tlegend" style="margin-top:10px"></div></div></div>
</div></section>

<section class="section"><div class="wrap">
 <div class="panel"><div class="panel-head"><span class="panel-title"><span class="fig">그림 3</span>공통 병목 구성, 시기별 국제 케이블</span></div>
  <div class="panel-body" id="bottle"></div></div>
</div></section>

<section class="section"><div class="wrap">
 <div class="panel"><div class="panel-head"><span class="panel-title"><span class="fig">그림 4</span><span id="t3">뒤 시기 케이블의 기존 쌍 보강과 신규 연결, 소유 유형별</span></span></div>
  <div class="panel-body">
   <div id="redund"></div>
   <div class="ss-chips" id="ochips"></div>
   <div class="tablebox"><table id="ss-cables"></table></div>
  </div></div>
</div></section>

<section class="section"><div class="wrap">
 <div class="panel"><div class="panel-head"><span class="panel-title"><span class="fig">그림 5</span>국가 블록 구성, 시기별 (Louvain)</span></div>
  <div class="panel-body"><div class="ss-blocs" id="blocs"></div></div></div>
</div></section>

<section class="section"><div class="wrap">
 <div class="panel"><div class="panel-head"><span class="panel-title"><span class="fig">그림 6</span><span id="t6">국가별 상대국과 공유 케이블 수, 시기별</span></span><select id="cty"></select></div>
  <div class="panel-body"><div class="ss-blocs" id="ego"></div></div></div>
</div></section>

<section class="section"><div class="wrap">
 <div class="panel"><div class="panel-head"><span>전체 국가</span><input type="search" id="q" placeholder="국가 검색" style="min-width:200px"></div>
  <div class="tablebox" style="border:0;margin:0;max-height:70vh;overflow:auto"><table id="ss-table"></table></div></div>
 <details style="margin-top:24px"><summary>방법</summary><div class="note">
  <p>노드 = 국가, 두 나라가 같은 국제 케이블에 육양하면 연결. 타이 값 = 함께 육양한 케이블 수, 연결강도 = 타이 값의 합(Hafner-Burton, Kahler, Montgomery 2009의 2-mode → 1-mode 투영). 시기는 개통연도(RFS) 기준이며, 각 시기에 지어진 케이블만으로 망을 따로 만든다.</p>
  <p>자료: TeleGeography Submarine Cable Map(CC BY-NC-SA 3.0) 현행 자료(<span id="asof"></span> 수집, 계획 제외)와, 현행 자료에서 빠진 퇴역 케이블은 2016년 1월 공개본에서 보완. 요충 통과는 현행 자료의 경로선으로만 판정(퇴역 보완분 제외). 산식과 주의사항은 <a href="codebook.html#subsea">코드북</a>.</p>
 </div></details>
</div></section>
"""

SCRIPT = r"""<script>
(async function(){
const D = await fetch('subsea.json').then(r=>r.json());
const KO = D.ko, ko = n => KO[n] || n;
const SHORT = {'Saudi Arabia':'사우디','United Arab Emirates':'UAE','South Africa':'남아공','United Kingdom':'영국','United States':'미국','Trinidad and Tobago':'트리니다드','Papua New Guinea':'PNG','Virgin Islands (U.S.)':'미 버진','Dominican Republic':'도미니카공'};
const sko = n => SHORT[n] || ko(n);
const $ = id => document.getElementById(id);
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const YEARS = []; for (let y = 1990; y <= 2026; y++) YEARS.push(y);
const DEF = {a0:1990, a1:2016, b0:2017, b1:2026};
for (const k of ['a0','a1','b0','b1']) { $(k).innerHTML = YEARS.map(y=>`<option${y===DEF[k]?' selected':''}>${y}</option>`).join(''); }
const MET = {s:'연결강도', d:'상대국 수', c:'국제 케이블 수', b:'매개 중심성', e:'고유벡터 중심성'};
const EXTRA_DEFAULT = ['South Korea','China','Japan'];
let extra = new Set(EXTRA_DEFAULT), ownerFilter = '전체', hl = new Set(['United States','China','South Korea']);
$('asof').textContent = D.as_of;

function pick(y0, y1) {
  const ret = $('retired').checked, ex2a = $('ex2a').checked, exbig = $('exbig').checked;
  return D.cables.filter(c => c.y >= y0 && c.y <= y1 && c.c.length > 1 && (ret || c.s === 'cur')
    && !(ex2a && c.n === '2Africa') && !(exbig && c.c.length >= 15));
}
function graph(cables) {
  const adj = new Map(), pairs = new Map(), ncab = new Map();
  for (const c of cables) {
    const cs = c.c;
    for (const x of cs) ncab.set(x, (ncab.get(x)||0) + 1);
    for (let i = 0; i < cs.length; i++) for (let j = i+1; j < cs.length; j++) {
      const k = cs[i] + '|' + cs[j]; pairs.set(k, (pairs.get(k)||0) + 1);
    }
  }
  for (const [k, w] of pairs) { const [a, b] = k.split('|');
    if (!adj.has(a)) adj.set(a, new Map()); if (!adj.has(b)) adj.set(b, new Map());
    adj.get(a).set(b, w); adj.get(b).set(a, w); }
  const nodes = [...adj.keys()], n = nodes.length, M = {};
  for (const v of nodes) { let s = 0; for (const w of adj.get(v).values()) s += w; M[v] = {s, d: adj.get(v).size, c: ncab.get(v)||0, b: 0, e: 0}; }
  // 매개 중심성 (Brandes, 가중치 없음, 정규화 1/((n-1)(n-2)))
  for (const s of nodes) {
    const S = [], P = new Map(), sig = new Map(), dist = new Map(), del = new Map();
    for (const v of nodes) { P.set(v, []); sig.set(v, 0); dist.set(v, -1); del.set(v, 0); }
    sig.set(s, 1); dist.set(s, 0); const Q = [s]; let qi = 0;
    while (qi < Q.length) { const v = Q[qi++]; S.push(v);
      for (const w of adj.get(v).keys()) {
        if (dist.get(w) < 0) { dist.set(w, dist.get(v) + 1); Q.push(w); }
        if (dist.get(w) === dist.get(v) + 1) { sig.set(w, sig.get(w) + sig.get(v)); P.get(w).push(v); } } }
    while (S.length) { const w = S.pop();
      for (const v of P.get(w)) del.set(v, del.get(v) + sig.get(v) / sig.get(w) * (1 + del.get(w)));
      if (w !== s) M[w].b += del.get(w); }
  }
  const sc = n > 2 ? 1 / ((n-1)*(n-2)) : 1; for (const v of nodes) M[v].b *= sc;
  // 고유벡터 (A+I 거듭제곱, 최댓값 1)
  let x = {}; for (const v of nodes) x[v] = 1;
  for (let it = 0; it < 500; it++) { const nx = {}; let mx = 0;
    for (const v of nodes) { let t = x[v]; for (const [u, w] of adj.get(v)) t += w * x[u]; nx[v] = t; if (t > mx) mx = t; }
    let diff = 0; for (const v of nodes) { nx[v] /= (mx || 1); diff = Math.max(diff, Math.abs(nx[v] - x[v])); }
    x = nx; if (diff < 1e-10) break; }
  for (const v of nodes) M[v].e = x[v];
  for (const k of Object.keys(MET)) { const vals = nodes.map(v => M[v][k]).sort((a,b)=>b-a); const first = new Map();
    vals.forEach((v,i)=>{ if (!first.has(v)) first.set(v, i+1); }); for (const v of nodes) M[v]['r'+k] = first.get(M[v][k]); }
  return {adj, pairs, nodes, M, n, ties: [...pairs.values()].reduce((a,b)=>a+b,0)};
}
function louvain(adj) {
  let g = new Map(); for (const [v, nb] of adj) g.set(v, new Map(nb));
  let member = new Map([...adj.keys()].map(v => [v, v]));
  let rnd = 7; const rand = () => (rnd = (rnd * 1103515245 + 12345) % 2147483648) / 2147483648;
  while (true) {
    let m2 = 0; const k = new Map(); for (const [v, nb] of g) { let t = 0; for (const w of nb.values()) t += w; k.set(v, t); m2 += t; }
    if (!m2) break;
    const com = new Map([...g.keys()].map(v => [v, v])), tot = new Map(k); let moved = false, imp = true;
    const order = [...g.keys()]; for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i+1)); [order[i], order[j]] = [order[j], order[i]]; }
    while (imp) { imp = false;
      for (const v of order) { const cv = com.get(v), links = new Map();
        for (const [u, w] of g.get(v)) if (u !== v) links.set(com.get(u), (links.get(com.get(u))||0) + w);
        tot.set(cv, tot.get(cv) - k.get(v));
        let best = cv, gain = (links.get(cv)||0) - tot.get(cv) * k.get(v) / m2;
        for (const [c, w] of links) { const gn = w - tot.get(c) * k.get(v) / m2; if (gn > gain + 1e-12) { best = c; gain = gn; } }
        tot.set(best, (tot.get(best)||0) + k.get(v));
        if (best !== cv) { com.set(v, best); imp = true; moved = true; } } }
    if (!moved) break;
    const ng = new Map();
    for (const [v, nb] of g) { const a = com.get(v); if (!ng.has(a)) ng.set(a, new Map());
      for (const [u, w] of nb) { const b = com.get(u); ng.get(a).set(b, (ng.get(a).get(b)||0) + w); } }
    g = ng; for (const [o, l] of member) member.set(o, com.get(l));
  }
  const groups = new Map(); for (const [o, c] of member) { if (!groups.has(c)) groups.set(c, []); groups.get(c).push(o); }
  // 모듈러리티
  let m2 = 0, q = 0; const deg = new Map(); for (const [v, nb] of adj) { let t = 0; for (const w of nb.values()) t += w; deg.set(v, t); m2 += t; }
  for (const mem of groups.values()) { const set = new Set(mem); let ins = 0, tt = 0;
    for (const v of mem) { tt += deg.get(v); for (const [u, w] of adj.get(v)) if (set.has(u)) ins += w; }
    q += ins / m2 - (tt / m2) ** 2; }
  return {groups: [...groups.values()], q};
}
const fmt = (k, v) => v == null ? '–' : (k === 'b' ? v.toFixed(3) : k === 'e' ? v.toFixed(2) : String(v));
const pct = (a, b) => b ? Math.round(a / b * 1000) / 10 + '%' : '–';

function render() {
  const a0 = +$('a0').value, a1 = +$('a1').value, b0 = +$('b0').value, b1 = +$('b1').value, mk = $('metric').value;
  const LA = `${a0}~${a1}`, LB = `${b0}~${b1}`;
  const CA = pick(a0, a1), CB = pick(b0, b1), GA = graph(CA), GB = graph(CB);
  // 상위 5개국 합집합(동점 포함)
  const top = []; for (const G of [GA, GB]) for (const v of G.nodes.filter(v => G.M[v]['r'+mk] <= 5).sort((p,q)=>G.M[p]['r'+mk]-G.M[q]['r'+mk])) if (!top.includes(v)) top.push(v);
  const show = [...top, ...[...extra].filter(v => !top.includes(v))];
  // KPI
  const share = (cs, f) => pct(cs.filter(f).length, cs.length);
  const big = c => c.o === '미국 빅테크 참여' || c.o === '미중 공동', cn = c => c.o === '중국 국유 3사 참여' || c.o === '미중 공동';
  const kr = v => G => G.M[v] ? G.M[v]['r'+mk] + '위' : '없음';
  $('kpi').innerHTML = [
    ['국제 케이블', `${CA.length} → ${CB.length}`, `${LA} → ${LB} 개통`],
    ['미국 빅테크 참여', `${share(CA, big)} → ${share(CB, big)}`, '소유자에 구글·메타·MS·아마존'],
    ['중국 국유 3사 참여', `${share(CA, cn)} → ${share(CB, cn)}`, '소유자에 차이나텔레콤·모바일·유니콤'],
    ['한국 ' + MET[mk] + ' 순위', `${kr('South Korea')(GA)} → ${kr('South Korea')(GB)}`, `국가 ${GA.n} → ${GB.n}개 중`],
  ].map(([l, v, s]) => `<div class="stat"><span class="label">${l}</span><div class="value">${v}</div><div class="sub">${s}</div></div>`).join('');
  // 그림 1 기울기 그림
  $('t1').textContent = `주요국 ${MET[mk]} 순위, 개통 시기별(${LA}, ${LB})`;
  const box = $('slope'), cw = box.clientWidth || 800, W = cw < 640 ? Math.round(cw * 1.45) : 1000;
  const fs = 21, gap = fs * 1.35, top0 = 60;
  const tw = s => [...s].reduce((a, ch) => a + (/[\u3131-\uD79D]/.test(ch) ? 1.0 : 0.58), 0) * fs;
  const lab = Math.max(...show.map(v => tw(sko(v) + ' 00위'))) + 20;
  const mid = cw < 640 ? 70 : 160;
  const Wd = cw < 640 ? 2 * lab + mid : Math.max(1000, 2 * lab + mid), xl = cw < 640 ? lab : Math.max(lab, Wd * 0.3), xr = Wd - xl;
  const rowH = fs * 1.7;
  const order = (G) => show.filter(v => G.M[v]).sort((p,q) => G.M[p]['r'+mk] - G.M[q]['r'+mk] || ko(p).localeCompare(ko(q)))
    .map((v, i) => ({v, y: top0 + i * rowH, ly: top0 + i * rowH}));
  const L = order(GA), R = order(GB), H = top0 + Math.max(L.length, R.length) * rowH + 10;
  const Hh = H;
  const col = v => { const a = GA.M[v]?.['r'+mk], b = GB.M[v]?.['r'+mk]; if (!a || !b) return css('--muted'); return b < a ? css('--mint-deep') : b > a ? css('--coral-deep') : css('--muted'); };
  let s = `<svg viewBox="0 0 ${Wd} ${Hh}" role="img" aria-label="순위 변화">`;
  s += `<text x="${xl+6}" y="28" text-anchor="end" class="m">${LA}</text><text x="${xr-6}" y="28" class="m">${LB}</text>`;
  s += `<line x1="${xl}" x2="${xl}" y1="40" y2="${Hh-20}" stroke="${css('--line')}"/><line x1="${xr}" x2="${xr}" y1="40" y2="${Hh-20}" stroke="${css('--line')}"/>`;
  for (const v of show) { const a = L.find(o=>o.v===v), b = R.find(o=>o.v===v); if (a && b) s += `<line x1="${xl}" y1="${a.y}" x2="${xr}" y2="${b.y}" stroke="${col(v)}" stroke-width="3"/>`; }
  for (const o of L) { s += `<circle cx="${xl}" cy="${o.y}" r="6" fill="${col(o.v)}"/><text x="${xl-14}" y="${o.ly+7}" text-anchor="end">${sko(o.v)} ${GA.M[o.v]['r'+mk]}위</text>`; }
  for (const o of R) { s += `<circle cx="${xr}" cy="${o.y}" r="6" fill="${col(o.v)}"/><text x="${xr+14}" y="${o.ly+7}">${GB.M[o.v]['r'+mk]}위 ${sko(o.v)}</text>`; }
  s += `</svg>`; box.innerHTML = s;
  // 추가 국가 칩
  const CH = ['South Korea','China','Japan','Singapore','United Kingdom','Taiwan','Russia','Australia','Indonesia','Philippines','Vietnam','Portugal','Spain','Brazil','South Africa'];
  $('chips').innerHTML = '<span class="small" style="align-self:center">더 보기:</span>' + CH.map(v => `<span class="chip${extra.has(v)?' on':''}" data-v="${v}">${ko(v)}</span>`).join('');
  $('chips').querySelectorAll('.chip').forEach(el => el.onclick = () => { const v = el.dataset.v; extra.has(v) ? extra.delete(v) : extra.add(v); render(); });
  const row = v => { const a = GA.M[v], b = GB.M[v];
    return `<tr><td>${ko(v)}${top.includes(v)?'':' <span class="small">(추가)</span>'}</td><td class="num">${a?fmt(mk,a[mk]):'–'}</td><td class="num">${a?a['r'+mk]:'–'}</td><td class="num">${b?fmt(mk,b[mk]):'–'}</td><td class="num">${b?b['r'+mk]:'–'}</td>
      <td class="num">${a?a.c:'–'}</td><td class="num">${b?b.c:'–'}</td></tr>`; };
  $('ss-top').innerHTML = `<thead><tr><th>국가</th><th class="num">${LA} ${MET[mk]}</th><th class="num">순위</th><th class="num">${LB} ${MET[mk]}</th><th class="num">순위</th><th class="num">${LA} 케이블</th><th class="num">${LB} 케이블</th></tr></thead><tbody>${show.map(row).join('')}</tbody>`;
  // 그림 2 5년 단위 추이
  const WIN = [[1990,1994],[1995,1999],[2000,2004],[2005,2009],[2010,2014],[2015,2019],[2020,2026]];
  const GW = WIN.map(([y0,y1]) => graph(pick(y0, y1)));
  $('t2').textContent = `주요국 ${MET[mk]} 순위 추이, 5년 단위 개통 시기별(1990~2026)`;
  { const W2 = cw < 640 ? 500 : 1000, padL = 70, padR = 30, top2 = 30, H2 = cw < 640 ? 440 : 520, maxR2 = 60;
    const xs = i => padL + i * (W2 - padL - padR) / (WIN.length - 1);
    const ys = r => top2 + Math.log(r) / Math.log(maxR2) * (H2 - top2 - 60);
    const palette = ['--cat-4','--coral-deep','--cat-1','--cat-2','--cat-8','--cat-6','--cat-9','--cat-5'];
    const hls = show.filter(v => hl.has(v)), colOf = v => hl.has(v) ? css(palette[hls.indexOf(v) % palette.length]) : css('--seq-1');
    let s2 = `<svg viewBox="0 0 ${W2} ${H2}" role="img" aria-label="순위 추이">`;
    for (const r of [1, 5, 10, 20, 40]) s2 += `<line x1="${padL}" x2="${W2-padR}" y1="${ys(r)}" y2="${ys(r)}" stroke="${css('--line')}"/><text x="${padL-10}" y="${ys(r)+7}" text-anchor="end" class="m">${r}위</text>`;
    WIN.forEach(([y0,y1], i) => { s2 += `<text x="${xs(i)}" y="${H2-18}" text-anchor="middle" class="m">${cw < 640 ? "'" + String(y0).slice(2) : String(y0).slice(2) + '~' + String(y1).slice(2)}</text>`; });
    [...show.filter(v => !hl.has(v)), ...hls].forEach(v => { const c = colOf(v), on = hl.has(v); let d = '', pts = '', prev = false;
      GW.forEach((G, i) => { const r = G.M[v]?.['r'+mk]; if (!r) { prev = false; return; } const y = ys(Math.min(r, maxR2));
        d += (prev ? ' L' : ' M') + `${xs(i)},${y}`; prev = true;
        pts += `<circle cx="${xs(i)}" cy="${y}" r="${on ? 6 : 3}" fill="${c}"><title>${ko(v)} ${WIN[i].join('~')} ${r}위</title></circle>`; });
      s2 += `<path d="${d.trim()}" fill="none" stroke="${c}" stroke-width="${on ? 4 : 2}"/>` + pts; });
    $('trend').innerHTML = s2 + '</svg>';
    $('tlegend').innerHTML = show.map(v => `<span class="chip${hl.has(v)?' on':''}" data-v="${v}"><i class="dot" style="background:${colOf(v)}"></i>${ko(v)}</span>`).join('') + '<span class="small">눌러서 강조 · 60위 밖은 60위 선에 표시</span>';
    $('tlegend').querySelectorAll('.chip').forEach(el => el.onclick = () => { const v = el.dataset.v; hl.has(v) ? hl.delete(v) : hl.add(v); render(); }); }
  // 그림 3 공통 병목
  const OWN = [['미국 빅테크 참여','--cat-4'],['미중 공동','--cat-6'],['중국 국유 3사 참여','--coral'],['그 외','--seq-1']];
  const SUP = [['SubCom(미국)','--cat-4'],['ASN(프랑스)','--cat-2'],['NEC(일본)','--cat-8'],['HMN(중국)','--coral'],['그 외','--cat-10'],['미상','--seq-0']];
  const bars = (title, cats, key, sets, note) => {
    let h = `<div class="ss-dim"><h3>${title}</h3><div class="legend">${cats.map(([c,v])=>`<span><i style="background:${css(v)}"></i>${c}</span>`).join('')}</div>`;
    for (const [lab, cs] of sets) { const n = cs.length;
      h += `<div class="ss-bar"><span>${lab}<br><span class="small">n=${n}</span></span><div class="track">` + cats.map(([c,v]) => { const k = cs.filter(x => key(x) === c).length;
        return k ? `<span style="width:${k/n*100}%;background:${css(v)}" title="${c} ${k}건 (${pct(k,n)})"></span>` : ''; }).join('') + `</div></div>`;
      h += `<div class="small ss-sub">${cats.map(([c]) => { const k = cs.filter(x => key(x) === c).length; return k ? `${c} ${k}(${pct(k,n)})` : ''; }).filter(Boolean).join(' · ')}</div>`; }
    return h + (note ? `<p class="note">${note}</p>` : '') + `</div>`; };
  const CHO = [['통과','--coral'],['통과 안 함','--seq-1']];
  const geoA = CA.filter(c => c.k), geoB = CB.filter(c => c.k);
  const chokeNames = Object.entries(D.choke_names);
  const chokeLine = cs => chokeNames.map(([k, nm]) => `${nm} ${cs.filter(c => c.k.includes(k)).length}`).join(' · ');
  $('bottle').innerHTML = bars('소유', OWN, c => c.o, [[LA, CA], [LB, CB]])
    + bars('공급사', SUP, c => c.p, [[LA, CA], [LB, CB]], '공급사 여럿이면 HMN → SubCom → ASN → NEC 순으로 하나만 셈.')
    + bars('해협 요충 통과', CHO, c => c.k.length ? '통과' : '통과 안 함', [[LA, geoA], [LB, geoB]],
        `${LA}: ${chokeLine(geoA)} / ${LB}: ${chokeLine(geoB)}. 퇴역 보완분은 경로선이 없어 제외.`);
  // 그림 3 기존 쌍 보강 vs 신규 연결 (뒤 시기, 앞 시기 쌍 기준)
  $('t3').textContent = `${LB} 케이블의 기존 쌍 보강과 신규 연결, 소유 유형별 (기준: ${LA} 국가쌍)`;
  const base = new Set(GA.pairs.keys());
  const rowsB = CB.map(c => { const cs = c.c; let np = 0, tp = 0; for (let i = 0; i < cs.length; i++) for (let j = i+1; j < cs.length; j++) { tp++; if (!base.has(cs[i]+'|'+cs[j])) np++; }
    return {...c, np, tp, t: np ? '신규 연결형' : '기존 쌍 보강형'}; });
  const TY = [['기존 쌍 보강형','--seq-2'],['신규 연결형','--mint-deep']];
  $('redund').innerHTML = bars('유형', TY, c => c.t, [['전체', rowsB], ...OWN.map(([o]) => [o, rowsB.filter(c => c.o === o)]).filter(([,cs]) => cs.length)],
    `기존 쌍 보강형 = 모든 국가쌍이 ${LA}에 이미 케이블로 이어져 있던 케이블. 신규 연결형 = 새 국가쌍을 하나 이상 만든 케이블.`);
  const OG = ['전체', ...OWN.map(o => o[0])];
  $('ochips').innerHTML = OG.map(o => `<span class="chip${o===ownerFilter?' on':''}" data-o="${o}">${o}</span>`).join('');
  $('ochips').querySelectorAll('.chip').forEach(el => el.onclick = () => { ownerFilter = el.dataset.o; render(); });
  const list = rowsB.filter(c => ownerFilter === '전체' || c.o === ownerFilter).sort((p,q)=>p.y-q.y || p.n.localeCompare(q.n));
  $('ss-cables').innerHTML = `<thead><tr><th>케이블</th><th class="num">개통</th><th class="num">육양국</th><th>유형</th><th class="num">새 쌍</th><th>요충</th><th>공급사</th></tr></thead><tbody>` +
    list.map((c, i) => `<tr data-i="${i}" style="cursor:pointer"><td class="w">${c.n}</td><td class="num">${c.y}</td><td class="num">${c.c.length}</td><td>${c.t}</td><td class="num">${c.np}/${c.tp}</td><td>${(c.k||[]).map(k=>D.choke_names[k]).join(', ')||'–'}</td><td>${c.p}</td></tr>`).join('') + `</tbody>`;
  $('ss-cables').querySelectorAll('tbody tr[data-i]').forEach(tr => tr.onclick = () => {
    const nx = tr.nextElementSibling; if (nx && nx.classList.contains('ss-row-more')) { nx.remove(); return; }
    const c = list[+tr.dataset.i]; const more = document.createElement('tr'); more.className = 'ss-row-more';
    more.innerHTML = `<td colspan="7" class="w">${c.c.map(x => `<span class="ss-tag">${ko(x)}</span>`).join('')}<div class="small" style="margin-top:6px">소유: ${c.ow.join(', ') || '미상'}</div></td>`; tr.after(more); });
  // 그림 4 블록
  const KEY = new Set(['United States','China','South Korea','Japan']);
  const blocHTML = (lab, G) => { const {groups, q} = louvain(G.adj); groups.sort((p,q)=>q.length-p.length);
    return `<div><h3>${lab} <span class="small">국가 ${G.n} · 블록 ${groups.length} · 모듈러리티 ${q.toFixed(2)}</span></h3>` + groups.filter(g => g.length > 1).map(g => {
      const mem = g.sort((p,q)=>G.M[q].s-G.M[p].s); const head = mem.slice(0, 10);
      return `<div class="ss-bloc">${head.map(v => KEY.has(v) ? `<b class="k">${ko(v)}</b>` : ko(v)).join(', ')}${mem.length > 10 ? ` <span class="small">외 ${mem.length-10}</span>` : ''}${mem.slice(10).some(v=>KEY.has(v)) ? ' <span class="small">(' + mem.slice(10).filter(v=>KEY.has(v)).map(ko).join(', ') + ' 포함)</span>' : ''}</div>`; }).join('') + `</div>`; };
  $('blocs').innerHTML = blocHTML(LA, GA) + blocHTML(LB, GB);
  // 그림 6 국가 상세
  const sel = $('cty'), allc = [...new Set([...GA.nodes, ...GB.nodes])].sort((p,q) => ko(p).localeCompare(ko(q)));
  const curC = sel.value || 'South Korea';
  sel.innerHTML = allc.map(v => `<option value="${v}"${v===curC?' selected':''}>${ko(v)}</option>`).join('');
  const egoHTML = (lab, G, cs) => { const nb = G.adj.get(curC); const M = G.M[curC];
    const items = nb ? [...nb].sort((p,q)=>q[1]-p[1]) : [];
    const cab = cs.filter(c => c.c.includes(curC)).sort((p,q)=>p.y-q.y);
    return `<div><h3>${lab} <span class="small">${M ? `연결강도 ${M.s}(${M.rs}위) · 상대국 ${M.d} · 케이블 ${M.c}` : '국제 케이블 없음'}</span></h3>`
      + (items.length ? `<div>${items.map(([u,w]) => `<span class="ss-tag">${ko(u)} ${w}</span>`).join('')}</div>` : '')
      + (cab.length ? `<p class="small" style="margin-top:10px">${cab.map(c => `${c.n}(${c.y})`).join(', ')}</p>` : '') + `</div>`; };
  $('ego').innerHTML = egoHTML(LA, GA, CA) + egoHTML(LB, GB, CB);
  // 전체 표
  const all = [...new Set([...GA.nodes, ...GB.nodes])];
  const qv = $('q').value.trim();
  const rows = all.filter(v => !qv || ko(v).includes(qv) || v.toLowerCase().includes(qv.toLowerCase()))
    .sort((p,q) => (GB.M[p]?.['r'+mk] ?? 999) - (GB.M[q]?.['r'+mk] ?? 999) || (GA.M[p]?.['r'+mk] ?? 999) - (GA.M[q]?.['r'+mk] ?? 999));
  $('ss-table').innerHTML = `<thead><tr><th>국가</th><th class="num">${LA}</th><th class="num">순위</th><th class="num">${LB}</th><th class="num">순위</th><th class="num">순위 변화</th></tr></thead><tbody>` +
    rows.map(v => { const a = GA.M[v], b = GB.M[v]; const dr = a && b ? a['r'+mk] - b['r'+mk] : null;
      return `<tr><td>${ko(v)}</td><td class="num">${a?fmt(mk,a[mk]):'–'}</td><td class="num">${a?a['r'+mk]:'–'}</td><td class="num">${b?fmt(mk,b[mk]):'–'}</td><td class="num">${b?b['r'+mk]:'–'}</td><td class="num">${dr==null?'–':dr>0?'▲'+dr:dr<0?'▼'+(-dr):'–'}</td></tr>`; }).join('') + `</tbody>`;
}
for (const id of ['a0','a1','b0','b1','metric','retired','ex2a','exbig','cty']) $(id).addEventListener('change', render);
$('q').addEventListener('input', render);
let rz; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(render, 200); });
render();
})();
</script>"""


def build(out: Path) -> list[dict]:
    if not core.SEED.is_file():
        return []
    data = core.load()
    res = core.compute(data)
    slim = [{"n": c["name"], "y": c["rfs"], "c": c["countries"], "s": c["src"], "o": core.owner_group(c),
             "p": core.supplier_group(c), "k": c["choke"], "ow": c["owners"]} for c in data["cables"]]
    payload = {"as_of": data["as_of"], "sources": data["sources"], "choke_names": res["choke_names"], "ko": KO, "cables": slim}
    (out / "subsea.json").write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    pac_html = ""
    pac_meta = ("-", "-", 0.0)
    if pac.SEED.is_file():
        pdata = pac.load()
        (out / "subsea_pacific.json").write_text(json.dumps(pdata, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        def _row(r: dict) -> str:
            link = '<a href="%s" target="_blank" rel="noopener">출처</a>' % html.escape(r["src"]) if r["src"] else ""
            note = " " + html.escape(r["note"]) if r.get("note") else ""
            tb = "" if r["tbps"] is None else str(r["tbps"])
            return ("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td style='text-align:right'>%s</td><td>%s%s</td></tr>"
                    % (html.escape(r["panel"]), html.escape(r["name"]), r["rfs"], html.escape(", ".join(r["major"])), tb, link, note))
        trs = "".join(_row(r) for r in pac.table(pdata))
        built = pac.build(pdata)
        sm = pac.summary(pdata, built)
        p1, p2 = pdata["periods"]["1"], pdata["periods"]["2"]
        n2 = built["nets"]["2"]["w"]
        sg_us, sg_cn = n2.get(("미국", "싱가포르"), 0.0), n2.get(("싱가포르", "중국"), 0.0)
        pac_meta = (sm["1"]["cables"], sm["2"]["cables"], sm["1"]["us_cn"])
        pac_html = (
            '<section class="section"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
            f'태평양 주요 12개국 해저케이블 망: {p1[0]}~{p1[1]}년 개통 vs {p2[0]}~{p2[1]}년 개통</span></div>'
            f'<div class="panel-body"><div style="width:100%;min-width:0">{pac.svg(pdata, standalone=False, built=built)}</div>'
            '<ul class="note" style="margin:12px 0 0 18px;padding:0;line-height:1.7">'
            f'<li>{p1[0]}~{p1[1]}년 개통 케이블에서는 미국과 중국이 일본, 대만, 한국과 함께 한 군집(보라)이다. 미중 직결은 TPE, AAG, NCP 3건, {sm["1"]["us_cn"]:.0f} Tbps.</li>'
            f'<li>{p2[0]}~{p2[1]}년 개통 케이블에는 미중 직결이 없다. 미국은 일본, 대만, 필리핀과(파랑), 중국은 베트남, 태국, 한국과(빨강) 따로 묶인다. '
            f'싱가포르는 미국({sg_us:.0f} Tbps)과 중국({sg_cn:.0f} Tbps)에 비슷하게 이어진 다리다.</li>'
            '<li>한국은 시기 2에 개통한 케이블이 SJC2 1건뿐이라 중국 군집에 들어갔다. 표본이 1건인 결과로, 한국의 진영 선택을 뜻하지 않는다.</li></ul>'
            '<details style="margin-top:12px"><summary>기준과 검토</summary><div class="note" style="line-height:1.7;margin-top:6px">'
            '<p><b>시기 경계.</b> 마지막 미중 직결 케이블 NCP(2017년 1월 FCC 허가, 2018년 개통)를 끝으로 잡았다. 이후 신청된 미중·홍콩 직결 4건은 모두 철회됐다(이와타 2026). 개통연도 기준이라 허가·계약 시점과는 몇 년 차이가 있다.</p>'
            '<p><b>선 굵기.</b> 케이블 설계 용량(Tbps)을 (착지국 수 − 1)로 나눠 국가 쌍마다 더했다(Newman 2001 공저 망 가중). 여러 나라에 착지하는 케이블을 이중으로 세지 않기 위해서다. 설계 용량은 실제 트래픽이 아니라 상한이며, 국가별 실제 트래픽은 공개 자료가 없다. 누적이 아니라 그 시기에 개통한 케이블만 쓴다.</p>'
            '<p><b>척도.</b> 시기 2의 용량이 시기 1의 몇 배라 Tbps 그대로면 시기 1 구조가 보이지 않는다. 선 굵기와 노드 크기는 그 시기 전체 용량 중 비중으로 맞췄다. 정확한 Tbps는 선에 마우스를 올리면 나온다.</p>'
            '<p><b>배치와 색.</b> 힘-기반 배치(Fruchterman-Reingold)라 위치는 연결 구조만 반영하고 지리와 무관하다. 색은 가중 Louvain 군집이며 난수 50개에서 모두 같은 군집이 나왔다.</p>'
            '<p><b>노드.</b> 홍콩은 중국, 괌·북마리아나·미국령 사모아는 미국에 넣었다. 착지국이 모두 아시아·태평양이고 12개국 중 2개국 이상에 착지하는 국제 케이블만 썼다(시기 1 25건, 시기 2 17건, 용량 미상 3건 제외).</p>'
            '<p><b>민감도.</b> 같은 길이 비교(2011~2018), 용량 분할 안 함, 홍콩 분리, 용량 대신 케이블 수, PLCN 원설계 용량(144 Tbps)으로 바꿔도 시기 1 미중 같은 군집, 시기 2 미중 분리, 한국의 시기 2 군집은 같다.</p>'
            '<p>형식: Hafner-Burton, Kahler, Montgomery(2009) Figure 1. 자료: TeleGeography(2026.12, CC BY-NC-SA 3.0), FCC 허가 문서, 운영사·공급사 발표.</p></div></details>'
            '<details style="margin-top:10px"><summary>케이블별 설계 용량과 출처</summary><div class="tablebox"><table>'
            '<thead><tr><th>시기</th><th>케이블</th><th>개통</th><th>주요국 착지</th><th>Tbps</th><th>출처·비고</th></tr></thead>'
            f'<tbody>{trs}</tbody></table></div></details></div></div></div></section>'
            '<section class="section"><div class="wrap"><h2 style="margin:8px 0 4px">참고: 전 세계 국가 망 비교 (1990~2016 vs 2017~2026, 케이블 수 기준)</h2>'
            '<p class="note" style="margin:0">아래는 대륙 구분 없이 전 세계 국제 케이블로 만든 이전 비교다. 연도와 지표를 바꿔 볼 수 있다.</p></div></section>')
    A, B = res["by"]["A"], res["by"]["B"]
    kr_a, kr_b = A["nodes"].get("South Korea", {}).get("rs"), B["nodes"].get("South Korea", {}).get("rs")
    pm = pac_meta if pac_html else ("-", "-", 0.0)
    hero = (f'<span class="eyebrow">Panel 3 · TeleGeography</span><h1>{html.escape(TITLE)}</h1>'
            '<p>태평양 주요국 망을 미중 직결 케이블이 있던 시기와 끊긴 시기로 나눠 비교한다.</p>'
            f'<div class="meta"><div>시기 1 케이블<b>{pm[0]}건</b></div><div>시기 2 케이블<b>{pm[1]}건</b></div>'
            f'<div>미중 직결 용량<b>{pm[2]:.0f} → 0 Tbps</b></div></div>')
    print(f"[subsea_site] 케이블 {len(slim)}건, 국제 A {A['n_intl']} · B {B['n_intl']}")
    return [{"file": "subsea.html", "title": f"{TITLE} · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": pac_html + BODY + SCRIPT, "current": "subsea.html", "asof": data["as_of"]}]


if __name__ == "__main__":
    print(__doc__)






