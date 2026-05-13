from flask import Flask, render_template, jsonify
import FinanceDataReader as fdr
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import traceback

app = Flask(__name__)

TARGET_DATE = '2026-05-11'
START_DATE  = '2025-07-01'
MAX_WORKERS = 15

scan_state = {
    'running': False, 'phase': '', 'progress': 0,
    'total': 0, 'results': [], 'done': False, 'error': None,
}
_lock = threading.Lock()
chart_cache = {}   # code → chart payload


# ── 공통 MA 계산 헬퍼 ────────────────────────────────────────────────────────

def load_ohlcv(code):
    return fdr.DataReader(code, START_DATE, TARGET_DATE)


def calc_ma(df, period=120):
    df = df.copy()
    df['MA120'] = df['Close'].rolling(period).mean()
    return df


# ── 스캔 워커 ────────────────────────────────────────────────────────────────

def fetch_and_calc(row):
    code   = str(row['Code']).zfill(6)
    name   = row['Name']
    market = row['Market']
    try:
        df = load_ohlcv(code)
        if len(df) < 120:
            return None
        df = calc_ma(df)
        last     = df.iloc[-1]
        current  = float(last['Close'])
        ma120    = float(last['MA120'])
        if pd.isna(ma120) or ma120 == 0 or current == 0:
            return None
        dev = (current - ma120) / ma120 * 100
        if abs(dev) > 10:
            return None
        return {
            'code': code, 'name': name, 'market': market,
            'current_price': int(current),
            'ma120': int(round(ma120)),
            'deviation': round(dev, 2),
            'above_ma': dev >= 0,
        }
    except Exception:
        return None


def run_scan():
    global scan_state, chart_cache
    chart_cache = {}
    with _lock:
        scan_state = {
            'running': True, 'phase': '종목 목록 수집 중...',
            'progress': 0, 'total': 0, 'results': [],
            'done': False, 'error': None,
        }
    try:
        kospi  = fdr.StockListing('KOSPI')[['Code', 'Name', 'Market']]
        kosdaq = fdr.StockListing('KOSDAQ')[['Code', 'Name', 'Market']]
        stocks = pd.concat([kospi, kosdaq], ignore_index=True).dropna(subset=['Code'])
        total  = len(stocks)

        with _lock:
            scan_state['total'] = total
            scan_state['phase'] = f'전체 {total}개 종목 병렬 스캔 중 (동시 {MAX_WORKERS}개)...'

        results    = []
        done_count = 0

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
            futures = {ex.submit(fetch_and_calc, row): None for _, row in stocks.iterrows()}
            for future in as_completed(futures):
                done_count += 1
                r = future.result()
                with _lock:
                    if r:
                        results.append(r)
                        results.sort(key=lambda x: abs(x['deviation']))
                        scan_state['results'] = results.copy()
                    scan_state['progress'] = int(done_count / total * 100)
                    scan_state['phase'] = (
                        f'스캔 중... {done_count}/{total} | 조건 충족: {len(results)}개'
                    )

        with _lock:
            scan_state['progress'] = 100
            scan_state['phase']    = f'완료! {len(results)}개 종목 발견'
    except Exception as e:
        with _lock:
            scan_state['error'] = traceback.format_exc()
            scan_state['phase'] = f'오류: {str(e)}'
    finally:
        with _lock:
            scan_state['running'] = False
            scan_state['done']    = True


# ── Flask 라우트 ──────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/scan/start', methods=['POST'])
def start_scan():
    with _lock:
        if scan_state.get('running'):
            return jsonify({'status': 'already_running'}), 400
    threading.Thread(target=run_scan, daemon=True).start()
    return jsonify({'status': 'started'})


@app.route('/api/scan/status')
def get_status():
    with _lock:
        return jsonify({
            'running': scan_state['running'],
            'phase':   scan_state['phase'],
            'progress': scan_state['progress'],
            'total':   scan_state['total'],
            'done':    scan_state['done'],
            'error':   scan_state['error'],
            'results_count': len(scan_state['results']),
            'results': scan_state['results'],
        })


@app.route('/api/scan/reset', methods=['POST'])
def reset_scan():
    global scan_state, chart_cache
    with _lock:
        if scan_state.get('running'):
            return jsonify({'status': 'scan_running'}), 400
        chart_cache = {}
        scan_state = {
            'running': False, 'phase': '', 'progress': 0,
            'total': 0, 'results': [], 'done': False, 'error': None,
        }
    return jsonify({'status': 'reset'})


@app.route('/api/chart/<code>')
def get_chart_data(code):
    code = code.zfill(6)
    if code in chart_cache:
        return jsonify(chart_cache[code])
    try:
        df = load_ohlcv(code)
        if df.empty:
            return jsonify({'error': 'no data'}), 404
        df = calc_ma(df)

        candles, ma_line, vol_line = [], [], []
        for date, row in df.iterrows():
            ds = date.strftime('%Y-%m-%d')
            candles.append({
                'time': ds,
                'open':  int(row['Open'])  if row['Open']  > 0 else int(row['Close']),
                'high':  int(row['High'])  if row['High']  > 0 else int(row['Close']),
                'low':   int(row['Low'])   if row['Low']   > 0 else int(row['Close']),
                'close': int(row['Close']),
            })
            vol_line.append({'time': ds, 'value': int(row['Volume']),
                             'color': '#e5393550' if row['Close'] >= row['Open'] else '#2563eb50'})
            if not pd.isna(row['MA120']):
                ma_line.append({'time': ds, 'value': round(float(row['MA120']), 2)})

        last_ma = float(df['MA120'].dropna().iloc[-1])
        payload = {
            'candles':      candles,
            'ma120':        ma_line,
            'volumes':      vol_line,
            'current_ma120': int(round(last_ma)),
            'band_upper':   int(round(last_ma * 1.10)),
            'band_lower':   int(round(last_ma * 0.90)),
        }
        chart_cache[code] = payload
        return jsonify(payload)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5001, threaded=True)
