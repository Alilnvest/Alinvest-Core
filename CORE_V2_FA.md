# Alinvest-Core 2.3.0 — راهنمای ماژول‌های بازار

این نسخه روی همان کتابخانهٔ `alinvest_codal` نسخهٔ ۱.۱۱ ساخته شده است:
همهٔ APIهای قبلی کدال بدون تغییر باقی مانده‌اند و ماژول‌های بازار به‌صورت
افزایشی اضافه شده‌اند. نام توزیع در PyPI از `Alinvest-Codal` به
`Alinvest-Core` تغییر کرده؛ نام ایمپورت (`alinvest_codal`) ثابت مانده است.

## ماژول‌ها

| ماژول | کاربرد |
|---|---|
| `alinvest_codal.tsetmc` | دادهٔ بازار از TSETMC: حل نماد، سابقهٔ قیمت/شاخص، اطلاعات نماد، عمق بازار، ریزمعاملات، سهامداران عمده، حقیقی/حقوقی، دیده‌بان بازار و آمار کلیدی |
| `alinvest_codal.tablou` | تابلوخوانی: قدرت خریدار حقیقی، سرانهٔ خرید/فروش، ورود/خروج پول حقیقی، حجم مشکوک و امتیاز نقدشوندگی (با فرمول شفاف) |
| `alinvest_codal.technical` | اندیکاتورهای تکنیکال با pandas خالص: SMA/EMA، RSI، MACD، Bollinger، ATR، Stochastic، ADX، روند و حمایت/مقاومت |
| `alinvest_codal.fundamental` | نسبت‌های بنیادی: P/E و مقایسه با گروه، P/S، حاشیه‌های سود، رشد و CAGR، نسبت بدهی و مقایسهٔ هم‌گروه |
| `alinvest_codal.screening` | اسکرینر یکپارچهٔ بازار (بنیادی + تابلوخوانی) با خروجی CSV/Excel/JSON |
| `alinvest_codal.quant` | پول هوشمند و جریان پول حقیقی، قدرت حرکت چندبازه‌ای (کافمن)، لگ‌های زیگزاگ |
| `alinvest_codal.stream` | استریمر polling دیده‌بان بازار: رویدادهای قفل/شکستن صف خریدوفروش و جهش حجم |
| `alinvest_codal.adjust` | تعدیل کامل قیمت: شکاف + افزایش سرمایه + سود نقدی در یک عامل |
| `alinvest_codal.quality` | کیفیت داده: اعتبارسنجی، گپ/جهش حجم، توقف، تازگی و امتیاز کیفیت |
| `alinvest_codal.events` | تقویم یکپارچهٔ رویدادهای شرکتی (افزایش سرمایه و DPS) |
| `alinvest_codal.backtest` | بک‌تست بدون look-ahead با کارمزد و تشخیص توقف |
| `alinvest_codal.warehouse` | انبار دادهٔ محلی افزایشی (CSV و Parquet اختیاری) |
| `alinvest_codal.alerts` | موتور قواعد هشدار روی استریمر بازار |
| `alinvest_codal.bulk` | دانلود یکجای چند نماد/کل بازار با پیشرفت و ذخیره در انبار |
| `alinvest_codal.intraday` | کندل‌های دقیقه‌ای از ریزمعاملات |
| `alinvest_codal.portfolio` | بک‌تست پرتفوی چندنمادی و walk-forward |
| `alinvest_codal.reporting` | گزارش Excel چندشیتی و HTML خودایستا |

## شروع سریع

```python
from alinvest_codal import tsetmc, tablou, technical, fundamental, screening

# حل زندهٔ نماد (شناسهٔ فعال + شناسه‌های قدیمی)
info = tsetmc.resolve_symbol("فولاد")
print(info.inscode, info.name)

# سابقهٔ روزانهٔ قیمت و اندیکاتورها
hist = tsetmc.get_price_history("فولاد")
enriched = technical.add_indicators(hist)
print(technical.analyze(hist))

# اطلاعات نماد (EPS برآوردی، P/E گروه، PSR، دامنهٔ نوسان)
print(tsetmc.get_instrument_info("فولاد"))

# حقیقی/حقوقی و قدرت خریدار
ct = tsetmc.get_client_types("فولاد")
print(tablou.buying_power(ct))

# عمق بازار و ریزمعاملات آخرین روز معاملاتیِ دارای داده
print(tsetmc.get_orderbook("فولاد").head())
print(tsetmc.get_trade_details("فولاد", timeframe="15m").head())

# سهامداران عمده
print(tsetmc.get_shareholders("فولاد").head())

# اسکن بازار: P/E حداکثر ۸ و امتیاز نقدشوندگی حداقل ۵۰
result = screening.scan_market(max_pe=8, min_liquidity_score=50)
print(result[["symbol", "pe", "liquidity_score"]].head(10))
screening.save_scan(result, "scan.csv")
```

