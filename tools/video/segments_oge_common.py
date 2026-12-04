"""Shared number-to-speech helpers and common beats for the Oil, Gas & Energy walkthroughs
(mfg-use-cases use cases 11-15). Same conventions as segments_mfg_p2p.py."""

_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
         "fourteen fifteen sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    n = int(round(n))
    if n < 0:
        return "minus " + words(-n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else " " + _ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return _ONES[n // 100] + " hundred" + ("" if not rest else " and " + words(rest))
    for div, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= div:
            rest = n % div
            sep = "" if not rest else (" and " if rest < 100 else " ")
            return words(n // div) + " " + name + ("" if not rest else sep + words(rest))


def _decimal(x, places):
    s = f"{abs(x):.{places}f}"
    if "." in s:  # never strip zeros from a whole number ("110" -> "11")
        s = s.rstrip("0").rstrip(".")
    whole, _, frac = s.partition(".")
    out = ("minus " if x < 0 else "") + words(int(whole))
    if frac:
        out += " point " + " ".join(_ONES[int(c)] for c in frac)
    return out


def num(x):
    """Large counts spoken compactly: 34010904 -> thirty four million."""
    for div, name in ((10 ** 9, "billion"), (10 ** 6, "million")):
        if abs(x) >= div:
            v = x / div
            return f"{_decimal(v, 2 if abs(v) < 10 else 1 if abs(v) < 100 else 0)} {name}"
    return words(x)


def money(x):
    neg = x < 0
    x = abs(x)
    for div, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if x >= div:
            v = x / div
            out = f"{_decimal(v, 2 if v < 10 else 1 if v < 100 else 0)} {name} dollars"
            break
    else:
        out = f"{words(x)} dollars"
    return ("minus " if neg else "") + out


def usd(x):
    """Dollars and cents per unit: 30.6 -> thirty dollars and sixty cents."""
    d, c = int(abs(x)), int(round((abs(x) - int(abs(x))) * 100))
    return ("minus " if x < 0 else "") + f"{words(d)} dollars" + (f" and {words(c)} cents" if c else "")


def pct(x, places=1):
    return f"{_decimal(x, places)} percent"


def fig(x):
    sign = "-" if x < 0 else ""
    x = abs(x)
    for div, sfx in ((10 ** 9, "B"), (10 ** 6, "M"), (1000, "K")):
        if x >= div:
            v = x / div
            return f"{sign}${v:.{2 if v < 10 else 1 if v < 100 else 0}f}{sfx}"
    return f"{sign}${x:,.0f}"


SIDEBAR_TAIL = {
    "data-sources": "Data Sources",
    "lineage":      "Sources & Lineage (dbt)",
    "ask":          "Ask Cortex",
}


def lineage(narr_extra=""):
    return dict(
        id="90_lineage", page="lineage", actions=[("wait", 1200)],
        narration=(
            "The lineage page shows the path. [[slnc 300]] The native table on the left, "
            "[[slnc 200]] the generated adapter, [[slnc 200]] the canonical silver model, "
            "[[slnc 200]] then the gold mart. " + narr_extra
        ),
        popup=dict(title="Sources & Lineage (dbt)", figure="dbt",
                   body="Spec-generated · native table → staging adapter → canonical silver → gold."),
    )


def ask(button, intro):
    return dict(
        id="91_ask", page="ask",
        actions=[("click_button", button), ("wait_for_css", ".cortex-md", 150000), ("wait", 1500)],
        narration=(
            f"And Ask Cortex. [[slnc 300]] {intro} [[slnc 250]] The answer is generated live from the "
            "gold layer, so the wording changes from run to run."
        ),
        popup=dict(title="Ask Cortex", figure="Cortex",
                   body="Grounded on live gold facts for the current filters; generated live."),
    )


def close(line, title, figure, body):
    return dict(
        id="92_close", page="ask", actions=[("scroll", 1200), ("wait", 800)],
        narration=line + " [[slnc 300]] All of the data in this demo is synthetic.",
        popup=dict(title=title, figure=figure, body=body),
    )
