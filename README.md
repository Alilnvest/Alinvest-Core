# Alinvest-Core — کتابخانه پایتون بورس ایران | دانلود داده بورس، کدال، TSETMC، تابلوخوانی و تحلیل سهام

<p align="center">
  <strong>کتابخانهٔ جامع پایتون برای بازار سرمایهٔ ایران: دانلود دادهٔ بورس و صورت‌های مالی کدال، دادهٔ بازار تهران (TSETMC)، تابلوخوانی و پول هوشمند حقیقی/حقوقی، تحلیل تکنیکال و تحلیل بنیادی سهام، اسکرینر بازار، تعدیل قیمت، تقویم رویدادهای شرکتی، بک‌تست و walk-forward، انبار دادهٔ محلی و هشدارهای بازار — همه در یک بسته با یک نام ایمپورت ثابت (<code>alinvest_codal</code>).</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/Alinvest-Core/"><img src="https://img.shields.io/pypi/v/Alinvest-Core?label=PyPI&color=blue" alt="نسخه در PyPI"></a>
  <a href="https://pypi.org/project/Alinvest-Core/"><img src="https://img.shields.io/pypi/pyversions/Alinvest-Core" alt="نسخه‌های پشتیبانی‌شده Python"></a>
  <a href="https://github.com/Alilnvest/Alinvest-Core"><img src="https://img.shields.io/badge/GitHub-Repository-black?logo=github" alt="مخزن GitHub"></a>
  <img src="https://img.shields.io/badge/Version-2.6.0-green" alt="نسخه 2.6.0">
  <img src="https://img.shields.io/badge/Data-Codal_%2B_TSETMC-orange" alt="منبع داده: کدال و TSETMC">
  <img src="https://img.shields.io/badge/License-MIT-lightgrey" alt="مجوز MIT">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python 3.10 به بالا">
</p>

<p align="center">
  <a href="https://daramet.com/Alilnvest">
    <img src="https://img.shields.io/badge/حمایت%20از%20توسعه-Alinvest-159e89" alt="حمایت از توسعهٔ Alinvest">
  </a>
  <br>
  <a href="https://daramet.com/Alilnvest">حمایت مالی از توسعهٔ پروژه</a>
</p>

**کلیدواژه‌ها:** کتابخانه پایتون بورس ایران، دانلود داده بورس با پایتون، کدال codal.ir، تی‌اس‌ای‌ام‌سی TSETMC، تابلوخوانی بورس، پول هوشمند، ورود پول حقیقی، قدرت خریدار حقیقی، سرانه خرید و فروش حقیقی، تاریخچه حقیقی حقوقی، تحلیل تکنیکال بورس (RSI، MACD، میانگین متحرک)، تحلیل بنیادی سهام (P/E، EPS، DPS)، اسکرینر سهام، فیلتر صف خرید و فروش، تعدیل قیمت سهام، افزایش سرمایه، سود نقدی DPS، بک‌تست استراتژی معاملاتی، کندل دقیقه‌ای، صورت‌های مالی، `pip install Alinvest-Core` — Iran stock market, Tehran Stock Exchange, Codal financial statements, TSETMC API, stock screening, backtesting

نسخهٔ فعلی: **2.6.0** — سازگار با Python 3.10 به بالا. همهٔ APIهای نسخه‌های ۱.x و ۲.x بدون تغییر باقی مانده‌اند. راهنمای تفصیلی ماژول‌های بازار در [CORE_V2_FA.md](CORE_V2_FA.md) و جزئیات کامل API کدال در [README_Codal_FA_legacy.md](README_Codal_FA_legacy.md) آمده است.

## این کتابخانه چه کار می‌کند؟

**Alinvest-Core** یک کتابخانهٔ پایتون یکپارچه برای بازار سرمایهٔ ایران است که دو منبع اصلی دادهٔ بورس تهران را در یک ایمپورت (`alinvest_codal`) کنار هم می‌گذارد: **کدال** (اطلاعیه‌ها و صورت‌های مالی رسمی شرکت‌ها در `codal.ir`) و **TSETMC** (دادهٔ معاملات، قیمت، عمق بازار و آمار حقیقی/حقوقی). به‌جای چسباندن چند کتابخانه و اسکریپت جدا، کل مسیر کار با دادهٔ بورس را در یک بسته انجام می‌دهید: داده را دانلود می‌کنید، تعدیل و پاک‌سازی می‌کنید، تحلیل تکنیکال و بنیادی و تابلوخوانی را روی آن اجرا می‌کنید، با اسکرینر نمادهای واجد شرایط را پیدا می‌کنید، استراتژی را بک‌تست می‌گیرید و در پایان گزارش یا هشدار می‌سازید.

این کتابخانه برای چه کسانی ساخته شده است؟

- **معامله‌گران و تحلیل‌گران بورس ایران** که می‌خواهند سابقهٔ قیمت، صورت‌های مالی، پول هوشمند و اندیکاتورها را سریع و بدون کار دستی با اکسل به دست آورند.
- **توسعه‌دهندگان بات، اسکرینر و داشبورد بازار** که به دادهٔ ساخت‌یافته (DataFrame)، رصد زندهٔ صف خرید/فروش و هشدار خودکار نیاز دارند.
- **پژوهشگران و طراحان استراتژی** که می‌خواهند ایدهٔ معاملاتی را با بک‌تست بدون look-ahead و ارزیابی walk-forward روی دادهٔ واقعی بازار تهران بیازمایند.

مسیر کاری معمول با کتابخانه، از دریافت داده تا خروجی نهایی، پنج گام دارد:

1. **دریافت داده** — سابقهٔ قیمت و شاخص، ریزمعاملات و کندل دقیقه‌ای، عمق بازار، تاریخچهٔ حقیقی/حقوقی از TSETMC و اطلاعیه‌ها و صورت‌های مالی از کدال (`get_price_history`، `income_statement` و…)؛ همچنین دانلود یکجای چند نماد یا کل بازار.
2. **آماده‌سازی داده** — تعدیل قیمت در برابر افزایش سرمایه و سود نقدی، کنترل کیفیت و تازگی داده، و تقویم رویدادهای شرکتی تا نمودار و بک‌تست دچار پرش کاذب نشوند.
3. **تحلیل** — تابلوخوانی و پول هوشمند (قدرت خریدار حقیقی، سرانه‌ها، جریان پول)، تحلیل تکنیکال (RSI، MACD، میانگین متحرک، قدرت حرکت و زیگزاگ) و تحلیل بنیادی (P/E، حاشیه سود، کیفیت سود، Piotroski و Altman).
4. **غربال و انتخاب** — اسکرینر کل بازار با ترکیب فیلتر بنیادی و تابلوخوانی، فیلتر صف خرید/فروش و جهش تیک.
5. **آزمون، اجرا و گزارش** — بک‌تست تک‌نمادی و پرتفوی با کارمزد و بدون look-ahead، ارزیابی walk-forward، انبار دادهٔ محلی برای استفادهٔ روزانه، هشدار زندهٔ صف و حجم، و خروجی Excel/HTML یا خط فرمان.

| برای این کار… | از این ابزار استفاده کنید |
|---|---|
| دانلود سابقهٔ قیمت یک نماد | `tsetmc.get_price_history` (با تعدیل اختیاری) |
| صورت سود و زیان / ترازنامه از کدال | `income_statement` / `balance_sheet` / `latest_income` |
| تشخیص ورود و خروج پول هوشمند | `tablou.compute_money_flow_series` و سیگنال `signals_from_money_flow` |
| اسکرین کل بازار در یک فراخوانی | `screening.scan_market` |
| آزمودن یک استراتژی روی گذشته | `backtest.run_backtest` و برای چند نماد `portfolio.run_portfolio_backtest` |
| رصد زندهٔ صف خرید/فروش | `stream.MarketWatcher` و قواعد `alerts.AlertEngine` |
| نگهداری داده برای استفادهٔ روزانه | `warehouse.DataWarehouse` و دانلود افزایشی `bulk.download_symbols` |

اصل ثابت کتابخانه در همهٔ این مسیرها یکی است: **دادهٔ ناموجود هرگز با صفر یا عدد ساختگی جایگزین نمی‌شود** (`None`/`NaN` برمی‌گردد یا استثنای مشخص داده می‌شود) تا نتیجهٔ تحلیل همیشه قابل اعتماد بماند. جزئیات کامل هر بخش در ادامهٔ همین فایل آمده است.

## فهرست

