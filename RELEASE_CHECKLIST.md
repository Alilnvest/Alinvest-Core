# چک‌لیست انتشار 3.0.1

- [ ] `python scripts/check_release.py`
- [ ] `python -m pytest tests -q` و `ruff check src tests scripts`
- [ ] `alinvest doctor`
- [ ] `rm -rf build dist src/*.egg-info && python -m build && twine check dist/*`
- [ ] نصب wheel در محیط تازه و `alinvest version`
- [ ] `twine upload dist/*`
- [ ] commit، tag `v3.0.0` و push؛ بررسی تب Actions
