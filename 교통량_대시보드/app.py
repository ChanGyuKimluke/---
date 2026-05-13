from flask import Flask, render_template, jsonify, request
from pykrx import stock
import pandas as pd
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

app = Flask(__name__)

_cache = {
    'results': None,
    'status': 'idle',
    'progress': 0,
    'total': 0,
    'message': '',
    'last_updated': None,
}
_lock = threading.Lock()


def update_cache(**kwargs):
    with _lock:
        _cache.update(kwargs)


def get_trading_dates(n=130):
    end = datetime.now().strftime('%Y%m%d')
    start = (datetime.now() - timedelta(days=int(n * 1.8) + 20)).strftime('%Y%m%d')
    try:
        df = stock.get_market_ohlcv_by_date(start, end, "005930")
        dates = df.index.strftime('%Y%m%d').tolist()
        return dates[-n:]
    except Exception as e:
        print(f"get_trading_dates error: {e}")
        return []


def fetch_day_data(args):
    date, market = args
    try:
        df = stock.get_market_ohlcv_by_ticker(date, market=market)
        if df is not None and not df.empty:
            return date, market, df['종가'].to_dict()
    except Exception:
        pass
    return date, market, {}


def run_analysis():
    try:
        update_cache(status='running', message='거래일 목록 조회 중...', progress=0, total=0)

        trading_dates = get_trading_dates(130)
        if not trading_dates:
            update_cache(status='error', message='거래일 데이터를 가져올 수 없습니다.')
            return

        today = trading_dates[-1]
        tasks = [(d, m) for d in trading_dates for m in ["KOSPI", "KOSDAQ"]]
        total_tasks = len(tasks)
        update_cache(total=total_tasks, message=f'시세 데이터 수집 중... (약 {total_tasks}건)')

        kospi_daily = {}
        kosdaq_daily = {}
        completed = 0

        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = {executor.submit(fetch_day_data, t): t for t in tasks}
            for future in as_completed(futures):
                date, market, prices = future.result()
                if market == "KOSPI":
                    kospi_daily[date] = prices
                else:
                    kosdaq_daily[date] = prices
                completed += 1
                if completed % 10 == 0:
                    update_cache(progress=completed)

        update_cache(progress=total_tasks, message='종목명 조회 중...')

        try:
            kospi_tickers = stock.get_market_ticker_list(today, market="KOSPI")
            kosdaq_tickers = stock.get_market_ticker_list(today, market="KOSDAQ")
        except Exception:
            kospi_tickers = list({t for d in kospi_daily.values() for t in d})
            kosdaq_tickers = list({t for d in kosdaq_daily.values() for t in d})

        all_tickers = list(set(kospi_tickers) | set(kosdaq_tickers))
        names = {}

        def get_name(t):
            try:
                return t, stock.get_market_ticker_name(t)
            except Exception:
                return t, t

        with ThreadPoolExecutor(max_workers=50) as executor:
            for ticker, name in executor.map(get_name, all_tickers):
                names[ticker] = name

        update_cache(message='120일 이동평균선 계산 중...')

        results = []
        dates = sorted(trading_dates)

        for market, daily_data, tickers in [
            ("KOSPI", kospi_daily, kospi_tickers),
            ("KOSDAQ", kosdaq_daily, kosdaq_tickers),
        ]:
            for ticker in tickers:
                raw = [daily_data.get(d, {}).get(ticker) for d in dates]
                series = pd.Series(raw, dtype=float).replace(0, pd.NA)

                if series.dropna().count() < 120:
                    continue

                ma120 = series.rolling(window=120, min_periods=120).mean().iloc[-1]
                if pd.isna(ma120):
                    continue

                current_price = series.dropna().iloc[-1]
                if current_price <= ma120:
                    continue

                diff_pct = (current_price - ma120) / ma120 * 100
                results.append({
                    'ticker': ticker,
                    'name': names.get(ticker, ticker),
                    'market': market,
                    'current_price': int(current_price),
                    'ma120': round(float(ma120), 0),
                    'diff_pct': round(diff_pct, 2),
                })

        results.sort(key=lambda x: x['diff_pct'], reverse=True)

        update_cache(
            results=results,
            status='done',
            message=f'{len(results)}개 종목 발견',
            last_updated=datetime.now().strftime('%Y-%m-%d %H:%M'),
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        update_cache(status='error', message=f'오류 발생: {str(e)}')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/start', methods=['POST'])
def start():
    with _lock:
        if _cache['status'] == 'running':
            return jsonify({'status': 'already_running'})
    thread = threading.Thread(target=run_analysis, daemon=True)
    thread.start()
    return jsonify({'status': 'started'})


@app.route('/api/status')
def status():
    with _lock:
        return jsonify({
            'status': _cache['status'],
            'progress': _cache['progress'],
            'total': _cache['total'],
            'message': _cache['message'],
            'last_updated': _cache['last_updated'],
            'count': len(_cache['results']) if _cache['results'] else 0,
        })


@app.route('/api/results')
def results():
    market_filter = request.args.get('market', 'ALL')
    with _lock:
        if _cache['results'] is None:
            return jsonify({'error': '데이터 없음'}), 404
        data = _cache['results']
        if market_filter in ('KOSPI', 'KOSDAQ'):
            data = [r for r in data if r['market'] == market_filter]
        return jsonify({
            'results': data,
            'last_updated': _cache['last_updated'],
            'total': len(data),
        })


if __name__ == '__main__':
    app.run(debug=True, port=5000, use_reloader=False)