## اتصال دادهٔ بازار به تحلیل بنیادی کدال

دادهٔ بازار (قیمت/حجم از TSETMC) و صورت‌های مالی (از کدال) دو منشأ جدا هستند؛
این کتابخانه هر دو را کنار هم می‌دهد تا خودتان نسبت‌ها را بسازید:

```python
from alinvest_codal import income_statement, tsetmc, fundamental

info = tsetmc.get_instrument_info("فولاد")       # EPS برآوردی + P/E گروه از TSETMC
watch = tsetmc.get_market_watch()                # قیمت و EPS لحظه‌ای کل بازار
peers = fundamental.peer_comparison(watch)       # رتبهٔ P/E در گروه صنعت
print(peers[peers["symbol"] == "فولاد"][["symbol", "pe", "peer_pe_rank"]])

# حاشیهٔ سود خالص از صورت سود و زیان کدال (آخرین گزارش)
reports = income_statement("فولاد")
if reports:
    margins = fundamental.profitability_margins(reports[0])
    print(margins)
```

## نکات مهم داده

- **منشأ و زمان:** همهٔ خروجی‌های بازار ستون‌های `source` (`"tsetmc"`) و
  `fetched_at` (UTC) دارند.
- **دادهٔ ناموجود = صفرِ ساختگی نیست:** مقدار ناموجود `None`/`NaN` می‌ماند.
- **آخرین روز معاملاتی:** عمق بازار و ریزمعاملاتِ روز جاریِ ناتمام خالی
  برمی‌گردند؛ `get_orderbook` و `get_trade_details` تا ۱۴ روز به عقب
  می‌روند و اولین روزِ دارای داده را برمی‌گردانند.
- **حقیقی/حقوقی کل بازار:** endpointِ یک‌جای آن (`ClientTypeAll`) در پروب
  آنلاین خالی برگشت؛ پس حقیقی/حقوقی از endpointِ تک‌نمادی گرفته می‌شود.
  برای اسکن کل بازار با حقیقی/حقوقی، اول لیست را با فیلترهای بازار کوچک کنید.
- **کش:** سابقهٔ روزانه و نمادها کشِ طولانی دارند؛ دادهٔ لحظه‌ای بازار
  کشِ کوتاه (۶۰ ثانیه). با `tsetmc.clear_tsetmc_cache()` همه پاک می‌شود.

## تست زنده

اسکریپت `scripts/live_tsetmc_smoke.py` همهٔ endpointها را روی اینترنت ایران
چک می‌کند:

```bash
python3 scripts/live_tsetmc_smoke.py
```

تست‌های آفلاین (بدون شبکه) در `tests/test_tsetmc_v2.py` هستند و نمونهٔ
ورودی‌شان از پاسخ واقعی پروب آنلاین گرفته شده است.


## قابلیت‌های نسخهٔ ۲.۱

### تعدیل قیمت

```python
from alinvest_codal import tsetmc

# تعدیل شکاف قیمت (رو به عقب با نسبت قیمت دیروز) در یک فراخوانی
hist = tsetmc.get_price_history("فولاد", adjust="gap")

# تعدیل فقط افزایش سرمایه با نسبت سهام قدیم/جدید
hist = tsetmc.get_price_history("فولاد", adjust="capital")

# یا جدا جدا روی هر DataFrame
adjusted = tsetmc.apply_gap_adjustment(hist)
```

### پول هوشمند و تابلوخوانی سری زمانی

```python
from alinvest_codal import tsetmc, tablou

clients = tsetmc.get_client_type_history("فولاد")   # تاریخچه حقیقی/حقوقی
prices = tsetmc.get_price_history("فولاد")
flow = tablou.compute_money_flow_series(clients, prices)
print(tablou.tablou_series_snapshot(clients, prices))
# {'buyer_power_ratio': ..., 'net_real_value': ..., 'ownership_change_pct': ...,
#  'smart_money_entry': True/False, ...}
```

