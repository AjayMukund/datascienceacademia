"""ga_report.py — weekly Google Analytics (GA4) report for datascienceacademia.in.

    E:\\dsa-scratch\\gavenv\\Scripts\\python tools/ga_report.py            # last 7 full days vs the 7 before
    E:\\dsa-scratch\\gavenv\\Scripts\\python tools/ga_report.py --days 28  # any window

Reads (never committed — docs/private is git-ignored):
  docs/private/analytics/ga.json                   {"property_id": "123456789"}  (numeric ID, not G-KK7SGHVKSE)
  and ONE way to sign in:
  docs/private/analytics/ga-oauth-client.json      OAuth "Desktop app" client → first run opens a browser to sign in
                                                   with the GA account (read-only); token saved to ga-token.json
  docs/private/analytics/ga-service-account.json   service-account key with Viewer on the property (GA refused to add
                                                   ours in Dec 2026: "doesn't match a Google Account")

Writes exports/analytics/ga-report-<end date>.html (git-ignored) and prints a short summary.
Venv: python -m venv E:\\dsa-scratch\\gavenv && E:\\dsa-scratch\\gavenv\\Scripts\\pip install google-analytics-data google-auth-oauthlib
"""
from __future__ import annotations

import argparse
import html
import json
from datetime import date, timedelta
from pathlib import Path

from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (DateRange, Dimension, Filter, FilterExpression, Metric, OrderBy,
                                                RunReportRequest)

ROOT = Path(__file__).resolve().parent.parent
PRIV = ROOT / "docs" / "private" / "analytics"
KEY = PRIV / "ga-service-account.json"
OAUTH = PRIV / "ga-oauth-client.json"
TOKEN = PRIV / "ga-token.json"
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]
CONF = PRIV / "ga.json"
OUT = ROOT / "exports" / "analytics"
KEY_EVENTS = {"generate_lead": "Enquiry form sent", "whatsapp_click": "WhatsApp clicks", "phone_click": "Phone taps"}


def client() -> tuple[BetaAnalyticsDataClient, str]:
    if not CONF.exists():
        raise SystemExit(f"Missing {CONF} — it holds the numeric GA4 property ID.")
    pid = str(json.loads(CONF.read_text(encoding="utf-8"))["property_id"]).strip()
    if OAUTH.exists():
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None
        if not creds or not creds.valid:
            from google_auth_oauthlib.flow import InstalledAppFlow
            print("Opening your browser: sign in with the Google account that owns Analytics and allow read-only access.")
            creds = InstalledAppFlow.from_client_secrets_file(str(OAUTH), SCOPES).run_local_server(port=0, open_browser=True)
        TOKEN.write_text(creds.to_json(), encoding="utf-8")
        return BetaAnalyticsDataClient(credentials=creds), f"properties/{pid}"
    if KEY.exists():
        return BetaAnalyticsDataClient.from_service_account_file(str(KEY)), f"properties/{pid}"
    raise SystemExit(f"No sign-in file in {PRIV}: add ga-oauth-client.json (or ga-service-account.json).")


def run(c, prop, ranges, dims=(), mets=(), order=None, limit=0, flt=None):
    req = RunReportRequest(property=prop, date_ranges=ranges, dimensions=[Dimension(name=d) for d in dims],
                           metrics=[Metric(name=m) for m in mets], limit=limit or 0)
    if order:
        req.order_bys = [OrderBy(metric=OrderBy.MetricOrderBy(metric_name=order), desc=True)]
    if flt:
        req.dimension_filter = flt
    r = c.run_report(req)
    rows = []
    for row in r.rows:
        rows.append(([d.value for d in row.dimension_values], [float(m.value or 0) for m in row.metric_values]))
    return rows


def key_event_filter() -> FilterExpression:
    return FilterExpression(filter=Filter(field_name="eventName",
                                          in_list_filter=Filter.InListFilter(values=list(KEY_EVENTS))))


def pct(now: float, before: float) -> str:
    if before == 0:
        return "new" if now else "–"
    d = (now - before) / before * 100
    return f"{'+' if d >= 0 else ''}{d:.0f}%"


