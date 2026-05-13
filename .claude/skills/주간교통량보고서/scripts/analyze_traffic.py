# -*- coding: utf-8 -*-
"""
한국도로공사 교통량 Excel 데이터 분석 스크립트
입력: C:/Temp/traffic.xlsx (한글 경로 우회용 복사본)
출력: JSON 형태로 stdout에 분석 결과 출력
"""
import openpyxl, sys, json, datetime
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')

wb = openpyxl.load_workbook('C:/Temp/traffic.xlsx')
ws = wb[wb.sheetnames[0]]
rows = list(ws.iter_rows(min_row=2, values_only=True))

DAY_KOR = ['월', '화', '수', '목', '금', '토', '일']
ROUTE_COLORS = {
    '경부고속도로': '#3b82f6',
    '영동고속도로': '#10b981',
    '서해안고속도로': '#f59e0b',
    '남해고속도로': '#8b5cf6',
    '중부고속도로': '#ef4444',
}

dates, routes = set(), set()
total_vol = 0
all_speeds, all_vols = [], []
route_vol, route_speed = defaultdict(int), defaultdict(list)
hour_vol, hour_speed   = defaultdict(list), defaultdict(list)
day_vol, veh_vol       = defaultdict(int), defaultdict(int)
congestion_rows        = []

for row in rows:
    date_str, route, hour, veh, vol, speed = row
    if not all([date_str, route, hour, veh, vol, speed]):
        continue
    dates.add(str(date_str))
    routes.add(route)
    total_vol += vol
    all_speeds.append(speed)
    all_vols.append(vol)
    route_vol[route]    += vol
    route_speed[route].append(speed)
    hour_vol[hour].append(vol)
    hour_speed[hour].append(speed)
    veh_vol[veh]        += vol
    d = date_str if isinstance(date_str, datetime.datetime) else datetime.datetime.strptime(str(date_str)[:10], '%Y-%m-%d')
    day_vol[DAY_KOR[d.weekday()]] += vol
    if speed < 60:
        congestion_rows.append({'노선': route, '시간대': hour, '교통량': vol, '속도': speed})

avg_vol = sum(all_vols) / len(all_vols)
surge_rows = [
    {'노선': r[1], '시간대': r[2], '차종': r[3], '교통량': r[4]}
    for r in rows if r[4] and r[4] >= avg_vol * 1.5
]

sorted_dates = sorted(dates)
hour_avg = {h: sum(vs) / len(vs) for h, vs in hour_vol.items()}
hour_spd_avg = {h: sum(vs) / len(vs) for h, vs in hour_speed.items()}

result = {
    'period': {
        'start': sorted_dates[0],
        'end': sorted_dates[-1],
        'days': len(dates),
    },
    'kpi': {
        'total_vol': total_vol,
        'avg_speed': round(sum(all_speeds) / len(all_speeds), 1),
        'congestion_count': len(congestion_rows),
        'surge_count': len(surge_rows),
        'avg_vol_per_record': round(avg_vol, 1),
    },
    'routes': [
        {
            'name': r,
            'vol': v,
            'pct': round(v / total_vol * 100, 1),
            'avg_speed': round(sum(route_speed[r]) / len(route_speed[r]), 1),
            'color': ROUTE_COLORS.get(r, '#64748b'),
        }
        for r, v in sorted(route_vol.items(), key=lambda x: -x[1])
    ],
    'vehicles': [
        {'name': v, 'vol': c, 'pct': round(c / total_vol * 100, 1)}
        for v, c in sorted(veh_vol.items(), key=lambda x: -x[1])
    ],
    'hours': [
        {
            'hour': h,
            'avg_vol': round(hour_avg[h], 0),
            'avg_speed': round(hour_spd_avg[h], 1),
        }
        for h, _ in sorted(hour_avg.items(), key=lambda x: -x[1])
    ],
    'days': [
        {'day': d, 'vol': day_vol[d], 'pct': round(day_vol[d] / total_vol * 100, 1)}
        for d in DAY_KOR
    ],
    'congestion_top5': sorted(congestion_rows, key=lambda x: x['속도'])[:5],
    'surge_top5': sorted(surge_rows, key=lambda x: -x['교통량'])[:5],
}

print(json.dumps(result, ensure_ascii=False, indent=2))