### قدرت حرکت و زیگزاگ

```python
from alinvest_codal import technical

score = technical.movement_power(hist)   # امتیاز ‎-100 تا ‎+100
legs = technical.swing_legs(hist, reversal_pct=5.0)
```

### رویدادهای شرکتی و بازده نقدی

```python
from alinvest_codal import tsetmc, fundamental

changes = tsetmc.get_share_changes("فولاد")   # افزایش سرمایه‌ها
try:
    dps = tsetmc.get_dps("فولاد")             # سود نقدی هر سهم (ممکن است موجود نباشد)
    print(fundamental.dividend_yield(dps, price=5860))
except Exception as e:
    print("DPS در دسترس نیست:", e)
```

### دادهٔ زندهٔ جدید و اسکرینر صف

```python
watch = tsetmc.get_market_watch_json()        # عمق بازار هر نماد در order_book
queues = screening.filter_buy_queue(watch)    # صف خرید قفل‌شده
print(tsetmc.get_market_overview())           # وضعیت بازار و شاخص کل
print(tsetmc.get_indices_live())              # شاخص‌های زنده
```

### استریمر بازار

```python
from alinvest_codal.stream import MarketWatcher, is_market_open

watcher = MarketWatcher(on_event=lambda e: print(e.event_type, e.symbol))
watcher.run(poll_seconds=10, max_polls=100)   # یا process_snapshot(df) دستی
print("بازار باز است؟", is_market_open())
```


## قابلیت‌های نسخهٔ ۲.۲

### تعدیل کامل قیمت

```python
from alinvest_codal.adjust import apply_full_adjustment
from alinvest_codal import tsetmc

adjusted = apply_full_adjustment(
    hist,
    share_changes=tsetmc.get_share_changes("فولاد"),
    dps=tsetmc.get_dps("فولاد"),
)
# ستون‌های خام با raw_ حفظ می‌شوند؛ gap_factor/capital_factor/dividend_factor
# و adjustment_factor کنار خروجی‌اند.
```

### کیفیت داده

```python
from alinvest_codal.quality import validate_history, quality_score, detect_trading_halts

print(validate_history(hist)["ok"], quality_score(hist))
print(detect_trading_halts(hist))
```

### بک‌تست و CLI

```python
from alinvest_codal.backtest import run_backtest, signals_from_money_flow
result = run_backtest(merged, signals_from_money_flow(merged))
print(result.stats)
```

```bash
alinvest-core history فولاد --adjust full
alinvest-core watch
alinvest-core backtest فولاد
```


## قابلیت‌های نسخهٔ ۲.۳

### دانلود یکجا و کندل دقیقه‌ای

```python
from alinvest_codal.bulk import download_symbols
from alinvest_codal.warehouse import DataWarehouse
from alinvest_codal.intraday import get_intraday_candles

wh = DataWarehouse("./alinvest-data")
report = download_symbols(["فولاد", "شپنا"], warehouse=wh,
                          on_progress=lambda s, d, t: print(d, "/", t, s))
candles = get_intraday_candles("فولاد", timeframe="5m")
```

### بک‌تست پرتفوی و walk-forward

```python
from alinvest_codal.portfolio import run_portfolio_backtest, walk_forward

result = run_portfolio_backtest(prices, signals)   # وزن برابر بین سیگنال‌های خرید
windows = walk_forward(hist, signal_fn, train_days=250, test_days=60)
```

### امتیازهای بنیادی و گزارش

```python
from alinvest_codal.fundamental import piotroski_score, altman_z_score
from alinvest_codal.reporting import export_report_html, export_report_excel

print(piotroski_score(net_income=100, operating_cash_flow=120))
print(altman_z_score(working_capital=200, total_assets=1000, retained_earnings=300,
                     ebit=150, market_value_equity=800, total_liabilities=400, revenue=1000))
export_report_html({"اسکن": scan}, "report.html", summary={"تعداد": len(scan)})
```

```bash
alinvest-core download فولاد شپنا --root ./alinvest-data
alinvest-core candles فولاد --timeframe 5m
alinvest-core report --out report.html
```