- [این کتابخانه چه کار می‌کند؟](#این-کتابخانه-چه-کار-می‌کند)
- [قابلیت‌ها در یک نگاه](#قابلیت‌ها-در-یک-نگاه)
- [نصب](#نصب)
- [نصب روی گوشی اندروید](#نصب-روی-گوشی-اندروید-termux-و-ubuntu)
- [شروع سریع](#شروع-سریع)
- [ماژول‌های بازار](#ماژول‌های-بازار)
  - [دادهٔ بازار TSETMC](#دادهٔ-بازار-tsetmc)
  - [تابلوخوانی و پول هوشمند](#تابلوخوانی-و-پول-هوشمند)
  - [تحلیل تکنیکال و قدرت حرکت](#تحلیل-تکنیکال-و-قدرت-حرکت)
  - [تحلیل بنیادی](#تحلیل-بنیادی)
  - [اسکرینر بازار](#اسکرینر-بازار)
  - [تعدیل قیمت](#تعدیل-قیمت)
  - [کیفیت داده](#کیفیت-داده)
  - [تقویم رویدادهای شرکتی](#تقویم-رویدادهای-شرکتی)
  - [بک‌تست](#بک‌تست)
  - [انبار دادهٔ محلی](#انبار-دادهٔ-محلی)
  - [استریمر و هشدارها](#استریمر-و-هشدارها)
  - [دانلود یکجا، کندل دقیقه‌ای و بک‌تست پرتفوی (۲.۳)](#دانلود-یکجا-کندل-دقیقهای-و-بک‌تست-پرتفوی-۲۳)
- [رابط خط فرمان (CLI)](#رابط-خط-فرمان-cli)
- [کدال و صورت‌های مالی](#کدال-و-صورت‌های-مالی)
  - [جست‌وجو و دریافت اطلاعیه‌ها](#جست‌وجو-و-دریافت-اطلاعیه‌ها)
  - [صورت‌های مالی اصلی](#صورت‌های-مالی-اصلی)
  - [گزارش فعالیت ماهانه و شیت‌های اطلاعیه](#گزارش-فعالیت-ماهانه-و-شیت‌های-اطلاعیه)
  - [شرکت‌های فرعی، اعضای هیئت‌مدیره و نظر حسابرس](#شرکت‌های-فرعی-اعضای-هیئت‌مدیره-و-نظر-حسابرس)
  - [صورت‌های اختصاصی صندوق‌ها](#صورت‌های-اختصاصی-صندوق‌ها)
  - [TTM و snapshot](#ttm-و-snapshot)
  - [کنترل کیفیت صورت‌ها (checks)](#کنترل-کیفیت-صورت‌ها-checks)
  - [حسابرسی نماد (audit)](#حسابرسی-نماد-audit)
  - [اتوماسیون و ذخیره‌سازی محلی](#اتوماسیون-و-ذخیره‌سازی-محلی)
  - [مدل‌ها و لایهٔ HTTP](#مدل‌ها-و-لایهٔ-http)
- [سود نقدی هر سهم (DPS)](#سود-نقدی-هر-سهم-dps)
- [گزارش میان‌دوره‌ای و TTM](#گزارش-میان‌دوره‌ای-و-ttm)
- [خلاصهٔ نماد](#خلاصهٔ-نماد)
- [بررسی سلامت (doctor)](#بررسی-سلامت-doctor)
- [ابزارهای تکمیلی](#ابزارهای-تکمیلی)
- [محدودیت‌ها و نکات شبکه](#محدودیت‌ها-و-نکات-شبکه)
- [مدیریت خطا و اصول داده](#مدیریت-خطا-و-اصول-داده)
- [تست و توسعه](#تست-و-توسعه)
- [سوالات متداول](#سوالات-متداول)
- [حمایت از پروژه](#حمایت-از-پروژه)
- [مجوز و سلب مسئولیت](#مجوز-و-سلب-مسئولیت)

## قابلیت‌ها در یک نگاه

| حوزه | قابلیت‌ها |
|---|---|
| **دانلود داده بورس** | سابقهٔ قیمت و شاخص، فهرست روزانهٔ JSON، ریزمعاملات و کندل دقیقه‌ای (۳۰ ثانیه تا ۱ ساعت)، دانلود یکجای چند نماد یا کل بازار با گزارش پیشرفت، عمق بازار (۵ مظنه)، سهامداران عمدهو افزایش سرمایه |
| **کدال و صورت‌های مالی** | جست‌وجوی اطلاعیه با فیلتر نماد/تاریخ شمسی/نوع نامه/کد نامه، صورت سود و زیان، ترازنامه، جریان وجوه نقد، تغییرات حقوق مالکانه، سود جامع، گزارش فعالیت ماهانه، شرکت‌های فرعی و وابسته، اعضای هیئت‌مدیره، متن نظر حسابرس، صورت‌های صندوق‌ها، TTM، snapshot چندصورت مالی، کنترل کیفیت صورت‌ها، حسابرسی نماد با مقایسهٔ اصلاحیه‌ها، ذخیرهٔ SQLite، اتوماسیون (`CodalBot`)، API ناهم‌زمان، سرور MCP فقط‌خواندنی |
| **TSETMC و دیده‌بان بازار** | حل نماد، اطلاعات نماد (EPS برآوردی و P/E گروه)، تاریخچهٔ حقیقی/حقوقی از ۲۰۰۸، دیده‌بان بازار JSON با عمق سفارش، شاخص‌های زنده، نمای کلی بازار، وضعیت پایانی نماد |
| **تابلوخوانی و پول هوشمند** | قدرت خریدار حقیقی، سرانهٔ خرید/فروش حقیقی، جریان پول حقیقی، ورود/خروج پول هوشمند، حجم مشکوک، امتیاز نقدشوندگی، اسکرین تابلو، فیلتر صف خرید/فروش و جهش تیک |
| **تحلیل تکنیکال سهام** | میانگین متحرک (SMA/EMA)، RSI، MACD، باند بولینگر، ATR، استوکاستیک، ADX، برچسب روند، حمایت/مقاومت، قدرت حرکت کافمن و زیگزاگ |
| **تحلیل بنیادی سهام** | نسبت‌های ارزش‌گذاری (P/E، P/S، مقایسه با گروه)، حاشیه‌های سود، رشد و CAGR، اهرم و بدهی، کیفیت سود، نسبت‌های جریان نقد، DuPont، بازده نقدی، امتیاز Piotroski و Altman Z-Score، مقایسهٔ هم‌گروه |
| **موتور اجرا و استراتژی** | بک‌تست تک‌نمادی و پرتفوی بدون look-ahead با کارمزد، walk-forward، تعدیل کامل قیمت (شکاف + افزایش سرمایه + سود نقدی)، کیفیت داده، تقویم رویدادها (TSETMC + کدال)، انبار داده (CSV/Parquet)، استریمر بازار و هشدار صف/حجم، گزارش Excel/HTML، CLI کامل |
| **خلاصه و سلامت** | خلاصهٔ یک‌صفحه‌ای نماد (`symbol_summary`: قیمت، سود دوازده‌ماهه، P/E، بدهی، سود نقدی، پول هوشمند) و بررسی زندهٔ منابع داده (`alinvest-core doctor`) |

## نصب

```bash
# نصب اصلی (بدون وابستگی اضافی)
python -m pip install Alinvest-Core

# افزونه‌های اختیاری
python -m pip install "Alinvest-Core[async]"     # API ناهم‌زمان (httpx)
python -m pip install "Alinvest-Core[parquet]"   # ذخیرهٔ Parquet در انبار داده (pyarrow)
python -m pip install "Alinvest-Core[mcp]"       # سرور MCP فقط‌خواندنی
```

نصب از سورس و اجرای تست‌ها:

```bash
git clone https://github.com/Alilnvest/Alinvest-Core.git && cd Alinvest-Core
python -m venv .venv && source .venv/bin/activate   # در Termux همین‌طور
pip install -e ".[test,async]"
python -m pytest tests -q
```

وابستگی‌های اصلی سبک‌اند (`requests`، `pandas`، `lxml`، `beautifulsoup4`، `openpyxl`، `xlrd`، `jdatetime`) تا کتابخانه روی Termux و ARM هم بدون دردسر اجرا شود. هیچ وابستگی سنگین تحلیلی (مثل TA-Lib) لازم نیست.

## نصب روی گوشی اندروید (Termux و Ubuntu)

به Python 3.10 یا بالاتر نیاز است. مسیر پیشنهادی و آزمایش‌شده، Ubuntu داخل Termux (proot) روی ARM64 است.

### Ubuntu داخل Termux (پیشنهادی)

```bash
pkg update && pkg upgrade -y
pkg install proot-distro -y
proot-distro install ubuntu
proot-distro login ubuntu

# از اینجا داخل Ubuntu
apt update && apt upgrade -y
apt install python3 python3-pip python3-venv git -y
python3 -m venv ~/alinvest-env
source ~/alinvest-env/bin/activate
python -m pip install Alinvest-Core
```

### Termux بدون Ubuntu

بسته‌های سنگین را از مخزن خود Termux نصب کنید تا روی گوشی کامپایل نشوند (در Termux خود pip را ارتقا ندهید):

```bash
pkg update && pkg upgrade -y
pkg install python git tur-repo -y
pkg install python-numpy python-pandas python-lxml -y
pip install Alinvest-Core
```

### بررسی نصب

```bash
python -c "import alinvest_codal as cp; print('Alinvest-Core', cp.__version__)"
```

### نمادهای کند کدال

اگر برای بعضی نمادها (مثلاً بانک‌ها) خطای timeout گرفتید، مهلت را بیشتر کنید:

```python
import alinvest_codal as cp

cp.configure(timeout=120)
```

یا پیش از اجرای برنامه متغیر محیطی `CODAL_TIMEOUT=120` را تنظیم کنید.

## راهنمای ایمپورت

```python
import alinvest_codal as cp                    # توابع پرکاربرد
from alinvest_codal import tsetmc, tablou      # کار تخصصی بر اساس حوزه

income = cp.income_statement("فولاد")
clients = tsetmc.get_client_type_history("فولاد")
prices = tsetmc.get_price_history("فولاد")
flow = tablou.compute_money_flow_series(clients, prices)
```

| حوزه | ماژول‌ها |
| --- | --- |
| کدال | `search`، `discovery`، `api`، `reports`، `monthly`، `sheets`، `funds`، `checks`، `audit`، `ttm`، `dividends` |
| بازار | `tsetmc`، `intraday`، `stream`، `bulk` |
| تابلوخوانی و تحلیل | `tablou`، `quant`، `technical`، `fundamental`، `screening`، `summary` |
| اجرا | `adjust`، `quality`، `events`، `backtest`، `portfolio`، `warehouse`، `alerts`، `reporting` |

## شروع سریع

```python
from alinvest_codal import tsetmc, tablou, technical, screening

# سابقهٔ قیمت تعدیل‌شده با شکاف + تحلیل تکنیکال
hist = tsetmc.get_price_history("فولاد", adjust="gap")
print(technical.analyze(hist))

# پول هوشمند روی تاریخچهٔ حقیقی/حقوقی
clients = tsetmc.get_client_type_history("فولاد")
print(tablou.tablou_series_snapshot(clients, hist))

# اسکن یک‌فراخوانی بازار
scan = screening.scan_market(max_pe=8, min_buying_power=1.5)
screening.save_scan(scan, "scan.csv")
```

> نکتهٔ شبکه: endpointهای TSETMC روی شبکهٔ ایران پاسخ می‌دهند؛ از خارج از ایران ممکن است در دسترس نباشند. تست‌های خودکار کتابخانه آفلاین‌اند و به شبکه نیاز ندارند.

## ماژول‌های بازار

### دادهٔ بازار TSETMC

ماژول `alinvest_codal.tsetmc` روی همان لایهٔ HTTP کتابخانه (کش، retry، محدودیت نرخ، circuit-breaker) سوار است و همهٔ خروجی‌ها ستون `source="tsetmc"` و `fetched_at` دارند.

| تابع | کاربرد |
|---|---|
| `resolve_symbol(symbol)` → `SymbolInfo` | تبدیل نماد فارسی (مثل «فولاد») به شناسهٔ یکتای TSETMC (`inscode`) + نام کامل شرکت؛ شناسه‌های قدیمی نماد هم پوشش داده می‌شوند تا سابقهٔ کامل برگردد. ورودی همهٔ توابع دیگر |
| `search_symbols(query, limit=20)` | جست‌وجوی نماد بر اساس بخشی از نام/نماد؛ برای ساخت انتخاب‌گر نماد در بات و داشبورد |
| `get_price_history(symbol, adjust="none"/"gap"/"capital")` | سابقهٔ روزانهٔ OHLCV نماد (باز، بیشینه، کمینه، پایانی، آخرین قیمت، حجم، ارزش، تعداد معاملات) از ابتدا تا آخرین روز؛ `adjust` تعدیل شکاف یا افزایش سرمایه را همان‌جا اعمال می‌کند. ستون `jdate` شمسی هم دارد |
| `get_daily_list(symbol)` | فهرست روزانهٔ خام JSON با ستون‌های کامل TSETMC مثل `priceYesterday` (قیمت دیروز تعدیل‌شده) و `pClosing` (قیمت پایانی)؛ مبنای محاسبهٔ تعدیل و بازده |
| `get_index_history` / `get_index_b2_history(index_code)` | سابقهٔ روزانهٔ شاخص کل (و هر شاخص): مقدار، تغییر و درصد تغییر؛ برای تحلیل روند بازار و محاسبهٔ بازده بازار |
| `get_instrument_info(symbol)` | کارت مشخصات نماد: EPS برآوردی، P/E گروه صنعت، PSR، دامنهٔ نوسان، تعداد سهام و حجم مبنا؛ ورودی مستقیم نسبت‌های ارزش‌گذاری بنیادی؛ تعداد سهام (`total_shares`) هم برمی‌گردد |
| `get_orderbook(symbol, date=None)` | عمق بازار تاریخی: ۵ ردیف سفارش خرید/فروش (قیمت، حجم و تعداد سفارش هر سطح)؛ برای سنجش عرضه/تقاضا و نقدشوندگی |
| `get_best_limits_now(symbol)` | عمق بازار لحظه‌ای همان لحظه (به‌روزرسانی زنده)؛ برای بات صف خرید/فروش |
| `get_trade_details(symbol, date=None, timeframe=None)` | ریزمعاملات (تک‌تک معاملات روز: ساعت، قیمت، حجم، تعداد)؛ با `timeframe` مثل `"5m"` مستقیم به کندل OHLCV درون‌روزی تبدیل می‌شود |
| `get_trade_intraday(symbol)` | ریزمعاملات آخرین روز معاملاتی دارای داده (بدون گشتن عقب) |
| `get_shareholders(symbol, date=None)` | سهامداران عمدهٔ نماد (نام، درصد مالکیت، تغییر)؛ برای بررسی تمرکز مالکیت و شناوری |
| `get_client_types(symbol)` | حقیقی/حقوقی لحظه‌ای: حجم و تعداد خریدار/فروشندهٔ حقیقی و حقوقی در همان لحظه؛ مبنای قدرت خریدار و سرانه‌ها |
| `get_client_type_history(symbol)` | تاریخچهٔ روزانهٔ کامل حقیقی/حقوقی از سال ۲۰۰۸: حجم/تعداد خرید و فروش هر گروه؛ مبنای سری زمانی پول هوشمند و جریان پول حقیقی |
| `get_market_watch` / `get_market_watch_json` | دیده‌بان کل بازار: قیمت، تغییر، EPS، P/E، حجم و ارزش همهٔ نمادها در یک فراخوانی؛ نسخهٔ JSON عمق سفارش (`order_book`) هر نماد را هم دارد و برای اسکرینر و فیلتر صف استفاده می‌شود |
| `get_closing_info(symbol)` | وضعیت نماد (مجاز/ممنوع/توقف)، آخرین قیمت پایانی و تاریخ آخرین معامله؛ قبل از هر تحلیلی وضعیت سهم را مشخص می‌کند |
| `get_share_changes(symbol)` | تاریخچهٔ افزایش سرمایه‌ها: تاریخ، درصد و نسبت سهام قدیم/جدید؛ ورودی تعدیل سرمایه و تقویم رویدادها |
| `get_dps(symbol, max_years=3)` | سود نقدی هر سهم (ریال) مصوب مجمع، از اطلاعیه‌های «تصمیمات مجمع» کدال (TSETMC این داده را ندارد)؛ `date` تاریخ مجمع است و نبود داده `CodalNotFoundError` می‌دهد |
| `get_indices_live` | شاخص‌های زندهٔ بازار (شاخص کل، هم‌وزن و شاخص‌های صنایع) با تغییر لحظه‌ای |
| `get_market_overview()` | نمای کلی بازار در یک نگاه: مقدار شاخص کل، ارزش بازار و وضعیت بازار (باز/بسته)؛ برای داشبورد روزانه |
| `get_key_stats()` | آمار کلیدی **کل بازار** (میانگین حجم/ارزش ۳ و ۱۲ ماهه، رتبه‌ها و …) در یک DataFrame |
| `last_trade_day()` | آخرین روز معاملاتی تقویم بورس؛ برای تشخیص تازگی داده و روزهای تعطیل |
| `apply_gap_adjustment(df)` / `apply_capital_adjustment(df, share_changes)` | تعدیل مستقل شکاف قیمت / افزایش سرمایه روی هر DataFrame آماده (بدون نیاز به فراخوانی شبکه) |

```python
from alinvest_codal import tsetmc

info = tsetmc.resolve_symbol("فولاد")
print(info.inscode, info.name)
print(tsetmc.get_market_overview())          # شاخص کل + وضعیت بازار
print(tsetmc.get_best_limits_now("فولاد"))    # عمق لحظه‌ای
print(tsetmc.get_trade_details("فولاد", timeframe="15m").head())  # کندل ۱۵دقیقه‌ای
```

### تابلوخوانی و پول هوشمند

تابلوخوانی یعنی خواندن رفتار معامله‌گران حقیقی و حقوقی از روی تابلوی معاملات: چه کسی خریده، با چه قدرتی، و پول کجا وارد/خارج شده است. ماژول `tablou` هم اسنپ‌شات لحظه‌ای (قدرت خریدار حقیقی، سرانهٔ خرید/فروش، جریان پول حقیقی، حجم مشکوک، امتیاز نقدشوندگی با فرمول شفاف) دارد و هم سری زمانی روی تاریخچهٔ حقیقی/حقوقی:

```python
from alinvest_codal import tsetmc, tablou

clients = tsetmc.get_client_type_history("فولاد")
prices = tsetmc.get_price_history("فولاد")
flow = tablou.compute_money_flow_series(clients, prices)
# ستون‌ها: real_buy_per_capita, real_sell_per_capita, buyer_power_ratio,
# net_real_value, ownership_change_pct, close_vs_final_pct, vol_ratio,
# smart_money_entry, smart_money_exit
print(tablou.tablou_series_snapshot(clients, prices))
```

تعریف پول هوشمند محافظه‌کارانه است: ورود یعنی نسبت حجم ≥ ۱٫۸، قدرت خریدار ≥ ۱٫۵، جریان خالص مثبت و قیمت پایانی ≥ آخرین قیمت؛ خروج قرینهٔ آن است. سرانهٔ خرید = حجم خرید حقیقی × قیمت ÷ تعداد خریدار حقیقی (تقسیم بر صفر ⇒ `NaN`، هرگز صفر ساختگی).

| تابع | توضیح مالی |
|---|---|
| `tablou_snapshot(client_types, ...)` | اسنپ‌شات لحظه‌ای یک نماد: قدرت خریدار حقیقی (`buyer_power_ratio` = سرانهٔ خرید حقیقی ÷ سرانهٔ فروش حقیقی؛ بالای ۱ یعنی خریدار قوی‌تر)، سرانهٔ خرید و فروش حقیقی (ریال)، خالص خرید حقیقی (ریال و درصد از کل معاملات)، تغییر مالکیت حقوقی→حقیقی، و پرچم‌های ورود/خروج پول هوشمند |
| `compute_money_flow_series(client_history, price_history)` | سری زمانی روزانهٔ همان شاخص‌ها روی کل تاریخچهٔ حقیقی/حقوقی: برای هر روز سرانه‌ها، قدرت خریدار، جریان خالص حقیقی، درصد مالکیت منتقل‌شده و نسبت حجم به میانگین ۲۰روزه (`vol_ratio` برای تشخیص حجم مشکوک) |
| `tablou_series_snapshot(client_history, price_history)` | خلاصهٔ آخرین روز سری زمانی پول هوشمند (همان خروجی اسنپ‌شات ولی از تاریخچه) |
| `buying_power(client_types)` | فقط نسبت قدرت خریدار حقیقی از دادهٔ لحظه‌ای حقیقی/حقوقی؛ سریع‌ترین فیلتر تابلوخوانی |
| `money_flow(...)` / `per_capita(...)` | محاسبهٔ خام جریان پول و سرانه‌های خرید/فروش حقیقی و حقوقی از روی شمارش و حجم معاملات هر گروه |
| `suspicious_volume(price_history, ...)` | نسبت حجم امروز به میانگین حجم؛ مقادیر بالا (≈۲ برابر و بیشتر) کاندید حجم مشکوک/ورود پول هوشمند |
| `liquidity_score(...)` | امتیاز نقدشوندگی ۰ تا ۱۰۰ از روی ارزش معاملات، تعداد معاملات و عمق سفارش؛ برای حذف نمادهای کم‌معامله از اسکرینر |
| `screen_tablou(market_watch, ...)` | اسکرین تابلو روی دیده‌بان بازار: فیلتر کل بازار با قدرت خریدار، جریان پول و امتیاز نقدشوندگی (با دادهٔ تکمیلی حقیقی/حقوقی در صورت امکان) |

در سطح بسته هم aliasهای `tablou_snapshot` و `screen_tablou` در دسترس‌اند. منطق کامل جریان پول در `alinvest_codal.quant` است (`compute_money_flow`).

### تحلیل تکنیکال و قدرت حرکت

ماژول `technical` با pandas خالص (بدون TA-Lib) روی سابقهٔ OHLCV کار می‌کند و همهٔ اندیکاتورهای پرکاربرد تحلیل تکنیکال بورس را می‌سازد:

```python
from alinvest_codal import technical

enriched = technical.add_indicators(hist)
scored = technical.movement_power(hist)           # DataFrame با ستون امتیاز ‎-100 تا ‎+100
legs = technical.swing_legs(hist, reversal_pct=5.0)  # لگ‌های زیگزاگ
```

قدرت حرکت از نسبت کارایی کافمن در پنجره‌های ۵/۲۰/۶۰ (وزن‌های ۰٫۵/۰٫۳/۰٫۲) با عامل حجم و قدرت خریدار ساخته می‌شود؛ زیگزاگ لگ‌های صعودی/نزولی را با بازده، سرعت و انبساط حجم هر لگ برمی‌گرداند. پیاده‌سازی کامل در `alinvest_codal.quant` است (`compute_movement_power`، `detect_swing_legs`، `compute_money_flow`). aliasهای سطح بسته: `technical_add_indicators` و `technical_analyze`.

| تابع / اندیکاتور | توضیح مالی |
|---|---|
| `add_indicators(df)` | افزودن همهٔ اندیکاتورها به‌صورت ستون: SMA/EMA (۲۰/۵۰/۲۰۰ و ۱۲/۲۶)، RSI ویلدر، MACD (خط، سیگنال، هیستوگرام)، باند بولینگر (میانی/بالا/پایین)، ATR (نوسان واقعی میانگین)، استوکاستیک (K و D)، ADX (قدرت روند)؛ دوره‌ها قابل تنظیم‌اند |
| `analyze(df)` | خلاصهٔ یک‌خطی وضعیت سهم: آخرین مقادیر اندیکاتورها + برچسب روند؛ مناسب گزارش و لاگ بات |
| `trend_label(df)` | برچسب روند از تقاطع SMA سریع/کند: `uptrend` / `downtrend` / `sideways` |
| `movement_power(hist)` | امتیاز قدرت حرکت ‎-۱۰۰ تا ‎+۱۰۰ (کافمن + حجم + قدرت خریدار): بالای ‎+۳۰ سیگنال خرید، زیر ‎-۳۰ سیگنال فروش در بک‌تست |
| `swing_legs(hist, reversal_pct=5)` | لگ‌های زیگزاگ (روندهای صعودی/نزولی بین سقف و کف‌ها) با بازده، مدت و انبساط حجم هر لگ؛ برای تشخیص ساختار بازار |
| حمایت/مقاومت | سطوح حمایت و مقاومت از سقف/کف‌های اخیر در خروجی تحلیل؛ برای تعیین حد ضرر و هدف قیمتی |

### تحلیل بنیادی

تحلیل بنیادی یعنی ارزش‌گذاری سهام از روی صورت‌های مالی کدال و دادهٔ بازار: سودآوری، رشد، بدهی، جریان نقد و قیمت نسبت به سود و فروش. ماژول `fundamental` همهٔ این نسبت‌ها را روی دادهٔ واقعی می‌سازد (دادهٔ ناموجود ⇒ `None`، هرگز حدس):

```python
from alinvest_codal.fundamental import (
    dividend_yield, earnings_quality, cash_flow_ratios, dupont_decomposition,
    piotroski_score, altman_z_score,
)

print(dividend_yield(dps_df, price=5860))                 # بازده نقدی %
print(earnings_quality(operating_cash_flow=150, net_income=100, total_assets=1000, revenue=500))
print(cash_flow_ratios(operating_cash_flow=200, total_debt=1000, capex=80))
print(dupont_decomposition(net_income=100, revenue=1000, total_assets=2000, equity=500))  # ROE
print(piotroski_score(net_income=100, operating_cash_flow=120))   # امتیاز ۹ عاملی
print(altman_z_score(working_capital=200, total_assets=1000, retained_earnings=300,
                     ebit=150, market_value_equity=800, total_liabilities=400, revenue=1000))
# خروجی Altman: z_score + ناحیهٔ distress / grey / safe
```

| تابع | توضیح مالی و ورودی/خروجی |
|---|---|
| `valuation_ratios(price, eps, sector_pe, ...)` | نسبت‌های ارزش‌گذاری: P/E (قیمت ÷ سود هر سهم)، صرف/تخفیف P/E نسبت به میانگین گروه (درصد)، P/S (قیمت ÷ فروش هر سهم) و ارزش بازار؛ ارزان‌ترین حالت بازار معمولاً P/E پایین‌تر از گروه است |
| `profitability_margins(income)` | حاشیه‌های سود از صورت سود و زیان کدال (ورودی: خروجی `income_statement` یا دیکشنری): حاشیهٔ ناخالص، عملیاتی و خالص (درصد) + خود مقادیر درآمد/سود ناخالص/عملیاتی/خالص؛ سرفصل پیدا نشود `None` می‌ماند |
| `growth_rates(series)` | رشد دوره‌به‌دوره (درصد هر دوره) و CAGR (رشد مرکب سالانه) یک سری زمانی مثل درآمد یا سود خالص سالانه؛ برای تشخیص شرکت‌های در حال رشد |
| `leverage_ratio(balance)` | اهرم و بدهی از ترازنامهٔ کدال: بدهی/دارایی و بدهی/حقوق صاحبان سهام؛ اهرم بالا یعنی ریسک مالی بیشتر در رکود |
| `peer_comparison(market_watch)` | مقایسهٔ هم‌گروه روی دیده‌بان بازار: رتبه و فاصلهٔ P/E هر نماد نسبت به میانگین گروه صنعت خودش؛ ارزان‌ترین نمادهای هر گروه را نشان می‌دهد |
| `screen_fundamental(market_watch, max_pe, min_eps, min_value)` | اسکرین بنیادی ساده روی کل دیده‌بان: سقف P/E، کف EPS و کف ارزش معاملات روزانه |
| `dividend_yield(dps, price)` | بازده نقدی (Dividend Yield): سود نقدی هر سهم ÷ قیمت × ۱۰۰ (درصد)؛ برای سهام سودده/تقسیم‌سودمحور |
| `earnings_quality(operating_cash_flow, net_income, ...)` | کیفیت سود: نسبت جریان نقد عملیاتی به سود خالص (نزدیک ۱ یعنی سود نقدی واقعی، نه حسابداری) + بازده دارایی (ROA) |
| `cash_flow_ratios(operating_cash_flow, total_debt, interest_expense, capex)` | نسبت‌های جریان نقد: پوشش بدهی (جریان نقد ÷ بدهی)، پوشش بهره (جریان نقد ÷ هزینهٔ بهره) و جریان نقد آزاد (عملیاتی منهای مخارج سرمایه‌ای) |
| `dupont_decomposition(net_income, revenue, total_assets, equity)` | تجزیهٔ DuPont سه‌عاملی ROE: حاشیهٔ سود خالص × گردش دارایی × اهرم مالی؛ مشخص می‌کند بازده حقوق صاحبان سهام از سودآوری است یا از بدهی |
| `piotroski_score(...)` | امتیاز سلامت بنیادی Piotroski (F-Score نه‌عاملی، ۰ تا ۹): سودآوری (ROA مثبت، جریان نقد، accrual)، اهرم و نقدینگی، و کارایی عملیاتی (حاشیه ناخالص، گردش دارایی)؛ خروجی: `score`، `max_score=9`، `missing` (عامل‌های بدون داده) و `checks` جزئی |
| `altman_z_score(...)` | مدل ورشکستگی Altman (۱۹۶۸): ترکیب سرمایه‌درگردش/دارایی، سود انباشته/دارایی، EBIT/دارایی، ارزش بازار حقوق صاحبان سهام/بدهی و فروش/دارایی؛ خروجی: `z_score`، ناحیهٔ `distress` (زیر ۱٫۸) / `grey` / `safe` (بالای ۳) و `components` |

### اسکرینر بازار

اسکرینر سهام یعنی پیمایش کل بازار و نگه‌داشتن فقط نمادهایی که شروط شما را دارند؛ ترکیب فیلتر بنیادی (P/E، EPS، ارزش معاملات) با فیلتر تابلوخوانی (قدرت خریدار حقیقی، جریان پول، نقدشوندگی) قوی‌ترین حالت آن است:

```python
from alinvest_codal import tsetmc, screening

# اسکن یک‌فراخوانی کل بازار: سقف P/E و کف قدرت خریدار حقیقی
scan = screening.scan_market(max_pe=8, min_buying_power=1.5, min_liquidity_score=40)
screening.save_scan(scan, "scan.csv")          # CSV / Excel / JSON بر اساس پسوند
print(screening.summarize_scan(scan))          # تعداد، بازهٔ P/E، بهترین قدرت خرید

# فیلترهای آماده روی دیده‌بان JSON
watch = tsetmc.get_market_watch_json()
buy_queues = screening.filter_buy_queue(watch)        # صف خرید قفل‌شده روی سقف قیمت
sell_queues = screening.filter_sell_queue(watch)      # صف فروش قفل‌شده روی کف قیمت
surge = screening.filter_positive_tick_surge(watch)   # جهش تیک مثبت ≥ ۱٫۵٪ نسبت به پایانی
```

| تابع | توضیح مالی |
|---|---|
| `scan_market(max_pe, min_eps, min_value, min_buying_power, min_money_flow_rial, min_liquidity_score, with_client_types=False, client_types_limit=200, use_cache=True)` | اسکن کل بازار در سه مرحله: (۱) دیده‌بان بازار + آمار کلیدی، (۲) فیلتر بنیادی، (۳) در صورت `with_client_types=True` محاسبهٔ تابلوخوانی برای حداکثر `client_types_limit` نماد باقی‌مانده و اعمال فیلترهای قدرت خریدار/جریان پول/نقدشوندگی. هر پارامتر `None` یعنی «بدون فیلتر» |
| `save_scan(df, path, fmt=None)` | ذخیرهٔ خروجی اسکن در CSV/Excel/JSON؛ فرمت از پسوند فایل یا `fmt` تعیین می‌شود و مسیر نهایی (`Path`) برمی‌گردد |
| `summarize_scan(df)` | خلاصهٔ آماری خروجی اسکن: تعداد نمادها، بازهٔ P/E و بهترین قدرت خرید حقیقی؛ برای گزارش روزانهٔ اسکرینر |
| `filter_buy_queue(market_watch_json)` | نمادهای قفل‌شده روی سقف قیمت با صف خرید مثبت: شرط `max_price_allowed > 0` و `last_price >= max_price_allowed` و حجم صف خرید > ۰ |
| `filter_sell_queue(market_watch_json)` | قرینهٔ صف خرید: قفل روی کف قیمت با صف فروش مثبت |
| `filter_positive_tick_surge(market_watch, min_diff_pct=1.5)` | جهش تیک مثبت: آخرین قیمت حداقل `min_diff_pct` درصد بالاتر از قیمت پایانی؛ کاندید شروع حرکت |
| `screen_tablou(...)` / `screen_fundamental(...)` | اسکرین تخصصی تابلو / بنیادی (توضیح در بخش‌های تابلوخوانی و بنیادی) |

### تعدیل قیمت

قیمت سهام در بورس تهران بر اثر افزایش سرمایه (حق‌تقدم و سهام جدید) و تقسیم سود نقدی (DPS) دچار گسست می‌شود؛ **تعدیل قیمت** یعنی بازسازی سری قیمت طوری که بازده واقعی حفظ شود و نمودار تکنیکال و بک‌تست دچار پرش کاذب نشوند. سه سطح تعدیل داریم و هر سه روی دادهٔ صعودی برحسب تاریخ کار می‌کنند:

| تابع | توضیح مالی |
|---|---|
| `tsetmc.apply_gap_adjustment(df)` | تعدیل رو به عقب (backward) فقط با نسبت شکاف: برای هر روز `r[i] = yesterday[i+1] / adj_close[i]` و عامل تجمعی از جدیدترین روز به عقب ضرب می‌شود؛ ساده‌ترین تعدیل برای تحلیل تکنیکال |
| `tsetmc.apply_capital_adjustment(df, share_changes)` | تعدیل رو به عقب فقط برای افزایش سرمایه با نسبت سهام قدیم/جدید؛ رکورد هم‌روز با رویداد تعدیل نمی‌شود و رویداد با تعداد سهام نامعتبر نادیده گرفته می‌شود |
| `adjust.apply_full_adjustment(df, share_changes=None, dps=None, include_raw=True)` | **تعدیل کامل**: عامل ترکیبی شکاف + افزایش سرمایه + سود نقدی؛ ستون‌های تعدیل‌شده با نام اصلی روی خروجی می‌نشینند، ستون‌های خام با پیشوند `raw_` حفظ می‌شوند (با `include_raw=False` حذف می‌شوند) و عامل‌های جزئی کنار `adjustment_factor` گزارش می‌شوند. از تعدیل مضاعف جلوگیری می‌شود |
| `adjust.adjustment_factors(df, share_changes=None, dps=None)` | فقط محاسبه و برگرداندن عامل‌های تعدیل (شکاف/سرمایه/سود) هم‌تراز با ردیف‌های ورودی، بدون تغییر ستون‌های قیمت؛ برای حسابرسی و نمایش اثر هر عامل. ستون‌های خروجی: `adjustment_factor` (عامل ترکیبی)، `gap_factor` (عامل شکاف)، `capital_factor` (عامل افزایش سرمایه) و `dividend_factor` (عامل سود نقدی) |

```python
from alinvest_codal.adjust import apply_full_adjustment

adjusted = apply_full_adjustment(
    hist,
    share_changes=tsetmc.get_share_changes("فولاد"),
)
# خروجی: قیمت‌های تعدیل‌شده + raw_open/raw_close/... + adjustment_factor و عامل‌های جزئی
```

همین تعدیل‌ها از مسیر سریع هم در دسترس‌اند: `tsetmc.get_price_history("فولاد", adjust="gap")` یا `adjust="capital"`.

### کیفیت داده

دادهٔ ناقص یا خراب، بک‌تست و سیگنال را بی‌اعتبار می‌کند. ماژول `quality` داده را دست نمی‌زند؛ کیفیتش را با گزارش شفاف می‌سنجد (بدون پرتاب استثنا):

| تابع | توضیح مالی |
|---|---|
| `validate_history(df, require=("date","open","high","low","close","volume"))` | اعتبارسنجی ساختاری سابقهٔ قیمت و برگرداندن گزارش دیکشنری: وجود ستون‌های لازم، خالی نبودن، یکتایی و صعودی بودن تاریخ، نبود قیمت ناموجود/صفر/منفی و سازگاری OHLC (بیشینه ≥ کمینه و باز/بسته در بازه) |
| `quality_score(df)` | امتیاز کیفیت ۰ تا ۱۰۰ از روی نتیجهٔ اعتبارسنجی؛ دادهٔ خالی ⇒ `None` (نه صفر ساختگی) |
| `freshness_report(df, expected_lag_days=1, now=None)` | گزارش تازگی: آخرین تاریخ داده، تأخیر نسبت به امروز و کامل بودن ستون‌ها؛ برای پایش روزانهٔ انبار داده |
| `detect_trading_halts(df, min_consecutive=3)` | بازه‌های توقف/عدم معامله: ردیف‌های متوالی با حجم صفر یا قیمت کاملاً ثابت؛ خروجی با `start_date, end_date, bars, reason` برای هر بازه |
| `flag_price_anomalies(df, gap_threshold_pct=10, spike_volume_multiple=5, volume_window=20)` | افزودن ستون‌های تشخیصی: `daily_return_pct` (بازده روزانه)، `is_gap` (گپ غیرعادی)، `is_volume_spike` (حجم ≥ ضریب × میانگین متحرک قبلی) و کاندید توقف |

```python
from alinvest_codal.quality import validate_history, quality_score, freshness_report, detect_trading_halts

report = validate_history(hist)
print(report["ok"], quality_score(hist))   # امتیاز ۰ تا ۱۰۰
print(freshness_report(hist))              # آخرین تاریخ، تأخیر، نسبت خانه‌های خالی
halts = detect_trading_halts(hist)         # بازه‌های توقف/عدم معامله
```

### تقویم رویدادهای شرکتی

افزایش سرمایه، مجمع و تقسیم سود نقدی روی قیمت و زمان‌بندی معامله اثر مستقیم دارند؛ ماژول `events` این رویدادها را از دو منبع (TSETMC و کدال) در یک جدول یکپارچه می‌آورد:

| تابع | توضیح مالی |
|---|---|
| `build_event_calendar(symbol, share_changes=None, dps=None, fetch=False)` | ساخت تقویم رویداد نماد از دادهٔ آماده، یا با `fetch=True` مستقیم از TSETMC (`get_share_changes` و `get_dps`)؛ خطای نبود DPS تقویم را نمی‌شکند |
| `events_between(calendar, start, end)` | رویدادهای تقویم بین دو تاریخ (شامل ابتدا و انتها)؛ برای فیلتر رویدادهای هفته/ماه آینده |
| `codal_events(symbol, from_date=None, to_date=None, limit=100, letters=None)` | رویدادهای شرکتی از اطلاعیه‌های کدال (افزایش سرمایه، دعوت مجمع، توقف نماد و…) با دسته‌بندی از عنوان اطلاعیه؛ با `letters` آماده هم به‌صورت آفلاین کار می‌کند |

```python
from alinvest_codal.events import build_event_calendar, events_between, codal_events

cal = build_event_calendar("فولاد", fetch=True)   # مستقیم از TSETMC
print(events_between(cal, "2026-01-01", "2026-12-31"))
print(codal_events("فولاد"))                      # افزایش سرمایه، مجمع، توقف… از کدال
```

### بک‌تست

بک‌تست یعنی آزمودن یک استراتژی معاملاتی روی دادهٔ گذشته قبل از پول واقعی. ماژول `backtest` سبک و **بدون look-ahead** است: سیگنال پایان روز `t` در بازشدن روز `t+1` اجرا می‌شود، کارمزد درصدی اعمال می‌شود و معامله در روز توقف با دلیل `halt_or_no_price` رد می‌شود. روزهای بدون قیمت با آخرین قیمت معتبر ارزش‌گذاری می‌شوند تا منحنی ارزش پرش کاذب نداشته باشد.

| تابع / کلاس | توضیح مالی |
|---|---|
| `run_backtest(df, signals, config=None, price_col="open")` → `BacktestResult` | اجرای بک‌تست روزانهٔ یک نماد؛ `signals` سری با مقادیر ۱ (خرید/نگهداری)، ‎-۱ (فروش/خروج)، ۰ (بدون تغییر) یا DataFrame با ستون `signal` است. خروجی: `trades` (معاملات)، `equity_curve` (منحنی ارزش پرتفوی) و `stats` (بازده کل/سالانه، نوسان، شارپ، حداکثر افت، تعداد معامله) |
| `BacktestConfig(initial_capital=100_000_000, fee_pct=0.0035, allow_short=False)` | تنظیمات بک‌تست: سرمایهٔ اولیه (هم‌واحد قیمت‌ها، یعنی ریال) و کارمزد هر طرف معامله به‌صورت کسری (پیش‌فرض ۰٫۳۵٪). `allow_short` رزرو شده است و فعلاً فروش استقراضی پیاده‌سازی نشده |
| `signals_from_money_flow(flow)` | سیگنال آماده از پرچم‌های پول هوشمند: ورود پول هوشمند ⇒ خرید، خروج ⇒ فروش (خروجی `compute_money_flow_series`) |
| `signals_from_movement_power(scored, buy_threshold=30, sell_threshold=-30)` | سیگنال از امتیاز قدرت حرکت: بالای ‎+۳۰ خرید، زیر ‎-۳۰ فروش |

```python
from alinvest_codal import tsetmc, tablou
from alinvest_codal.backtest import run_backtest, signals_from_money_flow, BacktestConfig

clients = tsetmc.get_client_type_history("فولاد")
prices = tsetmc.get_price_history("فولاد")
flow = tablou.compute_money_flow_series(clients, prices)
merged = prices.merge(flow, on="date", how="left", suffixes=("", "_flow"))

result = run_backtest(merged, signals_from_money_flow(merged),
                      config=BacktestConfig(initial_capital=100_000_000, fee_pct=0.0035))
print(result.stats)    # بازده کل/سالانه، نوسان، شارپ، حداکثر افت، تعداد معامله
print(result.trades)
```

### انبار دادهٔ محلی

دانلود دوبارهٔ سابقهٔ قیمت هر روز هم کند است هم شبکه‌بر؛ ماژول `warehouse` سری‌های زمانی نمادها را **افزایشی** روی دیسک نگه می‌دارد (CSV پیش‌فرض، Parquet با extra اختیاری `pyarrow`): ردیف هم‌تاریخ با دادهٔ جدید جایگزین می‌شود و خروجی همیشه مرتب و یکتا برحسب تاریخ است.

| متد `DataWarehouse(root, fmt="csv")` | توضیح |
|---|---|
| `save(symbol, df, fmt=None)` → `Path` | ذخیرهٔ افزایشی یک DataFrame؛ ردیف‌های هم‌تاریخ با دادهٔ جدید جایگزین می‌شوند |
| `load(symbol, fmt=None)` | خواندن دادهٔ نماد؛ اگر ذخیره نشده باشد DataFrame خالی برمی‌گردد (خطا نمی‌دهد) |
| `load_all(symbols=None)` | بارگذاری دادهٔ همهٔ نمادهای انبار (یا فهرست داده‌شده) به‌صورت دیکشنری نماد → DataFrame؛ ورودی مستقیم بک‌تست پرتفوی |
| `update_from_tsetmc(symbol, adjust="none", fmt=None)` | گرفتن تازه‌ترین سابقهٔ قیمت از TSETMC و ذخیرهٔ افزایشی در انبار؛ خروجی دیکشنری گزارش به‌روزرسانی |
| `list_symbols()` / `exists(symbol)` | فهرست نمادهای ذخیره‌شده و بررسی وجود نماد در انبار |
| `warehouse_available_formats()` | فرمت‌های ذخیره‌سازی در دسترس در همین محیط (مثلاً `csv` و در صورت نصب `pyarrow` ‏`parquet`) |

```python
from alinvest_codal.warehouse import DataWarehouse

wh = DataWarehouse("./alinvest-data")
wh.update_from_tsetmc("فولاد", adjust="gap")
df = wh.load("فولاد")
all_data = wh.load_all()
```

### استریمر و هشدارها

برای رصد زندهٔ بازار (بات صف خرید/فروش، هشدار جهش حجم) دو لایه داریم:

**استریمر (`stream`):** کلاس `MarketWatcher(on_event=None, spike_multiplier=3.0, only_market_open=False)` روی اسنپ‌شات‌های دیده‌بان JSON رصد می‌کند و هنگام تغییر وضعیت نمادها رویداد (`MarketEvent` با `event_type, inscode, symbol, timestamp, data`) صادر می‌کند: `BUY_QUEUE_LOCKED` (قفل صف خرید)، `BUY_QUEUE_BROKEN` (شکستن صف خرید)، `SELL_QUEUE_LOCKED`، `SELL_QUEUE_BROKEN` و `VOLUME_SPIKE` (جهش حجم نسبت به میانگین افزایش‌های قبلی). متدها: `process_snapshot(snapshot, now=None)` برای پردازش یک اسنپ‌شات، `watch(interval_seconds=30, max_snapshots=None, use_cache=False)` برای polling زنده و `reset()` برای شروع تازه. ساعت بازار تهران (شنبه تا چهارشنبه ۹:۰۰ تا ۱۲:۳۰) با `is_market_open()` بررسی می‌شود و با `only_market_open=True` در `watch` خارج از ساعت بازار اسنپ‌شات گرفته نمی‌شود.

**قواعد هشدار (`alerts`):** لایهٔ قاعده روی همان رویدادهاست (`Alert`، `AlertRule`، `AlertEngine`): موتور وضعیت قفل صف هر نماد را نگه می‌دارد تا رویداد «شکستن صف» هم صادر شود.

| سازندهٔ قاعده | توضیح |
|---|---|
| `queue_alerts(on_lock=True, on_break=True)` | قواعد آمادهٔ صف خرید/فروش بر اساس سقف/کف مجاز و حجم صف (قفل و شکستن) |
| `smart_money_alerts(min_buyer_power=1.5)` | قواعد آمادهٔ پول هوشمند روی ستون‌های خروجی جریان پول در اسنپ‌شات (کف قدرت خریدار حقیقی) |
| `volume_spike_alerts(min_ratio=2.0)` | قاعدهٔ جهش حجم: حجم امروز حداقل `min_ratio` برابر میانگین ۲۰روزه (`avg_volume`) |

```python
from alinvest_codal.stream import MarketWatcher, is_market_open
from alinvest_codal.alerts import AlertEngine, queue_alerts, smart_money_alerts, volume_spike_alerts

if is_market_open():
    watcher = MarketWatcher(spike_multiplier=3.0, only_market_open=True)
    watcher.watch(interval_seconds=30)

engine = AlertEngine(queue_alerts() + smart_money_alerts() + volume_spike_alerts(),
                     on_alert=lambda a: print(a))   # یا هر کانال دلخواه شما (تلگرام، لاگ، …)
```

### دانلود یکجا، کندل دقیقه‌ای و بک‌تست پرتفوی (۲.۳)

| تابع | توضیح مالی |
|---|---|
| `bulk.download_symbols(symbols, adjust="none", warehouse=None, on_progress=None, use_cache=True)` → `BulkDownloadReport` | دانلود سابقهٔ قیمت فهرستی از نمادها یکی‌یکی **بدون توقف روی خطا**؛ گزارش نهایی شامل نمادهای موفق (`succeeded`)، ناموفق با دلیل (`failed`)، تعداد ردیف هر نماد (`rows`) و داده‌ها (`data`) است و در صورت دادن `warehouse` همه در انبار ذخیره می‌شوند. `on_progress` برای نوار پیشرفت |
| `bulk.download_market(warehouse=None, on_progress=None, adjust="none", symbols=None)` | دانلود سابقهٔ قیمت **کل بازار**؛ فهرست نمادها از دیده‌بان بازار گرفته می‌شود (مگر `symbols` داده شود). توجه: کل بازار حدود سه هزار درخواست است؛ برای استفادهٔ روزانه بهتر است با کش/انبار محلی انجام شود |
| `intraday.get_intraday_candles(symbol, date=None, timeframe="5m", use_cache=True)` | کندل‌های درون‌روزی (دقیقه‌ای) یک نماد برای یک روز معاملاتی؛ ریزمعاملات روز با `get_trade_details` گرفته و تجمیع می‌شوند و اگر `date` داده نشود آخرین روز معاملاتی دارای داده انتخاب می‌شود |
| `intraday.ticks_to_candles(ticks, timeframe="5m")` | تجمیع ریزمعاملات آماده (ستون‌های `datetime/price/volume/count`) به کندل OHLCV؛ بازه‌های خالی (بدون معامله) در خروجی نمی‌آیند |
| `portfolio.run_portfolio_backtest(prices, signals, config=None, price_col="open")` → `PortfolioResult` | بک‌تست چندنمادی با **وزن برابر**: سرمایه در هر روز بین نمادهایی که سیگنال خرید فعال دارند به‌طور مساوی تقسیم می‌شود؛ خروجی: منحنی ارزش کل (`equity_curve`)، معاملات هر نماد (`trades`) و آمار (`stats`)، بدون look-ahead |
| `portfolio.walk_forward(df, signal_fn, train_days=250, test_days=60, config=None)` | ارزیابی **walk-forward**: پنجره‌های متوالی آموزش/آزمون؛ در هر پنجره سیگنال با `signal_fn` با داده تا پایان همان پنجره ساخته و فقط روی بخش آزمون اجرا می‌شود تا بیش‌برازش (overfitting) مشخص شود |
| `reporting.export_report_excel(frames, path, title="")` | نوشتن چند DataFrame در شیت‌های جدا در یک فایل Excel؛ مسیر فایل برمی‌گردد |
| `reporting.export_report_html(frames, path, title="گزارش Alinvest-Core", summary=None)` | نوشتن یک صفحهٔ HTML خودایستا (بدون فایل جانبی) از چند جدول و خلاصهٔ آماری؛ مسیر فایل برمی‌گردد |

بازه‌های کندل درون‌روزی: `30s`، `1m`، `5m`، `10m`، `15m`، `30m` و `1h`. امتیازهای بنیادی Piotroski (۹ عاملی) و Altman Z-Score در `fundamental`، رویدادهای کدال در `events.codal_events` و گزارش Excel چندشیتی/HTML خودایستا در `reporting` قرار دارند.

```python
from alinvest_codal.bulk import download_symbols, download_market
from alinvest_codal.warehouse import DataWarehouse
from alinvest_codal.intraday import get_intraday_candles, ticks_to_candles
from alinvest_codal.portfolio import run_portfolio_backtest, walk_forward

wh = DataWarehouse("./alinvest-data")
report = download_symbols(["فولاد", "شپنا"], warehouse=wh)   # خطای یک نماد بقیه را متوقف نمی‌کند
candles = get_intraday_candles("فولاد", timeframe="5m")      # 30s تا 1h از ریزمعاملات
result = run_portfolio_backtest(prices, signals)             # وزن برابر، بدون look-ahead
windows = walk_forward(hist, signal_fn, train_days=250, test_days=60)
```

## رابط خط فرمان (CLI)

بعد از نصب، دستور `alinvest-core` در دسترس است:

```bash
alinvest-core version
alinvest-core doctor                     # بررسی سلامت کدال، TSETMC و شناسهٔ شاخص‌ها
alinvest-core summary فولاد              # خلاصهٔ یک‌صفحه‌ای نماد
alinvest-core history فولاد --adjust gap --csv فولاد.csv
alinvest-core watch                      # صف خرید/فروش و جهش تیک کل بازار
alinvest-core overview                   # نمای کلی بازار و شاخص‌های زنده
alinvest-core money-flow فولاد
alinvest-core events فولاد
alinvest-core quality فولاد
alinvest-core warehouse-save فولاد --root ./alinvest-data
alinvest-core warehouse-load فولاد
alinvest-core backtest فولاد --capital 100000000
alinvest-core download فولاد شپنا --root ./alinvest-data
alinvest-core candles فولاد --timeframe 5m
alinvest-core report --out report.html
```

## کدال و صورت‌های مالی

بدنهٔ اصلی کتابخانه (نسخه‌های ۱.x تا امروز بدون تغییر API) روی کدال است: جست‌وجوی اطلاعیه بر اساس نماد و بازهٔ زمانی شمسی، یافتن گزارش سالانه و میان‌دوره‌ای، صورت سود و زیان، ترازنامه، جریان وجوه نقد، تغییرات حقوق مالکانه و سود جامع، گزارش فعالیت ماهانه و جدول‌هایش، شرکت‌های فرعی و اعضای هیئت‌مدیره، متن نظر حسابرس، صورت‌های اختصاصی صندوق‌ها، و سود دوازده‌ماههٔ اخیر (TTM).

```python
import alinvest_codal as cp

income = cp.income_statement("فولاد")
balance = cp.balance_sheet("فولاد")
monthly = cp.monthly_activity("فولاد")
ttm = cp.ttm_income("فولاد")
```

خروجی‌ها در مدل‌های ساخت‌یافته (`FinancialReport`، `PortfolioReport`) می‌نشینند و DataFrameها با `to_csv`/`to_excel`/`to_json` ذخیره می‌شوند. جزئیات کامل API کدال در فایل [README_Codal_FA_legacy.md](README_Codal_FA_legacy.md) آمده است. سرور MCP فقط‌خواندنی هم با دستور `alinvest-core-mcp` (یا نام قدیمی `alinvest-codal-mcp`) از طریق stdio اجرا می‌شود و هیچ پورت شبکه‌ای باز نمی‌کند.

### جست‌وجو و دریافت اطلاعیه‌ها

ماژول‌های `search` و `discovery` روی سامانهٔ کدال (`codal.ir`) کار می‌کنند: اطلاعیه‌ها (نامه‌ها) با نماد، بازهٔ تاریخ شمسی، نوع و کد نامه پالایش می‌شوند و هر اطلاعیه با شمارهٔ پیگیری (`tracing_no`) قابل دریافت است.

| تابع | توضیح مالی |
|---|---|
| `search_letters(symbol, from_date=None, to_date=None, category=-1, letter_type=-1, audited=None, title_contains=None, letter_code=None, consolidated=None, mains=True, childs=False, ..., limit=None)` | جست‌وجوی زندهٔ اطلاعیه‌های یک نماد؛ صفحه‌به‌صفحه `Letter` yield می‌کند. تاریخ‌ها شمسی‌اند (`1404/01/01`)؛ فیلترهای `audited` (حسابرسی‌شده)، `consolidated` (تلفیقی)، `title_contains` (بخشی از عنوان) و `letter_code` (کد نوع نامه) پرکاربردترین‌ها هستند |
| `get_letter(tracing_no)` → `Letter` | دریافت یک اطلاعیه با شمارهٔ پیگیری آن (از خروجی جست‌وجو) |
| `latest_letter(symbol, **filters)` | جدیدترین اطلاعیهٔ منطبق با فیلترها؛ اگر نبود `SymbolNotFoundError` می‌دهد (نه `StopIteration`) |
| `find_companies(query, limit=10)` → `list[Company]` | یافتن شرکت‌های کدال با تطابق دقیق/پیشوندی/بخشی روی نماد یا نام شرکت |
| `financial_years(symbol)` → `list[str]` | سال‌های مالی شناخته‌شدهٔ شرکت در کدال (تاریخ‌های پایان سال مالی شمسی)؛ ورودی `find_annual_report` |
| `find_annual_report(symbol, year_end, consolidated=None, audited=None, include_subsidiaries=False)` | یافتن مستقیم گزارش سالانهٔ یک سال مالی مشخص؛ نبود گزارش ⇒ `None` |
| `find_interim_report(symbol, period_end, months, ...)` | یافتن گزارش میان‌دوره‌ای (مثلاً ۳/۶/۹ماهه) بر اساس تاریخ پایان دوره و طول دوره |
| `latest_monthly_letter(symbol, ...)` / `list_monthly_letters(...)` | آخرین نامهٔ فعالیت ماهانه / فهرست نامه‌های ماهانهٔ نماد |
| کدهای نامه (`letter_codes`) | ثابت `LETTER_CODES` و تابع `describe_letter_code` برای شناخت کد نوع هر اطلاعیه (صورت مالی، فعالیت ماهانه، مجمع و…) |

```python
from alinvest_codal import search_letters, get_letter, latest_letter

letters = list(search_letters("فولاد", from_date="1404/01/01", to_date="1404/12/29"))
letter = latest_letter("فولاد")
detail = get_letter(letter.tracing_no)
```

### صورت‌های مالی اصلی

ماژول‌های `api` و `reports` صورت‌های مالی استاندارد شرکت‌ها را از کدال می‌خوانند. همهٔ این توابع فهرستی از گزارش‌ها (`list[FinancialReport]`) برمی‌گردانند که هر گزارش جدول‌ها را به‌صورت DataFrame دارد:

| تابع | توضیح مالی |
|---|---|
| `income_statement(symbol, from_date=None, max_reports=None, use_cache=True)` | صورت سود و زیان: درآمد عملیاتی، بهای تمام‌شده، سود ناخالص/عملیاتی/خالص و سود هر سهم (EPS)؛ مبنای حاشیه سود، رشد و TTM |
| `balance_sheet(symbol, ...)` | ترازنامه: دارایی‌ها، بدهی‌ها و حقوق صاحبان سهام در تاریخ تراز؛ مبنای اهرم، نقدینگی و Altman |
| `cash_flow_statement(symbol, ...)` | صورت جریان وجوه نقد با انتخاب خودکار نسخهٔ تلفیقی/غیرتلفیقی؛ مبنای کیفیت سود و جریان نقد آزاد |
| `equity_changes_statement(symbol, ...)` | صورت تغییرات حقوق مالکانه: سود انباشته، اندوخته‌ها و اثر افزایش سرمایه بر حقوق صاحبان سهام |
| `comprehensive_income_statement(symbol, ...)` | صورت سود و زیان جامع (سود خالص + سایر اقلام سود جامع) با انتخاب خودکار تلفیقی/غیرتلفیقی |
| `modern_income_statement(symbol, ...)` / `modern_balance_sheet(symbol, ...)` | نسخه‌های مدرن/استندالون همان صورت‌ها با رفتار پارسر بالغ کتابخانه (سازگاری کامل با نسخه‌های قبلی) |
| `latest_income(symbol)` / `latest_balance_sheet(symbol)` / `latest_cash_flow(symbol)` | سریع‌ترین مسیر به آخرین گزارش هر صورت (یک `FinancialReport`)؛ برای نسبت‌های لحظه‌ای و داشبورد |
| `async_income_statement(...)` / `async_balance_sheet(...)` | نسخه‌های ناهم‌زمان (با extra ‏`[async]`) برای دریافت موازی چند نماد |

```python
import alinvest_codal as cp

reports = cp.income_statement("فولاد", from_date="1404/01/01")
latest = cp.latest_income("فولاد")
cash = cp.cash_flow_statement("فولاد")
```

توابع کمکی سطح پایین هم عمومی‌اند: `fetch_financial_reports`، `fetch_structured_sheet`، `fetch_excel_sheet`، `fetch_company_snapshot` و ثابت `FULL_STATEMENT_SHEET_IDS`. تشخیص نوع گزارش با `looks_like_financial_report` و `looks_like_portfolio_report` انجام می‌شود. منبع دادهٔ خام گزارش در ماژول `datasource` خوانده می‌شود: `get_datasource` و `get_datasource_result` (مدل `DataSourceResult`) و دریافت HTML گزارش با `fetch_report_html`.

### گزارش فعالیت ماهانه و شیت‌های اطلاعیه

گزارش فعالیت ماهانهٔ کدال (تولید، فروش، نرخ و مقدار مواد) سریع‌ترین سیگنال بنیادی بین صورت‌های مالی فصلی است؛ ماژول‌های `monthly` و `sheets` و `frames` آن را جدول‌به‌جدول می‌خوانند:

| تابع | توضیح مالی |
|---|---|
| `monthly_activity(symbol, from_date=None, to_date=None, max_reports=None)` | فهرست گزارش‌های فعالیت ماهانهٔ نماد (`list[FinancialReport]`) در بازهٔ شمسی داده‌شده |
| `find_monthly_letter(symbol, year_month)` → `Letter` | یافتن آخرین اطلاعیه‌ای که عنوانش ماه شمسی مشخص (مثل `1405/04`) را دارد |
| `get_monthly_activity(symbol, tracing_no=None, ...)` → `dict` | خواندن یک اطلاعیهٔ ماهانه و گروه‌بندی جدول‌هایش بر اساس موضوع (تولید، فروش، مواد و…) |
| `get_monthly_production_sales(symbol, tracing_no=None)` | اولین جدول تولید و فروش ماهانه به‌صورت DataFrame (مقدار و مبلغ تولید/فروش هر محصول) |
| `get_monthly_materials(symbol, tracing_no=None)` | اولین جدول مواد اولیه/مصرف ماهانه؛ اگر جدول نباشد استثنا می‌دهد (جدول ساختگی ساخته نمی‌شود) |
| `list_sheets(letter)` → `list[SheetOption]` | شیت‌هایی که یک اطلاعیه دارد، از منوی خود صفحهٔ کدال (یک درخواست) |
| `read_sheet(letter, sheet_id)` → `SheetContent` | خواندن یک شیت: اول datasource و اگر نبود جدول‌ها و متن HTML همان صفحه |
| `parse_sheet_menu(html)` / `cells_to_dataframe(...)` / `cells_to_grid(...)` / `apply_row_code_map(...)` | پارس منوی شیت از HTML و تبدیل سلول‌ها به DataFrame/شبکه با نگاشت کد سطرها (ابزار سطح پایین برای اطلاعیه‌های خاص) |

مدل‌ها: `SheetOption` و `SheetContent`. ثابت‌های دسته‌بندی ماهانه: `CATEGORY_MONTHLY_ACTIVITY` و `LETTER_TYPE_MONTHLY_ACTIVITY`.

### شرکت‌های فرعی، اعضای هیئت‌مدیره و نظر حسابرس

از پیوست (ضمیمهٔ اکسل) خود اطلاعیه‌ها خوانده می‌شود و خروجی `list[PortfolioReport]` است:

| تابع | توضیح مالی |
|---|---|
| `subsidiary_companies(symbol)` / `list_subsidiaries(...)` | شرکت‌های فرعی نماد (نام، درصد مالکیت و…)؛ برای درک ساختار هلدینگ و ارزش‌گذاری گروه |
| `affiliated_companies(symbol)` / `list_affiliates(...)` | شرکت‌های وابسته (سهامدار عمدهٔ نماد در شرکت‌های دیگر) |
| `board_members(symbol)` / `list_board_members(...)` | اعضای هیئت‌مدیرهٔ شرکت |
| `auditor_opinion_text(symbol, from_date=None, ...)` → `list[dict]` | متن نظر حسابرس (متنی است نه جدولی)؛ بندهای شرط/تأکید و نوع اظهارنظر برای ریسک‌سنجی گزارش |
| `compare_report_data(...)` | مقایسهٔ دو نسخهٔ دادهٔ یک گزارش (مثلاً قبل و بعد از اصلاحیه) |

### صورت‌های اختصاصی صندوق‌ها

ماژول `funds` صورت‌های اختصاصی صندوق‌های سرمایه‌گذاری را می‌خواند (ساختارشان با صورت‌های شرکت‌ها فرق دارد):

| تابع | توضیح مالی |
|---|---|
| `fund_income_statement(symbol)` | صورت سود و زیان صندوق (درآمدها و هزینه‌های صندوق) |
| `fund_net_assets(symbol)` | صورت خالص دارایی‌ها؛ معادل ترازنامهٔ صندوق (دارایی‌ها منهای بدهی‌ها = ارزش خالص دارایی/NAV) |
| `fund_net_assets_activity(symbol)` | صورت فعالیت خالص دارایی‌ها (تغییر NAV در دوره) |
| `fund_cash_flow_statement(symbol)` | صورت جریان وجوه نقد صندوق |
| `fund_portfolio(symbol, from_date=None, to_date=None, ...)` → `list[PortfolioReport]` | صورت‌وضعیت پورتفوی صندوق: جدول دارایی‌ها (هر ردیف یک دارایی)؛ مبنای ترکیب دارایی و تمرکز صندوق |
| `find_fund_sheet(...)` / `fund_statement(...)` | یافتن شیت صندوق در اطلاعیه / دریافت صورت عمومی صندوق |

نوع صورت با مدل `FundStatement` (مقادیر `income`، `net_assets`، `net_assets_activity` و `cash_flow`؛ نام‌های جایگزین `balance_sheet`، `activity` و `cashflow` هم پذیرفته می‌شوند) مشخص می‌شود و هر تابع شیت موردنظر را از **منوی همان اطلاعیه** پیدا می‌کند، نه با شناسهٔ ثابت شرکت‌ها. برای محدودکردن تعداد اطلاعیه‌های بررسی‌شده از `max_scan` استفاده کنید (پیش‌فرض ۲۰ اطلاعیه؛ `None` یعنی بدون سقف). نکتهٔ مهم: `net_assets_activity` صورت گردش خالص دارایی‌هاست و **صورت جریان وجوه نقد نیست**؛ تابع جریان نقد فقط شیتی را برمی‌گرداند که در منوی اطلاعیه به‌عنوان جریان نقد شناخته شود و اگر موجود نباشد چیزی جعل نمی‌کند. برای بررسی اطلاعیه‌های بدون شیت موردنظر پارامتر `skipped` بدهید (دلیل‌هایی مثل `statement_not_available` ثبت می‌شوند). در اطلاعیه‌های بررسی‌شدهٔ نمونه، منو شامل `NetAssets`، `IncomeStatement` و `NetWorkingAssets` بوده است؛ این مشاهده را نباید بدون بررسی منوی نمادهای دیگر به همهٔ صندوق‌ها تعمیم داد. برای صندوق از توابع `fund_*` استفاده کنید؛ APIهای `income_statement` و `balance_sheet` مسیر استاندارد شرکت‌ها هستند.

### TTM و snapshot

| تابع | توضیح مالی |
|---|---|
| `ttm_income(symbol, consolidated=False)` → `TTMIncome \| None` | سود و زیان **دوازده‌ماههٔ اخیر (TTM)** از جدیدترین گزارش نماد: سال مالی کامل قبل + دورهٔ جاری − دورهٔ مشابه سال قبل؛ مبنای P/E واقعی (قیمت ÷ سود ۱۲ماهه)؛ نبود گزارش `None` و ستون‌های ناکافی `DataSourceError` می‌دهد |
| `compute_ttm(report, annual_report=None)` → `TTMIncome` | محاسبهٔ TTM از گزارش‌های سود و زیانِ از پیش دریافت‌شده (بدون درخواست شبکهٔ تازه) |
| `financial_snapshot(symbol, max_reports=1, include_ownership=False)` → `list[FinancialSnapshot]` | برای هر دوره (تا `max_reports`) صورت‌های مالی اصلی یک نماد را با هم برمی‌گرداند؛ ورودی یک‌جای تحلیل بنیادی و `analyze_set` |

### کنترل کیفیت صورت‌ها (checks)

ماژول `checks` درستی عددی صورت‌ها را می‌سنجد (جمع سطرها، توازن ترازنامه، سازگاری دوره‌ها) و برای هر کنترل یک `CheckResult` (نام کنترل، وضعیت قبول/هشدار/خطا و جزئیات) برمی‌گرداند:

| تابع | توضیح |
|---|---|
| `analyze_statement(report, kind=None)` → `list[CheckResult]` | همهٔ بررسی‌های یک صورت: فرمول‌ها، ساختار، دوره، حسابرسی و هم‌خوانی‌های همان صورت |
| `analyze_set(reports: dict, prior=None)` | هم‌خوانی‌های **بین** صورت‌های یک اطلاعیه (مثلاً سود خالص صورت سود و زیان در برابر جریان نقد) و در صورت وجود، گزارش اصلی سال قبل |
| `analyze_portfolio(report)` | صورت پورتفوی صندوق: ساختار جدول و اگر ستون درصد باشد جمع درصدها (بدون ردیف «جمع» که دوباره‌شماری می‌کند) |
| `statement_kind(...)` / `detect_kind(...)` | تشخیص نوع صورت (سود و زیان، ترازنامه، جریان نقد و…) |
| `cash_flow_method(...)` | تشخیص روش صورت جریان نقد (مستقیم/غیرمستقیم) |

```python
from alinvest_codal import analyze_statement, income_statement

results = analyze_statement(income_statement("فولاد")[0])
for r in results:
    print(r)  # CheckResult با نام کنترل، وضعیت و جزئیات
```

### حسابرسی نماد (audit)

ماژول `audit` ممیزی کامل یک نماد است: آخرین صورت‌های مالی را می‌گیرد، همهٔ بررسی‌های `checks` را اجرا می‌کند و با نسخهٔ قبلی و **اصلاحیه‌ها** مقایسه می‌کند تا تغییر ارقام بعد از انتشار مشخص شود:

| تابع | توضیح |
|---|---|
| `audit_symbol(symbol, kind="auto", full=False, prior_original=True, compare_amendment=False)` → `SymbolAudit` | حسابرسی آخرین صورت‌های نماد؛ خروجی شامل نتایج همهٔ بررسی‌ها و مقایسه با نسخهٔ قبلی/اصلاحیه است |
| `audit_symbols(symbols, kinds=None, ...)` → `list[SymbolAudit]` | حسابرسی چند نماد یکی‌یکی؛ خطای هر نماد فقط در خروجی همان نماد ثبت می‌شود و بقیه ادامه پیدا می‌کنند |
| `write_reports(audits, out_dir)` → `dict[str, Path]` | نوشتن خروجی روی دیسک: `summary.csv` (یک سطر برای هر نماد)، `checks.csv` (همهٔ بررسی‌ها) و `audit.json` (کامل) |

اصلاحیه‌ها در ماژول `amendments` مدیریت می‌شوند.

### اتوماسیون و ذخیره‌سازی محلی

ماژول‌های `automation`، `store` و `cache`:

| جزء | توضیح |
|---|---|
| `CodalBot(symbols=None, funds=None, output_dir="codal_results", from_date=None, store=None)` | اجرای خودکار دوره‌ای برای فهرستی از نمادها/صندوق‌ها (مدل `CodalRun`، خروجی هر اجرا `OperationResult`)؛ مناسب دریافت شبانهٔ صورت‌ها و اطلاعیه‌های جدید |
| `fetch_since(symbol, from_date=None, to_date=None, last_tracing_no=None, **filters)` | دریافت افزایشی اطلاعیه‌ها از یک تاریخ/شمارهٔ پیگیری به بعد (برای اجرای دوره‌ای بدون تکرار) |
| `SQLiteStore(path, absent_ttl=21600)` | ذخیرهٔ ساخت‌یافته و thread-safe در SQLite با حالت WAL (مدل `StoredDatasource`)؛ برای کش ماندگار پاسخ‌های کدال |
| `Cache(directory=None, ttl=3600, enabled=True, max_memory_entries=512)` | کش با لایهٔ حافظه (LRU) و لایهٔ اختیاری دیسک و عمر (TTL) قابل تنظیم؛ روی همهٔ درخواست‌ها اعمال می‌شود |

### مدل‌ها و لایهٔ HTTP

مدل‌های دامنه در ماژول `models`: `Letter`، `Company`، `FinancialReport`، `PortfolioReport`، `FinancialSnapshot`، `TTMIncome`، `DataSourceResult`، `ReportQuality`، `SubsidiaryCompany` و `BoardMember`.

لایهٔ HTTP در ماژول‌های `http`، `config` و `endpoints`: کلاینت `CodalHTTPClient`، تنظیمات `CodalConfig` و `DEFAULT_CONFIG`، ثابت‌های `BROWSER_HEADERS`، کلاس `CodalEndpoint` و توابع مدیریت کش/حالت‌ها (`configure`، `clear_cache`، `safe_mode`، `fast_mode`، `reset_circuit_breaker`، `symbol_pause`، `reset_symbol_pacing`). پارس HTML در `parsers`، فرمول‌ها و محاسبات صورت‌ها در `formulas`، کمکی‌های عمومی در `utils` (مثل `validate_jdate`)، نوار پیشرفت در `progress` (`ConsoleProgress`، `SearchProgress`)، نمای یکپارچه در `codal` (کلاس `Codal`)، سلامت سرویس در `health` (`health_check`) و سرور MCP در `mcp_server`: سرور فقط‌خواندنی با ابزارهای `find_companies`، `financial_years`، `search_notices`، `annual_report`، `financial_statement` و `monthly_activity` که مستقیماً APIهای عمومی کتابخانه را فراخوانی می‌کنند؛ هیچ ابزار تغییردهندهٔ داده‌ای ارائه نمی‌شود، تعداد نتایج و ردیف‌ها محدود است (جست‌وجوی اطلاعیه حداکثر ۲۵ نتیجه، صورت مالی حداکثر ۵ گزارش، جدول‌ها حداکثر ۱۰۰ ردیف) و اگر پاسخ از ۳۰٬۰۰۰ نویسه بیشتر شود کوتاه و با `truncated=true` برگردانده می‌شود. نمونهٔ پیکربندی کلاینت MCP محلی:

```json
{
  "mcpServers": {
    "alinvest-core": {
      "command": "alinvest-core-mcp",
      "args": []
    }
  }
}
```

پردازش و تحلیل جدول‌های گزارش در ماژول `analytics`: نرمال‌سازی فارسی (`normalize_fa`)، استانداردسازی ستون‌ها (`standardize_columns`)، پاک‌سازی جدول (`clean_table`)، تبدیل به JSON (`dataframe_to_json`)، ساخت مدل‌های شرکت فرعی/عضو هیئت‌مدیره (`subsidiary_models`، `board_models`) و مقایسهٔ گزارش‌ها (`compare_reports`). ثابت‌های برند در سطح بسته: `BRAND`، `DISTRIBUTION_NAME` و `__version__`.

facade اصلی برای شروع سریع:

```python
from alinvest_codal import Codal

bot = Codal("فولاد", from_jdate="1404/01/01")   # نماد و تاریخ شروع الزامی‌اند
reports = bot.income_statement()
letters = bot.letter(limit=10)
bot.set_issuer("فملی")
```

### نام و سازگاری

نام توزیع `Alinvest-Core`، نام ایمپورت `alinvest_codal` و دستور CLI ‏`alinvest-core` است. از نسخهٔ 2.4.0 نام قدیمی `alilnvest_codal` از این بسته حذف شده تا با کتابخانهٔ مستقل `Alilnvest-Codal` تداخل نکند؛ در کدهای قدیمی ایمپورت را به `alinvest_codal` تغییر دهید.

## سود نقدی هر سهم (DPS)

TSETMC این داده را ندارد؛ کتابخانه آن را از فیلد «سود نقدی هر سهم» اطلاعیه‌های **تصمیمات مجمع عمومی عادی** در کدال می‌خواند و هرگز محاسبه یا حدس نمی‌زند.

```python
from alinvest_codal import tsetmc

dps = tsetmc.get_dps("فولاد", max_years=3)
print(dps[["fiscal_year_end", "jdate", "dps_after_tax", "eps"]])
```

| ستون | معنی |
| --- | --- |
| `fiscal_year_end` | پایان سال مالی (شمسی) |
| `date` / `jdate` | تاریخ برگزاری مجمع (میلادی / شمسی)؛ اگر در متن پیدا نشود خالی است |
| `dps_after_tax` | سود نقدی مصوب هر سهم (ریال) |
| `eps` | سود خالص هر سهم در همان اطلاعیه (ریال) |
| `tracing_no` | شمارهٔ اطلاعیه برای تطبیق دستی |

ورودی باید نماد فارسی باشد (نه `inscode`). برای هر سال جدیدترین اطلاعیهٔ دارای این فیلد (مثلاً اصلاحیه) ملاک است. تابع هم‌ارز `dividends.get_dividends` است و `dividends.parse_dividend` محتوای یک شیت را می‌خواند.

## گزارش میان‌دوره‌ای و TTM

```python
import alinvest_codal as cp

report = cp.find_interim_report("فولاد", "1405/06/31", 6)
ttm = cp.ttm_income("فولاد")          # consolidated=True برای تلفیقی
if ttm:
    print(ttm.period_end, ttm.months, ttm.annual_tracing_no)
    print(ttm.table)                  # current, prior, last_year, ttm
```

TTM = سال مالی کامل قبل + دورهٔ جاری − دورهٔ مشابه سال قبل. اگر گزارش میان‌دوره‌ای ستون سال کامل را ندارد (مثلاً بعضی بانک‌ها)، آن رقم از گزارش سالانه خوانده و شمارهٔ آن در `annual_tracing_no` ثبت می‌شود؛ در این حالت رقم سال قبل تجدید ارائه نشده است. ردیف‌های هر سهم و سرمایه محاسبه نمی‌شوند. اگر ستون‌ها قابل تشخیص نباشند `DataSourceError` (یا زیرکلاس `ttm.AnnualColumnMissing`) صادر می‌شود.

## خلاصهٔ نماد

```python
import alinvest_codal as cp

data = cp.symbol_summary("فولاد")   # consolidated=True برای تلفیقی
print(cp.format_summary(data))
print(data.pe_ttm, data.errors)
```

یا در خط فرمان: `alinvest-core summary فولاد`. خروجی `symbol_summary` از نوع `SymbolSummary` است. قیمت، درآمد و سود دوازده‌ماهه، حاشیه سود، EPS و P/E، نسبت بدهی، سود نقدی و پول هوشمند را کنار هم می‌گذارد. مبلغ‌های صورت مالی به میلیون ریال‌اند؛ عدد غیرقابل‌محاسبه `None` می‌ماند و دلیلش در `errors` می‌آید.

## بررسی سلامت (doctor)

پیش از گزارش خطا این دستور را اجرا کنید:

```bash
alinvest-core doctor          # پیش‌فرض: فولاد
alinvest-core doctor وبملت
```

کدال (جست‌وجو، فهرست شرکت‌ها، سال‌های مالی) و TSETMC (نماد، سابقهٔ قیمت، شاخص‌های زنده و شناسهٔ چهار شاخص اصلی) را بررسی می‌کند. `OK` سالم، `WARN` قابل استفاده با احتیاط و `FAIL` ناموفق است؛ با وجود `FAIL` کد خروج ۱ است. در کد: `from alinvest_codal import doctor` و `doctor.run("فولاد")`.

## ابزارهای تکمیلی

### اندیکاتورهای تکی

همه در `alinvest_codal.technical` و روی DataFrame قیمت: `sma(df, period=20)`، `ema(df, period=12)`، `rsi(df, period=14)`، `macd(df, fast=12, slow=26, signal=9)`، `bollinger_bands(df, period=20, mult=2.0)`، `atr(df, period=14)`، `stochastic(df, k_period=14, d_period=3)`، `adx(df, period=14)` و `support_resistance(df, window=20)`.

### اصلاحیه‌ها

| تابع (`alinvest_codal.amendments`) | کاربرد |
| --- | --- |
| `is_amendment(report)` | آیا گزارش اصلاحیه است |
| `find_original(current, candidates)` | یافتن اطلاعیهٔ اولیهٔ هم‌دوره و هم‌نوع |
| `differences(current, original, tolerance=1.0)` | فهرست عددهای تغییرکرده |
| `compare_with_original(kind, current, original)` | همان مقایسه در قالب `CheckResult` |

### سلامت سرویس و ابزارهای سطح پایین

- `health.health_check()` دسترسی به کدال را بدون پرتاب استثنا می‌سنجد و `health.explain(result)` نتیجه را توضیح می‌دهد.
- `audit.write_raw(audits, out_dir)` دادهٔ خام حسابرسی را ذخیره می‌کند و `audit.prior_window(period_end)` بازهٔ گزارش سال قبل را می‌دهد.
- `tsetmc.clear_tsetmc_cache()` کش حل نماد و کش HTTP را پاک می‌کند.
- `sheets.extract_html_content(html)` جدول‌ها و متن صفحه و `sheets.auditor_text_from_html(html)` متن نظر حسابرس را استخراج می‌کنند.
- `checks`: `summarize`، `column_layout`، `data_columns`، `column_title`، `period_of`، `index_rows`، `find_exact`، `find_tokens`، `net_profit_row`، `is_direct_method`، `row_key` و `to_number` برای کار مستقیم با ردیف و ستون صورت‌ها.
- `mcp_server.create_server()` سرور MCP را برای استفادهٔ برنامه‌ای می‌سازد.

## محدودیت‌ها و نکات شبکه

- کدال تعداد درخواست‌ها را محدود می‌کند (HTTP 429). بین اجراهای سنگین فاصله بگذارید یا با `cp.configure(min_delay=3, max_delay=4)` سرعت را کم کنید.
- کدال گاهی کند است و `NetworkError` با timeout می‌دهد؛ کمی بعد دوباره اجرا کنید.
- ساختار اطلاعیه‌ها ممکن است تغییر کند؛ عددهای مهم را با `tracing_no` در خود کدال تطبیق دهید.

### فاصلهٔ امن درخواست‌ها

برای کم‌کردن خطر محدودشدن IP، بین درخواست‌ها ۱٫۵ تا ۲٫۵ ثانیه فاصله است و بعد از HTTP 429 تا دو دقیقه دست‌کم ۵ ثانیه می‌شود. این فاصله روی TSETMC هم اعمال می‌شود، پس دانلود گروهی کندتر است. تغییر آن: `cp.configure(min_delay=3, max_delay=4)`. کدال سقف رسمی اعلام نکرده و هیچ مقداری مصونیت را تضمین نمی‌کند.

## مدیریت خطا و اصول داده

- همهٔ خطاهای کتابخانه از `CodalError` ارث می‌برند و فیلدهای ساخت‌یافته (`symbol`، `url`، `tracing_no`، `status_code`) دارند؛ متن پیام فارسی است ولی برای تصمیم‌گیری برنامه‌نویسی‌شده روی متن پیام پارس نکنید. زیرکلاس‌ها (ماژول `exceptions`): `CodalNotFoundError`، `DataSourceError`، `CodalParsingError`، `NetworkError`، `CodalNetworkError`، `RateLimitError`، `SymbolNotFoundError`، `ExcelParseError` و هشدار `NewerReportSkippedWarning`.
- «نبود داده» با «خطای شبکه» قاطی نمی‌شود: مثلاً نبود DPS به‌صورت `CodalNotFoundError` گزارش می‌شود ولی خطای شبکه پنهان نمی‌ماند.
- دادهٔ ناموجود هرگز صفر ساختگی نمی‌شود؛ `None`/`NaN` برمی‌گردد.
- همهٔ خروجی‌های بازار ستون `source` و `fetched_at` دارند.
- درخواست‌ها از لایهٔ HTTP واحد کتابخانه رد می‌شوند: کش، فاصلهٔ درخواست، retry روی 429/5xx و circuit-breaker همیشه فعال‌اند.

## تست و توسعه

تست‌های آفلاین با هر push و pull request در GitHub Actions روی Python 3.10، 3.12 و 3.14 اجرا می‌شوند.

```bash
pip install -e ".[test,async]"
python -m pytest tests -q          # کاملاً آفلاین؛ بدون نیاز به شبکهٔ ایران
```

تست‌ها با نمونه‌های واقعی پاسخ‌های TSETMC (ثبت‌شده در پروب ۲۳ دسامبر ۲۰۲۶) نوشته شده‌اند و همهٔ لایه‌ها — از پارسرها تا بک‌تست و CLI — را پوشش می‌دهند (تست‌های آفلاین). اسکریپت اسموک زنده در `scripts/live_tsetmc_smoke.py` برای اجرای دستی روی شبکهٔ ایران نگه داشته شده است.

تغییرات هر نسخه در `CHANGELOG.md` ثبت می‌شود.

## سوالات متداول

**چطور دادهٔ بورس ایران را در پایتون دانلود کنم؟**
با `pip install Alinvest-Core` و بعد `tsetmc.get_price_history("فولاد")`؛ برای دانلود یکجای چند نماد از `bulk.download_symbols` استفاده کنید.

**تفاوت کدال و TSETMC چیست؟**
کدال سامانهٔ اطلاعیه‌ها و صورت‌های مالی شرکت‌هاست (`income_statement`، `balance_sheet` و…)؛ TSETMC دادهٔ بازار و معاملات است (قیمت، حجم، عمق بازار، حقیقی/حقوقی). این کتابخانه هر دو را در یک ایمپورت می‌دهد.

**آیا روی Termux اجرا می‌شود؟**
بله؛ وابستگی‌ها سبک‌اند و تست زندهٔ کتابخانه روی Termux با شبکهٔ ایران انجام شده است.

**آیا به اینترنت خارج از ایران نیاز دارد؟**
endpointهای TSETMC روی شبکهٔ ایران پاسخ می‌دهند؛ از خارج از ایران ممکن است در دسترس نباشند.

**نام ایمپورت چیست؟** `alinvest_codal`.
`alinvest_codal`.

**امتیاز Piotroski و Altman Z-Score چه کاربردی دارند؟**
Piotroski (F-Score نه‌عاملی، ۰ تا ۹) سلامت بنیادی شرکت را می‌سنجد (سودآوری، اهرم/نقدینگی و کارایی عملیاتی) و Altman Z-Score ریسک ورشکستگی را در سه ناحیهٔ `distress` / `grey` / `safe` دسته‌بندی می‌کند؛ هر دو در `alinvest_codal.fundamental` با دادهٔ واقعی صورت‌ها کار می‌کنند و عاملِ بدون داده را در خروجی اعلام می‌کنند.

**بک‌تست این کتابخانه look-ahead دارد؟**
نه؛ سیگنال پایان روز `t` در بازشدن روز `t+1` اجرا می‌شود، کارمزد درصدی اعمال می‌شود و `walk_forward` هم سیگنال را با داده تا پایان همان پنجره می‌سازد. برای استراتژی چندنمادی از `run_portfolio_backtest` با وزن برابر استفاده کنید.

**قیمت تعدیل‌شده برای تحلیل تکنیکال لازم است؟**
برای نمودار و بک‌تست بله؛ افزایش سرمایه و سود نقدی قیمت را دچار گسست می‌کنند. `get_price_history(..., adjust="gap")` تعدیل شکاف و `adjust.apply_full_adjustment` تعدیل کامل (شکاف + افزایش سرمایه + سود نقدی) را می‌دهند.

**چطور پول هوشمند را خودکار رصد کنم؟**
سری زمانی را با `tablou.compute_money_flow_series` بسازید، سیگنال را با `signals_from_money_flow` بگیرید و برای هشدار زنده از `alerts.smart_money_alerts` روی `AlertEngine` یا `stream.MarketWatcher` استفاده کنید.

## حمایت از پروژه

Alinvest-Core یک پروژهٔ متن‌باز و رایگان است و نگهداری و توسعهٔ آن (دادهٔ زندهٔ بازار، تست‌ها و سازگاری با تغییرات کدال و TSETMC) با حمایت کاربران ادامه پیدا می‌کند. اگر این کتابخانه در کار یا پروژهٔ شما به کارتان آمده، با هرکدام از این روش‌ها از توسعهٔ آن پشتیبانی کنید:

- **ستاره دادن در GitHub** — ساده‌ترین و مؤثرترین حمایت: به مخزن [Alinvest/Alinvest-Core](https://github.com/Alilnvest/Alinvest-Core) ستاره بدهید تا پروژه بیشتر دیده شود.
- **معرفی و اشتراک‌گذاری** — کتابخانه را به معامله‌گران، تحلیل‌گران و توسعه‌دهندگان دیگری که با بورس ایران کار می‌کنند معرفی کنید.
- **گزارش خطا و پیشنهاد** — خطاها و ایده‌هایتان را در بخش Issues مخزن ثبت کنید؛ گزارش دقیق (نماد، تابع، پیام خطا و نسخهٔ کتابخانه) سریع‌تر رسیدگی می‌شود.
- **مشارکت در توسعه** — کد، تست یا مستندات را با Pull Request ارسال کنید؛ برای شروع، راهنمای بخش «تست و توسعه» کافی است.
- **حمایت مالی** — اگر مایلید از نظر مالی هم پشتیبانی کنید، از صفحهٔ [حمایت مالی از توسعهٔ پروژه](https://daramet.com/Alilnvest) اقدام کنید. هر مبلغی، حتی کم، در ادامهٔ نگهداری داده و تست‌های زندهٔ کتابخانه اثر دارد.

پیشاپیش از حمایت و بازخورد شما سپاسگزاریم؛ نظرات شما مستقیماً روی مسیر توسعهٔ نسخه‌های بعدی اثر می‌گذارد.

## اطلاعات پروژه و پیوندهای رسمی

| مشخصات | مقدار |
|---|---|
| نسخه | `2.6.0` |
| نام پروژه | `Alinvest-Core` |
| نام پکیج | `Alinvest-Core` |
| نام ماژول پایتون | `alinvest_codal` |
| حداقل نسخهٔ Python | `3.10` |
| منبع داده | سامانهٔ کدال ایران و TSETMC |
| مجوز | MIT |

- [مخزن GitHub](https://github.com/Alilnvest/Alinvest-Core)
- [صفحهٔ PyPI](https://pypi.org/project/Alinvest-Core/)
- [ثبت مشکل یا پیشنهاد](https://github.com/Alilnvest/Alinvest-Core/issues)
- [کانال بله](https://ble.ir/Alilnvest)
- [کانال تلگرام](https://t.me/Alilnvest)

## مجوز و سلب مسئولیت

این پروژه تحت مجوز MIT منتشر شده است. برای جزئیات، فایل [LICENSE](LICENSE) را ببینید.

Alinvest-Core ابزاری برای دریافت و پردازش اطلاعات منتشرشده در کدال و بازار است و به‌تنهایی توصیهٔ سرمایه‌گذاری محسوب نمی‌شود. صحت و دسترس‌پذیری داده‌ها به وضعیت سرویس‌های کدال و TSETMC وابسته است؛ داده‌های دریافتی را پیش از استفادهٔ عملیاتی بررسی کنید.

---

<p align="center">
  <a href="https://daramet.com/Alilnvest">
    <img src="https://img.shields.io/badge/حمایت%20از%20توسعه-Alinvest-159e89" alt="حمایت از توسعهٔ Alinvest">
  </a>
  <br>
  <a href="https://daramet.com/Alilnvest">حمایت مالی از توسعهٔ پروژه</a>
  <br><br>
  <strong>Alinvest-Core</strong><br>
  کتابخانهٔ پایتون برای داده‌های مالی، اطلاعیه‌های کدال و بازار بورس ایران
</p>
