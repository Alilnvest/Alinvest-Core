"""مهلت ۱۲۰ تا ۱۸۰ ثانیه و تلاش مجدد هنگام قطعی اتصال (DNS). داخل پوشهٔ پروژه: python fix_net.py"""
import pathlib
import sys

H = pathlib.Path("src/alinvest/http.py")
if not H.exists() or "_TIMEOUT_STEPS" not in H.read_text(encoding="utf-8"):
    sys.exit("داخل پوشهٔ پروژهٔ 3.0.1 اجرا کنید.")


def edit(path, old, new):
    path = pathlib.Path(path)
    s = path.read_text(encoding="utf-8")
    if new in s:
        return
    if old not in s:
        sys.exit(f"متن مورد انتظار در {path} پیدا نشد: {old[:60]!r}")
    path.write_text(s.replace(old, new), encoding="utf-8")


edit(H, "_TIMEOUT_STEPS = (30.0, 60.0)  # پیش از رسیدن به TIMEOUT\n",
     "_TIMEOUT_STEPS = (120.0,)  # پیش از رسیدن به TIMEOUT\n")
edit(H, '_env_delay("CODAL_TIMEOUT", 120.0)', '_env_delay("CODAL_TIMEOUT", 180.0)')
edit(H, '"""۳۰ ← ۶۰ ← TIMEOUT؛', '"""۱۲۰ ← TIMEOUT؛')
edit(H, '''        except requests.exceptions.ConnectTimeout:
            # درخواست به سرور نرسیده است.
            if attempt >= CONNECT_RETRIES:
                raise
        except requests.exceptions.ReadTimeout:''', '''        except requests.exceptions.ConnectionError:
            # مهلت اتصال، خطای DNS یا قطع لحظه‌ای؛ تکرار GET بی‌خطر است.
            if attempt >= CONNECT_RETRIES:
                raise
        except requests.exceptions.ReadTimeout:''')
edit(H, "        time.sleep(min(attempt, 3))\n", "        time.sleep(attempt * 3)\n")
edit("src/alinvest/config.py", "    timeout: float = 120.0\n", "    timeout: float = 180.0\n")
edit("src/alinvest/config.py", '_env_float("CODAL_TIMEOUT", 120.0)', '_env_float("CODAL_TIMEOUT", 180.0)')

T = "tests/test_connect_retry.py"
edit(T, 'monkeypatch.setattr(http, "TIMEOUT", 120.0)', 'monkeypatch.setattr(http, "TIMEOUT", 180.0)')
edit(T, "def test_timeout_grows_30_60_120(", "def test_timeout_starts_at_120_then_180(")
edit(T, "    assert used == [30, 60, 120]\n",
     "    connect = error is requests.exceptions.ConnectTimeout\n"
     "    assert used == ([120, 180, 180] if connect else [120, 180])\n")
s = pathlib.Path(T).read_text(encoding="utf-8")
if "def test_dns_failure_is_tried_again" not in s:
    pathlib.Path(T).write_text(s + '''

def test_dns_failure_is_tried_again(monkeypatch):
    calls = _prepare(monkeypatch, [requests.exceptions.ConnectionError("name resolution")])
    with pytest.raises(NetworkError):
        http.get("https://example.invalid/dns", use_cache=False)
    assert len(calls) == 3
''', encoding="utf-8")
edit("README.md", "مهلت پله‌ای است: ۳۰، بعد ۶۰ و بعد ۱۲۰ ثانیه. اگر اتصال برقرار نشود تا سه بار دیگر تلاش می‌شود.",
     "مهلت پاسخ از ۱۲۰ ثانیه شروع می‌شود و تا ۱۸۰ می‌رود. اگر اتصال برقرار نشود (مهلت، DNS یا قطعی) تا سه بار دیگر تلاش می‌شود.")
edit("CHANGELOG.md", "- مهلت پله‌ای برای اینترنت ضعیف: ۳۰ ← ۶۰ ← ۱۲۰ ثانیه، هم برای اتصال و هم برای پاسخ دیررس.\n",
     "- برای اینترنت ضعیف: مهلت ۱۲۰ تا ۱۸۰ ثانیه و تلاش مجدد هنگام خطای اتصال و DNS.\n")
print("انجام شد")