def fmt(v: float, kind: str = "n") -> str:
    if kind == "%":
        return f"{v * 100:.0f}%"
    if kind == "s":
        return f"{int(v // 60)}m {int(v % 60):02d}s"
    return f"{v:,.0f}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--open", action="store_true", help="open the report in the default browser when done")
    a = ap.parse_args()
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=a.days - 1)
    p_end, p_start = start - timedelta(days=1), start - timedelta(days=a.days)
    cur = [DateRange(start_date=start.isoformat(), end_date=end.isoformat())]
    both = cur + [DateRange(start_date=p_start.isoformat(), end_date=p_end.isoformat())]
    c, prop = client()

    # totals: this period vs previous (GA adds a dateRange dimension when two ranges are asked for)
    tmet = ["activeUsers", "newUsers", "sessions", "screenPageViews", "engagementRate", "averageSessionDuration"]
    tot = {r[0][0]: r[1] for r in run(c, prop, both, mets=tmet)}
    now_t, prev_t = tot.get("date_range_0", [0] * 6), tot.get("date_range_1", [0] * 6)
    ev = {}
    for d, (cnt,) in run(c, prop, both, ["eventName"], ["eventCount"], flt=key_event_filter()):
        rng = next(v for v in d if v.startswith("date_range_"))
        name = next(v for v in d if not v.startswith("date_range_"))
        ev.setdefault(name, [0, 0])[0 if rng == "date_range_0" else 1] = cnt

    pages = run(c, prop, cur, ["pagePath"], ["screenPageViews", "activeUsers"], "screenPageViews", 15)
    chans = run(c, prop, cur, ["sessionDefaultChannelGroup"], ["sessions"], "sessions", 10)
    srcs = run(c, prop, cur, ["sessionSource"], ["sessions"], "sessions", 10)
    cities = run(c, prop, cur, ["city"], ["activeUsers"], "activeUsers", 10)
    devs = run(c, prop, cur, ["deviceCategory"], ["activeUsers"], "activeUsers", 5)
    lead_pages = run(c, prop, cur, ["eventName", "pagePath"], ["eventCount"], "eventCount", 15, key_event_filter())

    labels = [("Visitors", 0, "n"), ("New visitors", 1, "n"), ("Visits (sessions)", 2, "n"), ("Page views", 3, "n"),
              ("Engaged visits", 4, "%"), ("Avg. visit length", 5, "s")]
    cards = "".join(f'<div class="k"><div class="kl">{l}</div><div class="kv">{fmt(now_t[i], k)}</div>'
                    f'<div class="kd">{pct(now_t[i], prev_t[i])} vs previous {a.days} days</div></div>'
                    for l, i, k in labels)
    cards += "".join(f'<div class="k lead"><div class="kl">{lbl}</div><div class="kv">{fmt(ev.get(n, [0, 0])[0])}</div>'
                     f'<div class="kd">{pct(*ev.get(n, [0, 0]))} vs previous {a.days} days</div></div>'
                     for n, lbl in KEY_EVENTS.items())

    def table(title, head, rows, kinds):
        body = "".join("<tr>" + "".join(f"<td>{html.escape(v) or '(not set)'}</td>" for v in d)
                       + "".join(f'<td class="n">{fmt(v, k)}</td>' for v, k in zip(m, kinds)) + "</tr>" for d, m in rows)
        hd = "".join(f"<th>{h}</th>" for h in head)
        return f"<section><h2>{title}</h2><table><tr>{hd}</tr>{body or '<tr><td>No data</td></tr>'}</table></section>"

    lead_rows = [([KEY_EVENTS.get(d[0], d[0]), d[1]], m) for d, m in lead_pages]
    period = f"{start:%d %b %Y} – {end:%d %b %Y}"
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DSA website report · {period}</title><style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#F6F3EC;color:#10263D;margin:0;padding:28px}}
h1{{margin:0 0 4px;font-size:24px}} .sub{{color:#5b6b7b;margin-bottom:22px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:12px;margin-bottom:26px}}
.k{{background:#fff;border-radius:12px;padding:14px 16px;border:1px solid #e6dfcf}} .k.lead{{border-color:#C9A970}}
.kl{{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:#5b6b7b}} .kv{{font-size:28px;font-weight:700;margin:4px 0}}
.kd{{font-size:12px;color:#3E8C83}} .cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:18px}}
section{{background:#fff;border-radius:12px;padding:14px 18px;border:1px solid #e6dfcf}} h2{{font-size:16px;margin:4px 0 10px}}
table{{width:100%;border-collapse:collapse;font-size:14px}} th{{text-align:left;color:#5b6b7b;font-weight:600;border-bottom:1px solid #e6dfcf;padding:6px 4px}}
td{{padding:6px 4px;border-bottom:1px solid #f1ece1;word-break:break-all}} td.n{{text-align:right;white-space:nowrap}}
</style></head><body><h1>Website report — datascienceacademia.in</h1>
<div class="sub">{period} · compared with {p_start:%d %b} – {p_end:%d %b %Y} · Google Analytics 4</div>
<div class="grid">{cards}</div><div class="cols">
{table("Top pages", ["Page", "Views", "Visitors"], pages, ["n", "n"])}
{table("Enquiries &amp; clicks by page", ["Action", "Page", "Count"], lead_rows, ["n"])}
{table("How visitors found us", ["Channel", "Visits"], chans, ["n"])}
{table("Top sources", ["Source", "Visits"], srcs, ["n"])}
{table("Cities", ["City", "Visitors"], cities, ["n"])}
{table("Devices", ["Device", "Visitors"], devs, ["n"])}
</div></body></html>"""
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"ga-report-{end.isoformat()}.html"
    out.write_text(doc, encoding="utf-8")

    print(f"{period}  (vs {p_start:%d %b} – {p_end:%d %b})")
    for l, i, k in labels:
        print(f"  {l:20s} {fmt(now_t[i], k):>10s}  {pct(now_t[i], prev_t[i])}")
    for n, lbl in KEY_EVENTS.items():
        e = ev.get(n, [0, 0])
        print(f"  {lbl:20s} {fmt(e[0]):>10s}  {pct(*e)}")
    print("  Top pages:", ", ".join(f"{d[0]} ({m[0]:.0f})" for d, m in pages[:5]))
    print(f"Report: {out}")
    if a.open:
        import os
        os.startfile(str(out))


if __name__ == "__main__":
    main()
