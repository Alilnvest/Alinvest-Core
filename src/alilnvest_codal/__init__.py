"""سازگاری با نام قدیمی ایمپورت (``alilnvest_codal``).

نام صحیح و فعلی کتابخانه ``Alinvest`` است و ایمپورت استاندارد آن
``alinvest_codal`` می‌باشد. این بسته فقط برای اینکه کدهای نوشته‌شده با
نسخه‌های قبلی نشکنند نگه داشته شده و همه‌چیز را از بستهٔ اصلی re-export
می‌کند؛ زیرماژول‌ها (مثل ``alilnvest_codal.tsetmc``) هم به‌صورت پویا به
معادل جدیدشان وصل می‌شوند.
"""

import sys as _sys

from alinvest_codal import *  # noqa: F401,F403
from alinvest_codal import __all__  # noqa: F401
from alinvest_codal import __version__  # noqa: F401

# اتصال زیرماژول‌های نام قدیمی به زیرماژول‌های نام جدید:
for _name in list(_sys.modules):
    if _name.startswith("alinvest_codal."):
        _sys.modules.setdefault(
            "alilnvest_codal." + _name.split(".", 1)[1], _sys.modules[_name]
        )

def __getattr__(name):
    import alinvest_codal as _new

    return getattr(_new, name)
