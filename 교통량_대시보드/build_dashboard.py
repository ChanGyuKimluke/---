import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'C:\Users\L2404161\AppData\Local\Temp\traffic_json.json', encoding='utf-8') as f:
    raw = json.load(f)

data_str = json.dumps(raw, ensure_ascii=False)

html = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>한국도로공사 교통량 모니터링 대시보드</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#0b0f1a;--surface:#131929;--surface2:#1c2540;--border:#243058;
  --accent:#3b82f6;--accent2:#10b981;--warn:#f59e0b;--danger:#ef4444;
  --text:#e2e8f0;--muted:#64748b;--muted2:#94a3b8;
}
body{background:var(--bg);color:var(--text);font-family:'Segoe UI','Apple SD Gothic Neo',sans-serif;min-height:100vh}
header{background:linear-gradient(135deg,#0f1e3d 0%,#162952 100%);border-bottom:1px solid var(--border);padding:0 2rem;height:68px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:100}
.hdr-left{display:flex;align-items:center;gap:1rem}
.hdr-logo{width:44px;height:44px;background:var(--accent);border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:1.4rem}
.hdr-title h1{font-size:1.1rem;font-weight:700;letter-spacing:-.01em}
.hdr-title p{font-size:.75rem;color:var(--muted2);margin-top:.1rem}
.hdr-right{display:flex;align-items:center;gap:1rem}
.hdr-badge{background:rgba(59,130,246,.15);border:1px solid rgba(59,130,246,.3);border-radius:6px;padding:.3rem .75rem;font-size:.78rem;color:#93c5fd}
.hdr-time{font-size:.8rem;color:var(--muted2)}
.container{max-width:1600px;margin:0 auto;padding:1.5rem 2rem}
.filter-panel{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:1rem 1.5rem;margin-bottom:1.5rem;display:flex;flex-wrap:wrap;gap:1rem;align-items:center}
.filter-group{display:flex;flex-direction:column;gap:.35rem}
.filter-label{font-size:.72rem;font-weight:600;color:var(--muted2);text-transform:uppercase;letter-spacing:.05em}
.filter-chips{display:flex;gap:.4rem;flex-wrap:wrap}
.chip{padding:.3rem .8rem;border-radius:20px;border:1px solid var(--border);background:transparent;color:var(--muted2);font-size:.8rem;cursor:pointer;transition:all .15s;white-space:nowrap}
.chip:hover{border-color:var(--accent);color:var(--accent)}
.chip.active{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
.filter-divider{width:1px;background:var(--border);align-self:stretch;margin:0 .5rem}
.filter-time{display:flex;gap:.5rem;align-items:center}
.filter-time select{background:var(--surface2);border:1px solid var(--border);border-radius:6px;color:var(--text);padding:.3rem .6rem;font-size:.82rem;outline:none}
.reset-btn{margin-left:auto;padding:.35rem .9rem;border-radius:6px;border:1px solid var(--border);background:transparent;color:var(--muted2);font-size:.8rem;cursor:pointer;transition:all .15s}
.reset-btn:hover{border-color:var(--danger);color:var(--danger)}
.kpi-row{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-bottom:1.5rem}
.kpi-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:1.25rem 1.5rem;position:relative;overflow:hidden}
.kpi-card::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;border-radius:12px 12px 0 0}
.kpi-card.blue::before{background:var(--accent)}
.kpi-card.green::before{background:var(--accent2)}
.kpi-card.yellow::before{background:var(--warn)}
.kpi-card.red::before{background:var(--danger)}
.kpi-label{font-size:.75rem;color:var(--muted2);font-weight:600;text-transform:uppercase;letter-spacing:.04em;margin-bottom:.5rem}
.kpi-value{font-size:2rem;font-weight:800;line-height:1;margin-bottom:.25rem}
.kpi-sub{font-size:.78rem;color:var(--muted2)}
.kpi-card.blue .kpi-value{color:#60a5fa}
.kpi-card.green .kpi-value{color:#34d399}
.kpi-card.yellow .kpi-value{color:#fbbf24}
.kpi-card.red .kpi-value{color:#f87171}
.charts-top{display:grid;grid-template-columns:2fr 1fr;gap:1.25rem;margin-bottom:1.25rem}
.charts-mid{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem;margin-bottom:1.25rem}
.chart-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:1.25rem}
.chart-header{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:1rem}
.chart-title{font-size:.9rem;font-weight:700}
.chart-sub{font-size:.75rem;color:var(--muted2);margin-top:.15rem}
.chart-badge{padding:.2rem .6rem;border-radius:4px;font-size:.7rem;font-weight:700}
.chart-canvas-wrap{position:relative;height:240px}
.bottom-grid{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem}
.table-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;overflow:hidden}
.table-header{padding:1rem 1.25rem;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center}
.table-title{font-size:.9rem;font-weight:700}
table{width:100%;border-collapse:collapse;font-size:.82rem}
thead th{background:var(--surface2);padding:.65rem 1rem;text-align:left;font-size:.72rem;font-weight:700;color:var(--muted2);text-transform:uppercase;letter-spacing:.04em;border-bottom:1px solid var(--border)}
tbody tr{border-bottom:1px solid var(--border);transition:background .1s}
tbody tr:last-child{border-bottom:none}
tbody tr:hover{background:var(--surface2)}
td{padding:.6rem 1rem}
.rank-badge{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:50%;font-size:.72rem;font-weight:800}
.rank-1{background:#ef4444;color:#fff}.rank-2{background:#f97316;color:#fff}.rank-3{background:#f59e0b;color:#fff}
.rank-4,.rank-5{background:var(--surface2);color:var(--muted2)}
.speed-low{color:#f87171;font-weight:700}.speed-mid{color:#fbbf24;font-weight:700}.speed-ok{color:#34d399}
.vol-high{color:#f87171;font-weight:700}
.alert-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;overflow:hidden}
.alert-header{padding:1rem 1.25rem;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center}
.alert-list{padding:.75rem;display:flex;flex-direction:column;gap:.5rem;max-height:340px;overflow-y:auto}
.alert-item{display:flex;gap:.75rem;align-items:flex-start;background:var(--surface2);border-radius:8px;padding:.75rem 1rem;border-left:3px solid transparent}
.alert-item.danger{border-left-color:var(--danger);background:rgba(239,68,68,.06)}
.alert-item.warn{border-left-color:var(--warn);background:rgba(245,158,11,.06)}
.alert-icon{font-size:1.1rem;flex-shrink:0;margin-top:.05rem}
.alert-title{font-size:.82rem;font-weight:700;margin-bottom:.15rem}
.alert-desc{font-size:.75rem;color:var(--muted2)}
.badge-danger{background:rgba(239,68,68,.2);color:#f87171;padding:.15rem .5rem;border-radius:4px;font-size:.68rem;font-weight:700;margin-left:.4rem}
.badge-warn{background:rgba(245,158,11,.2);color:#fbbf24;padding:.15rem .5rem;border-radius:4px;font-size:.68rem;font-weight:700;margin-left:.4rem}
.no-alert{text-align:center;padding:2rem;color:var(--muted2);font-size:.85rem}
::-webkit-scrollbar{width:6px;height:6px}::-webkit-scrollbar-track{background:var(--surface)}::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px}
@media(max-width:1100px){.kpi-row{grid-template-columns:repeat(2,1fr)}.charts-top,.charts-mid,.bottom-grid{grid-template-columns:1fr}}
@media(max-width:640px){.container{padding:1rem}.kpi-row{grid-template-columns:1fr 1fr}header{padding:0 1rem}}
</style>
</head>
<body>
<header>
  <div class="hdr-left">
    <div class="hdr-logo">🛣️</div>
    <div class="hdr-title">
      <h1>한국도로공사 교통량 모니터링 대시보드</h1>
      <p>노선별·시간대별 실시간 교통량 분석 시스템</p>
    </div>
  </div>
  <div class="hdr-right">
    <div class="hdr-badge">📅 2026.04.01 – 04.07</div>
    <div class="hdr-time" id="nowTime"></div>
  </div>
</header>
<div class="container">
  <div class="filter-panel">
    <div class="filter-group">
      <div class="filter-label">노선 선택</div>
      <div class="filter-chips" id="routeChips">
        <button class="chip active" data-val="ALL">전체</button>
        <button class="chip" data-val="경부고속도로">경부</button>
        <button class="chip" data-val="영동고속도로">영동</button>
        <button class="chip" data-val="서해안고속도로">서해안</button>
        <button class="chip" data-val="남해고속도로">남해</button>
        <button class="chip" data-val="중부고속도로">중부</button>
      </div>
    </div>
    <div class="filter-divider"></div>
    <div class="filter-group">
      <div class="filter-label">시간대 범위</div>
      <div class="filter-time">
        <select id="hourFrom">__FROM_OPTS__</select>
        <span style="color:var(--muted2)">~</span>
        <select id="hourTo">__TO_OPTS__</select>
      </div>
    </div>
    <div class="filter-divider"></div>
    <div class="filter-group">
      <div class="filter-label">요일</div>
      <div class="filter-chips" id="dayChips">
        <button class="chip active" data-val="ALL">전체</button>
        <button class="chip" data-val="월">월</button>
        <button class="chip" data-val="화">화</button>
        <button class="chip" data-val="수">수</button>
        <button class="chip" data-val="목">목</button>
        <button class="chip" data-val="금">금</button>
        <button class="chip" data-val="토">토</button>
        <button class="chip" data-val="일">일</button>
      </div>
    </div>
    <button class="reset-btn" onclick="resetFilters()">↺ 초기화</button>
  </div>

  <div class="kpi-row">
    <div class="kpi-card blue"><div class="kpi-label">총 교통량</div><div class="kpi-value" id="kpiTotal">-</div><div class="kpi-sub">필터 적용 기간 누적</div></div>
    <div class="kpi-card green"><div class="kpi-label">평균 속도</div><div class="kpi-value" id="kpiSpeed">-</div><div class="kpi-sub">km/h 전 구간 평균</div></div>
    <div class="kpi-card yellow"><div class="kpi-label">정체 구간</div><div class="kpi-value" id="kpiCongestion">-</div><div class="kpi-sub">속도 60km/h 미만 시간대</div></div>
    <div class="kpi-card red"><div class="kpi-label">급증 경보</div><div class="kpi-value" id="kpiAlert">-</div><div class="kpi-sub">평균 대비 1.5배 초과 구간</div></div>
  </div>

  <div class="charts-top">
    <div class="chart-card">
      <div class="chart-header">
        <div><div class="chart-title">시간대별 교통량 추이</div><div class="chart-sub">24시간 교통량 합계 및 평균 속도</div></div>
        <span class="chart-badge" style="background:rgba(59,130,246,.15);color:#60a5fa">라인+바 차트</span>
      </div>
      <div class="chart-canvas-wrap"><canvas id="hourlyChart"></canvas></div>
    </div>
    <div class="chart-card">
      <div class="chart-header">
        <div><div class="chart-title">차종별 교통량 구성</div><div class="chart-sub">선택 노선 차종 비율</div></div>
        <span class="chart-badge" style="background:rgba(16,185,129,.15);color:#34d399">도넛 차트</span>
      </div>
      <div class="chart-canvas-wrap"><canvas id="typeChart"></canvas></div>
    </div>
  </div>

  <div class="charts-mid">
    <div class="chart-card">
      <div class="chart-header">
        <div><div class="chart-title">요일별 교통량 추이</div><div class="chart-sub">월~일 일별 총 교통량</div></div>
        <span class="chart-badge" style="background:rgba(245,158,11,.15);color:#fbbf24">바 차트</span>
      </div>
      <div class="chart-canvas-wrap"><canvas id="dailyChart"></canvas></div>
    </div>
    <div class="chart-card">
      <div class="chart-header">
        <div><div class="chart-title">노선별 교통량 비교</div><div class="chart-sub">노선별 총 교통량</div></div>
        <span class="chart-badge" style="background:rgba(139,92,246,.15);color:#a78bfa">가로 바</span>
      </div>
      <div class="chart-canvas-wrap"><canvas id="routeChart"></canvas></div>
    </div>
  </div>

  <div class="bottom-grid">
    <div class="table-card">
      <div class="table-header">
        <div class="table-title">🚨 정체 시간대 Top 5</div>
        <span style="font-size:.75rem;color:var(--muted2)">속도 낮은 순</span>
      </div>
      <table>
        <thead><tr><th>#</th><th>노선</th><th>시간대</th><th>요일</th><th>교통량(대)</th><th>평균속도</th></tr></thead>
        <tbody id="congestionTable"></tbody>
      </table>
    </div>
    <div class="alert-card">
      <div class="alert-header">
        <div class="table-title">⚡ 통행량 급증 경고</div>
        <span style="font-size:.75rem;color:var(--muted2)">평균 대비 1.5배↑</span>
      </div>
      <div class="alert-list" id="alertList"></div>
    </div>
  </div>
</div>

<script>
const RAW = __DATA__;
const HOUR_LABELS = Array.from({length:24},(_,i)=>String(i).padStart(2,'0')+'시');
const ROUTE_COLORS = {'경부고속도로':'#3b82f6','영동고속도로':'#10b981','서해안고속도로':'#f59e0b','남해고속도로':'#8b5cf6','중부고속도로':'#ef4444'};
const DAY_ORDER = ['월','화','수','목','금','토','일'];
let selRoute='ALL', selDay='ALL', selHourFrom=0, selHourTo=23;
let charts={};

function getHourInt(s){return parseInt(s);}
function filtered(){
  return RAW.agg.filter(r=>{
    const h=getHourInt(r['시간대']);
    return (selRoute==='ALL'||r['노선']===selRoute)&&(selDay==='ALL'||r['요일']===selDay)&&h>=selHourFrom&&h<=selHourTo;
  });
}
function filteredByType(){
  return RAW.by_type.filter(r=>selRoute==='ALL'||r['노선']===selRoute);
}

function updateKPI(data){
  const total=data.reduce((s,r)=>s+r['총교통량'],0);
  const avgSpd=data.length?(data.reduce((s,r)=>s+r['평균속도'],0)/data.length).toFixed(1):0;
  const congestion=data.filter(r=>r['평균속도']<60).length;
  const byHour={};
  data.forEach(r=>{const h=r['시간대'];if(!byHour[h])byHour[h]=[];byHour[h].push(r['총교통량']);});
  const avgByHour={};
  Object.entries(byHour).forEach(([h,vs])=>{avgByHour[h]=vs.reduce((a,b)=>a+b,0)/vs.length;});
  const alerts=data.filter(r=>r['총교통량']>=(avgByHour[r['시간대']]||0)*1.5).length;
  document.getElementById('kpiTotal').textContent=total.toLocaleString()+'대';
  document.getElementById('kpiSpeed').textContent=avgSpd+' km/h';
  document.getElementById('kpiCongestion').textContent=congestion;
  document.getElementById('kpiAlert').textContent=alerts;
}

function buildHourly(data){
  const bv={},bs={};
  HOUR_LABELS.forEach(h=>{bv[h]=[];bs[h]=[];});
  data.forEach(r=>{if(bv[r['시간대']]){bv[r['시간대']].push(r['총교통량']);bs[r['시간대']].push(r['평균속도']);}});
  const vols=HOUR_LABELS.map(h=>bv[h].length?bv[h].reduce((a,b)=>a+b,0)/bv[h].length:null);
  const spds=HOUR_LABELS.map(h=>bs[h].length?bs[h].reduce((a,b)=>a+b,0)/bs[h].length:null);
  if(charts.hourly)charts.hourly.destroy();
  charts.hourly=new Chart(document.getElementById('hourlyChart'),{
    type:'bar',
    data:{labels:HOUR_LABELS,datasets:[
      {label:'교통량(대)',data:vols,backgroundColor:'rgba(59,130,246,.5)',borderColor:'#3b82f6',borderWidth:1,yAxisID:'y',order:2},
      {label:'평균속도(km/h)',data:spds,type:'line',borderColor:'#10b981',backgroundColor:'rgba(16,185,129,.1)',borderWidth:2,pointRadius:2,yAxisID:'y2',tension:.35,order:1}
    ]},
    options:{responsive:true,maintainAspectRatio:false,interaction:{mode:'index',intersect:false},
      plugins:{legend:{labels:{color:'#94a3b8',font:{size:11}}},tooltip:{callbacks:{label:ctx=>ctx.dataset.label+': '+(ctx.parsed.y!=null?ctx.parsed.y.toFixed(1):'-')}}},
      scales:{
        x:{ticks:{color:'#64748b',font:{size:10}},grid:{color:'rgba(255,255,255,.04)'}},
        y:{ticks:{color:'#64748b',font:{size:10}},grid:{color:'rgba(255,255,255,.04)'},title:{display:true,text:'교통량(대)',color:'#64748b',font:{size:10}}},
        y2:{position:'right',ticks:{color:'#10b981',font:{size:10}},grid:{display:false},title:{display:true,text:'km/h',color:'#10b981',font:{size:10}},min:0,max:120}
      }
    }
  });
}

function buildType(data){
  const bt={};
  data.forEach(r=>{bt[r['차종']]=(bt[r['차종']]||0)+r['교통량(대)'];});
  const labels=Object.keys(bt),vals=Object.values(bt);
  const colors=['#3b82f6','#10b981','#f59e0b','#8b5cf6','#ef4444'];
  if(charts.type)charts.type.destroy();
  charts.type=new Chart(document.getElementById('typeChart'),{
    type:'doughnut',
    data:{labels,datasets:[{data:vals,backgroundColor:colors,borderColor:'#131929',borderWidth:2,hoverOffset:6}]},
    options:{responsive:true,maintainAspectRatio:false,cutout:'65%',
      plugins:{legend:{position:'right',labels:{color:'#94a3b8',font:{size:11},padding:12}},
        tooltip:{callbacks:{label:ctx=>{const t=vals.reduce((a,b)=>a+b,0);return ctx.label+': '+ctx.raw.toLocaleString()+'대 ('+((ctx.raw/t)*100).toFixed(1)+'%)';}}}
      }
    }
  });
}

function buildDaily(data){
  const bd={};
  DAY_ORDER.forEach(d=>bd[d]=0);
  data.forEach(r=>{if(bd[r['요일']]!==undefined)bd[r['요일']]+=r['총교통량'];});
  const vols=DAY_ORDER.map(d=>bd[d]);
  const colors=DAY_ORDER.map(d=>d==='토'?'rgba(139,92,246,.7)':d==='일'?'rgba(239,68,68,.7)':'rgba(59,130,246,.6)');
  if(charts.daily)charts.daily.destroy();
  charts.daily=new Chart(document.getElementById('dailyChart'),{
    type:'bar',
    data:{labels:DAY_ORDER.map(d=>d+'요일'),datasets:[{label:'총 교통량(대)',data:vols,backgroundColor:colors,borderRadius:4,borderSkipped:false}]},
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{display:false},tooltip:{callbacks:{label:ctx=>ctx.raw.toLocaleString()+'대'}}},
      scales:{x:{ticks:{color:'#64748b',font:{size:11}},grid:{display:false}},y:{ticks:{color:'#64748b',font:{size:10}},grid:{color:'rgba(255,255,255,.04)'}}}
    }
  });
}

function buildRoute(data){
  const ROUTES=['경부고속도로','영동고속도로','서해안고속도로','남해고속도로','중부고속도로'];
  const br={};
  ROUTES.forEach(r=>br[r]=0);
  data.forEach(r=>{if(br[r['노선']]!==undefined)br[r['노선']]+=r['총교통량'];});
  const labels=ROUTES.map(r=>r.replace('고속도로',''));
  const vols=ROUTES.map(r=>br[r]);
  const colors=ROUTES.map(r=>ROUTE_COLORS[r]||'#64748b');
  if(charts.route)charts.route.destroy();
  charts.route=new Chart(document.getElementById('routeChart'),{
    type:'bar',
    data:{labels,datasets:[{label:'총 교통량(대)',data:vols,backgroundColor:colors.map(c=>c+'99'),borderColor:colors,borderWidth:1.5,borderRadius:4}]},
    options:{indexAxis:'y',responsive:true,maintainAspectRatio:false,
      plugins:{legend:{display:false},tooltip:{callbacks:{label:ctx=>ctx.raw.toLocaleString()+'대'}}},
      scales:{x:{ticks:{color:'#64748b',font:{size:10}},grid:{color:'rgba(255,255,255,.04)'}},y:{ticks:{color:'#94a3b8',font:{size:11}},grid:{display:false}}}
    }
  });
}

function buildTable(data){
  const sorted=[...data].sort((a,b)=>a['평균속도']-b['평균속도']).slice(0,5);
  const tbody=document.getElementById('congestionTable');
  if(!sorted.length){tbody.innerHTML='<tr><td colspan="6" style="text-align:center;padding:1.5rem;color:var(--muted2)">정체 구간 없음</td></tr>';return;}
  tbody.innerHTML=sorted.map((r,i)=>{
    const spd=r['평균속도'];
    const sc=spd<50?'speed-low':spd<70?'speed-mid':'speed-ok';
    const color=ROUTE_COLORS[r['노선']]||'#fff';
    return '<tr><td><span class="rank-badge rank-'+(i+1)+'">'+(i+1)+'</span></td>'
      +'<td style="color:'+color+';font-weight:600">'+r['노선'].replace('고속도로','')+'</td>'
      +'<td>'+r['시간대']+'</td><td>'+r['요일']+'요일</td>'
      +'<td class="vol-high">'+r['총교통량'].toLocaleString()+'</td>'
      +'<td class="'+sc+'">'+spd+' km/h</td></tr>';
  }).join('');
}

function buildAlerts(data){
  const byHour={};
  data.forEach(r=>{const h=r['시간대'];if(!byHour[h])byHour[h]=[];byHour[h].push(r['총교통량']);});
  const avgByHour={};
  Object.entries(byHour).forEach(([h,vs])=>{avgByHour[h]=vs.reduce((a,b)=>a+b,0)/vs.length;});
  const alerts=data
    .filter(r=>r['총교통량']>=(avgByHour[r['시간대']]||0)*1.5)
    .map(r=>({...r,ratio:r['총교통량']/(avgByHour[r['시간대']]||1)}))
    .sort((a,b)=>b.ratio-a.ratio).slice(0,15);
  const el=document.getElementById('alertList');
  if(!alerts.length){el.innerHTML='<div class="no-alert">현재 필터 조건에서 급증 경고 없음</div>';return;}
  el.innerHTML=alerts.map(r=>{
    const isDanger=r.ratio>=2;
    const color=ROUTE_COLORS[r['노선']]||'#fff';
    return '<div class="alert-item '+(isDanger?'danger':'warn')+'">'
      +'<div class="alert-icon">'+(isDanger?'🔴':'🟡')+'</div>'
      +'<div class="alert-body">'
      +'<div class="alert-title" style="color:'+color+'">'+r['노선']
      +' <span style="color:var(--muted2);font-weight:400">'+r['시간대']+' ('+r['요일']+'요일)</span>'
      +'<span class="'+(isDanger?'badge-danger':'badge-warn')+'">'+(isDanger?'위험':'주의')+'</span></div>'
      +'<div class="alert-desc">교통량 '+r['총교통량'].toLocaleString()+'대 — 평균 대비 '
      +'<strong style="color:'+(isDanger?'#f87171':'#fbbf24')+'">'+r.ratio.toFixed(1)+'배</strong>'
      +' | 평균속도 '+r['평균속도']+'km/h</div>'
      +'</div></div>';
  }).join('');
}

function render(){
  const f=filtered(),ft=filteredByType();
  updateKPI(f);buildHourly(f);buildType(ft);buildDaily(f);buildRoute(f);buildTable(f);buildAlerts(f);
}

document.getElementById('routeChips').addEventListener('click',e=>{
  const btn=e.target.closest('.chip');if(!btn)return;
  document.querySelectorAll('#routeChips .chip').forEach(b=>b.classList.remove('active'));
  btn.classList.add('active');selRoute=btn.dataset.val;render();
});
document.getElementById('dayChips').addEventListener('click',e=>{
  const btn=e.target.closest('.chip');if(!btn)return;
  document.querySelectorAll('#dayChips .chip').forEach(b=>b.classList.remove('active'));
  btn.classList.add('active');selDay=btn.dataset.val;render();
});
document.getElementById('hourFrom').addEventListener('change',e=>{
  selHourFrom=parseInt(e.target.value);
  if(selHourFrom>selHourTo){selHourTo=selHourFrom;document.getElementById('hourTo').value=selHourTo;}
  render();
});
document.getElementById('hourTo').addEventListener('change',e=>{
  selHourTo=parseInt(e.target.value);
  if(selHourTo<selHourFrom){selHourFrom=selHourTo;document.getElementById('hourFrom').value=selHourFrom;}
  render();
});
function resetFilters(){
  selRoute='ALL';selDay='ALL';selHourFrom=0;selHourTo=23;
  document.querySelectorAll('#routeChips .chip').forEach((b,i)=>b.classList.toggle('active',i===0));
  document.querySelectorAll('#dayChips .chip').forEach((b,i)=>b.classList.toggle('active',i===0));
  document.getElementById('hourFrom').value=0;document.getElementById('hourTo').value=23;
  render();
}
function updateClock(){const n=new Date();document.getElementById('nowTime').textContent=n.toLocaleString('ko-KR',{hour:'2-digit',minute:'2-digit',second:'2-digit'});}
setInterval(updateClock,1000);updateClock();
render();
</script>
</body>
</html>"""

from_opts = ''.join(f'<option value="{i}">{i:02d}시</option>' for i in range(24))
to_opts   = ''.join(f'<option value="{i}"{" selected" if i==23 else ""}>{i:02d}시</option>' for i in range(24))
html = html.replace('__FROM_OPTS__', from_opts)
html = html.replace('__TO_OPTS__', to_opts)
html = html.replace('__DATA__', data_str)

out = r'C:\Users\L2404161\Desktop\도로공사_바이브코딩\교통량_대시보드.html'
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
print(f"완료! 파일 크기: {len(html):,} bytes")
print(f"저장 위치: {out}")
