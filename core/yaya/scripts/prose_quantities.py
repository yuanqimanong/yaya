"""Recognize literal quantities in the visible portions of a prose snapshot."""
import re


def _quantity_terms(values):
    # Match longer terms first; allow horizontal whitespace within multiword terms.
    return "(?:" + "|".join(re.escape(value).replace(r"\ ", r"[ \t]+")
                            for value in sorted(set(values), key=lambda s: (-len(s), s))) + ")"


_QUANTITY_CURRENCIES = (
    "USD", "EUR", "GBP", "CNY", "RMB", "JPY", "HKD", "SGD", "AUD", "CAD", "CHF", "INR", "KRW",
    "人民币", "美元", "欧元", "英镑", "日元", "港元", "港币", "新加坡元", "澳元", "加元", "瑞士法郎", "卢比", "韩元",
    "$", "€", "£", "¥", "￥", "₹", "₩",
)
_QUANTITY_SCALES = ("万亿", "亿", "万", "千", "百", "trillion", "billion", "million", "thousand")
_QUANTITY_UNITS = (
    "%", "％", "个百分点", "百分点", "个基点", "基点", "percentage points", "percentage point",
    "basis points", "basis point", "percent", "bp", "bps", "pp", "元",
    "TiB/s", "GiB/s", "MiB/s", "KiB/s", "TB/s", "GB/s", "MB/s", "KB/s", "B/s",
    "TiB", "GiB", "MiB", "KiB", "TB", "GB", "MB", "KB", "B", "Tb", "Gb", "Mb", "Kb",
    "Tbps", "Gbps", "Mbps", "Kbps", "kbps", "bit/s", "bits/s", "bytes", "byte", "bits", "bit",
    "纳秒", "微秒", "毫秒", "秒", "分钟", "小时", "天", "年",
    "nanoseconds", "nanosecond", "microseconds", "microsecond", "milliseconds", "millisecond",
    "seconds", "second", "minutes", "minute", "hours", "hour", "days", "day", "years", "year",
    "ns", "μs", "µs", "us", "ms", "min", "s", "h", "kg", "km", "cm", "g", "m",
)
_Q_SPACE = r"[ \t]*"
_Q_SIGN = r"[-+−]"
_Q_CURRENCY = _quantity_terms(_QUANTITY_CURRENCIES)
_MONEY_MARK = re.compile(_quantity_terms((*_QUANTITY_CURRENCIES, "元")))
_Q_UNIT = _quantity_terms((*_QUANTITY_CURRENCIES, *_QUANTITY_UNITS))
_Q_SCALE = "(?i:" + _quantity_terms(_QUANTITY_SCALES) + ")"
_Q_COEFFICIENT = r"(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|(?<!\.)\.\d+)"
_MONTH = r"(?:0?[1-9]|1[0-2])"
_DAY = r"(?:0?[1-9]|[12]\d|3[01])"
_DATE = rf"\d{{4}}(?:-{_MONTH}-{_DAY}|/{_MONTH}/{_DAY}|年{_MONTH}月{_DAY}日)"
_TIME = r"(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d(?:\.\d+)?)?"
_ZONE = r"(?:Z|[+-](?:[01]\d|2[0-3]):?[0-5]\d)"
_DATETIME = rf"(?:{_DATE}(?:[T ]{_TIME}{_ZONE}?)?|{_TIME}{_ZONE}?)"
_QUANTITY = re.compile(
    r"(?<![A-Za-z_\d])"
    + rf"(?:{_DATETIME}|"
    # Signs adjoin their currency or numeral; a Markdown '- ' is not a sign.
    + rf"(?:{_Q_SIGN}(?:{_Q_CURRENCY}{_Q_SPACE})?|{_Q_CURRENCY}{_Q_SPACE}{_Q_SIGN}?)?"
    + _Q_COEFFICIENT + r"(?:[eE][-+−]?\d+)?"
    + rf"(?:{_Q_SPACE}(?:{_Q_SCALE}(?:{_Q_SPACE}{_Q_UNIT})?|{_Q_UNIT}))?"
    + r")(?![A-Za-z_\d])"
)


def numbers(scan):
    """Literal quantities in visible prose; no conversion or semantic inference."""
    # Keep masked code and quotes as boundaries between currency and amount tokens.
    visible = "".join("\x00" if original != masked else masked
                      for original, masked in zip(scan.text, scan.masked))
    values = []
    for match in _QUANTITY.finditer(visible):
        value_start, value_end = match.span()
        value = match.group(0)
        if _MONEY_MARK.search(value):
            start, end = match.span()
            while start > 0 and visible[start - 1] in " \t":
                start -= 1
            while end < len(visible) and visible[end] in " \t":
                end += 1
            if {"(": ")", "（": "）"}.get(visible[start - 1:start]) == visible[end:end + 1]:
                value_start, value_end = start - 1, end + 1
        prefix = value_start
        while prefix > 0 and visible[prefix - 1] in " \t":
            prefix -= 1
        operator = visible[max(0, prefix - 2):prefix]
        if operator not in {"<=", ">=", "==", "!="}:
            operator = visible[max(0, prefix - 1):prefix]
        if operator in {"<=", ">=", "==", "!=", "<", ">", "=", "≤", "≥", "≠", "≈", "~"}:
            operator_start = prefix - len(operator)
            if operator_start == 0 or visible[operator_start - 1] not in "<>=!≤≥≠≈~":
                value_start = operator_start
        if values:
            prior_start, prior_end = values[-1]
            gap = visible[prior_end:value_start]
            # Preserve ordered ranges, ratios and fractions as literal expressions.
            # In 5-10 or 5~10, the second quantity token includes the sign or tilde.
            joined = re.fullmatch(r"[ \t]*(?:[-–—…~～〜/:∶⁄]|\.\.)[ \t]*", gap)
            adjacent_minus = (re.fullmatch(r"[ \t]*", gap)
                              and visible[value_start:value_start + 1] in {"-", "~"})
            if joined or adjacent_minus:
                values[-1] = (prior_start, value_end)
                continue
        values.append((value_start, value_end))
    return [visible[start:end] for start, end in values]
