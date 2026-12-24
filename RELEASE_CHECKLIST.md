# چک‌لیست انتشار 2.6.0

- [ ] `python scripts/check_release.py`
- [ ] `python -m pytest tests -q`
- [ ] `alinvest-core doctor`
- [ ] `rm -rf build dist src/*.egg-info && python -m build && twine check dist/*`
- [ ] `twine upload dist/*`
- [ ] commit، tag `v2.5.1` و push؛ بررسی تب Actions
