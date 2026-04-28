"""
Report generator — produces an HTML report and a matching CSV data export.
"""

from __future__ import annotations

import csv
import logging
import os
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Tuple

from media_monitor.gatherers import Article
from media_monitor.config import Config

logger = logging.getLogger(__name__)

# ── HTML template ─────────────────────────────────────────────────────────────

_HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{org} — Media Monitoring Report</title>
<style>
  :root {{
    --gold:   #C8A951;
    --green:  #006B3F;
    --red:    #CC0000;
    --grey:   #F5F5F5;
    --border: #DDD;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #222; background: #fff; }}
  header {{
    background: var(--green); color: #fff; padding: 28px 40px;
    border-bottom: 6px solid var(--gold);
  }}
  header h1 {{ font-size: 1.6rem; margin-bottom: 4px; }}
  header p  {{ font-size: 0.9rem; opacity: 0.85; }}
  .container {{ max-width: 1100px; margin: 0 auto; padding: 32px 24px; }}
  h2 {{ font-size: 1.2rem; color: var(--green); border-bottom: 2px solid var(--gold);
        padding-bottom: 6px; margin: 32px 0 16px; }}
  /* KPI cards */
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px,1fr));
               gap: 16px; margin-bottom: 8px; }}
  .kpi {{ background: var(--grey); border-radius: 8px; padding: 20px; text-align: center;
          border-top: 4px solid var(--gold); }}
  .kpi .value {{ font-size: 2rem; font-weight: 700; color: var(--green); }}
  .kpi .label {{ font-size: 0.78rem; color: #555; margin-top: 4px; text-transform: uppercase; }}
  /* Sentiment bar */
  .sent-bar-wrap {{ display: flex; height: 28px; border-radius: 6px;
                    overflow: hidden; margin-bottom: 8px; }}
  .sent-pos {{ background: #2ECC71; }}
  .sent-neu {{ background: #BDC3C7; }}
  .sent-neg {{ background: var(--red); }}
  .sent-legend {{ display: flex; gap: 20px; font-size: 0.82rem; margin-bottom: 4px; }}
  .sent-legend span::before {{ content: "■ "; }}
  .sent-legend .pos::before {{ color: #2ECC71; }}
  .sent-legend .neu::before {{ color: #BDC3C7; }}
  .sent-legend .neg::before {{ color: var(--red); }}
  /* Top sources */
  .bar-chart {{ margin-bottom: 8px; }}
  .bar-row {{ display: flex; align-items: center; margin-bottom: 6px; font-size: 0.85rem; }}
  .bar-label {{ width: 200px; flex-shrink: 0; white-space: nowrap;
                overflow: hidden; text-overflow: ellipsis; }}
  .bar-fill {{ height: 18px; background: var(--green); border-radius: 3px;
               min-width: 4px; transition: width .3s; margin: 0 8px; }}
  .bar-count {{ color: #555; }}
  /* Article table */
  table {{ width: 100%; border-collapse: collapse; font-size: 0.83rem; }}
  th {{ background: var(--green); color: #fff; padding: 10px 12px; text-align: left; }}
  tr:nth-child(even) {{ background: var(--grey); }}
  td {{ padding: 9px 12px; border-bottom: 1px solid var(--border); vertical-align: top; }}
  td a {{ color: var(--green); text-decoration: none; }}
  td a:hover {{ text-decoration: underline; }}
  .badge {{
    display: inline-block; padding: 2px 8px; border-radius: 12px;
    font-size: 0.75rem; font-weight: 600; text-transform: capitalize;
  }}
  .badge.positive {{ background: #D5F5E3; color: #1E8449; }}
  .badge.neutral  {{ background: #EAECEE; color: #555; }}
  .badge.negative {{ background: #FADBD8; color: #922B21; }}
  footer {{ text-align: center; font-size: 0.78rem; color: #999;
            padding: 32px 0 16px; border-top: 1px solid var(--border); margin-top: 40px; }}
</style>
</head>
<body>
<header>
  <h1>{org} — Media Monitoring Report</h1>
  <p>Period: {period_start} to {period_end} &nbsp;|&nbsp; Generated: {generated_at}</p>
</header>
<div class="container">

  <h2>Executive Summary</h2>
  <div class="kpi-grid">
    <div class="kpi"><div class="value">{total}</div><div class="label">Total Mentions</div></div>
    <div class="kpi"><div class="value">{news_count}</div><div class="label">News Articles</div></div>
    <div class="kpi"><div class="value">{twitter_count}</div><div class="label">Social Media Posts</div></div>
    <div class="kpi"><div class="value">{pos_pct}%</div><div class="label">Positive Sentiment</div></div>
    <div class="kpi"><div class="value">{neg_pct}%</div><div class="label">Negative Sentiment</div></div>
    <div class="kpi"><div class="value">{avg_score:+.2f}</div><div class="label">Avg. Sentiment Score</div></div>
  </div>

  <h2>Sentiment Overview</h2>
  <div class="sent-legend">
    <span class="pos">Positive ({pos_count})</span>
    <span class="neu">Neutral ({neu_count})</span>
    <span class="neg">Negative ({neg_count})</span>
  </div>
  <div class="sent-bar-wrap">
    <div class="sent-pos" style="width:{pos_pct}%"></div>
    <div class="sent-neu" style="width:{neu_pct}%"></div>
    <div class="sent-neg" style="width:{neg_pct}%"></div>
  </div>

  <h2>Top Sources by Mention Volume</h2>
  <div class="bar-chart">
{source_bars}
  </div>

  <h2>Daily Mention Trend</h2>
  <div class="bar-chart">
{trend_bars}
  </div>

  <h2>All Articles & Mentions</h2>
  <table>
    <thead>
      <tr>
        <th>Date</th>
        <th>Channel</th>
        <th>Source / Author</th>
        <th>Title / Post</th>
        <th>Sentiment</th>
        <th>Score</th>
      </tr>
    </thead>
    <tbody>
{table_rows}
    </tbody>
  </table>

</div>
<footer>
  Automatically generated by the GNCC Media Monitor &nbsp;|&nbsp; {generated_at}
</footer>
</body>
</html>
"""


# ── Helpers ───────────────────────────────────────────────────────────────────

def _pct(part: int, total: int) -> int:
    return round(part / total * 100) if total else 0


def _source_bars(sources: List[Tuple[str, int]], max_count: int) -> str:
    rows = []
    for src, cnt in sources[:15]:
        width = round(cnt / max_count * 400) if max_count else 0
        rows.append(
            f'    <div class="bar-row">'
            f'<span class="bar-label">{src}</span>'
            f'<div class="bar-fill" style="width:{width}px"></div>'
            f'<span class="bar-count">{cnt}</span></div>'
        )
    return "\n".join(rows)


def _trend_bars(daily: dict, max_count: int) -> str:
    rows = []
    for day in sorted(daily):
        cnt = daily[day]
        width = round(cnt / max_count * 400) if max_count else 0
        rows.append(
            f'    <div class="bar-row">'
            f'<span class="bar-label">{day}</span>'
            f'<div class="bar-fill" style="width:{width}px"></div>'
            f'<span class="bar-count">{cnt}</span></div>'
        )
    return "\n".join(rows)


def _table_rows(articles: List[Article]) -> str:
    rows = []
    for a in sorted(articles, key=lambda x: x.published_at, reverse=True):
        date_str = a.published_at.strftime("%Y-%m-%d %H:%M")
        title_cell = (
            f'<a href="{a.url}" target="_blank" rel="noopener">'
            f'{a.title[:120]}{"…" if len(a.title) > 120 else ""}</a>'
            if a.url else a.title[:120]
        )
        rows.append(
            f"      <tr>"
            f"<td>{date_str}</td>"
            f"<td>{a.channel.title()}</td>"
            f"<td>{a.author or a.source}</td>"
            f"<td>{title_cell}</td>"
            f'<td><span class="badge {a.sentiment_label}">{a.sentiment_label}</span></td>'
            f"<td>{a.sentiment_score:+.3f}</td>"
            f"</tr>"
        )
    return "\n".join(rows)


# ── Public API ────────────────────────────────────────────────────────────────

class ReportGenerator:
    def __init__(self, config: Config):
        self.config = config
        Path(config.output_dir).mkdir(parents=True, exist_ok=True)

    def _filename(self, period_end: datetime, ext: str) -> Path:
        stamp = period_end.strftime("%Y%m%d")
        freq  = self.config.report_frequency
        return Path(self.config.output_dir) / f"gncc_media_report_{freq}_{stamp}.{ext}"

    def generate(
        self,
        articles: List[Article],
        period_start: datetime,
        period_end: datetime,
    ) -> Tuple[Path, Path]:
        """Write HTML and CSV reports; return their paths."""
        total   = len(articles)
        news    = [a for a in articles if a.channel == "news"]
        tweets  = [a for a in articles if a.channel == "twitter"]
        pos     = [a for a in articles if a.sentiment_label == "positive"]
        neu     = [a for a in articles if a.sentiment_label == "neutral"]
        neg     = [a for a in articles if a.sentiment_label == "negative"]
        avg_score = (sum(a.sentiment_score for a in articles) / total) if total else 0.0

        source_counter = Counter(a.source for a in articles)
        top_sources    = source_counter.most_common(15)
        max_src        = top_sources[0][1] if top_sources else 1

        daily: defaultdict = defaultdict(int)
        for a in articles:
            daily[a.published_at.strftime("%Y-%m-%d")] += 1
        max_day = max(daily.values(), default=1)

        now_str   = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        html_body = _HTML_TEMPLATE.format(
            org           = self.config.organization_name,
            period_start  = period_start.strftime("%d %b %Y"),
            period_end    = period_end.strftime("%d %b %Y"),
            generated_at  = now_str,
            total         = total,
            news_count    = len(news),
            twitter_count = len(tweets),
            pos_count     = len(pos),
            neu_count     = len(neu),
            neg_count     = len(neg),
            pos_pct       = _pct(len(pos), total),
            neu_pct       = _pct(len(neu), total),
            neg_pct       = _pct(len(neg), total),
            avg_score     = avg_score,
            source_bars   = _source_bars(top_sources, max_src),
            trend_bars    = _trend_bars(daily, max_day),
            table_rows    = _table_rows(articles),
        )

        html_path = self._filename(period_end, "html")
        html_path.write_text(html_body, encoding="utf-8")
        logger.info("HTML report written: %s", html_path)

        csv_path = self._filename(period_end, "csv")
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(
                fh,
                fieldnames=[
                    "published_at", "channel", "source", "author",
                    "title", "description", "url",
                    "sentiment_label", "sentiment_score",
                ],
            )
            writer.writeheader()
            for a in sorted(articles, key=lambda x: x.published_at, reverse=True):
                writer.writerow(
                    {
                        "published_at":    a.published_at.isoformat(),
                        "channel":         a.channel,
                        "source":          a.source,
                        "author":          a.author or "",
                        "title":           a.title,
                        "description":     a.description,
                        "url":             a.url,
                        "sentiment_label": a.sentiment_label,
                        "sentiment_score": a.sentiment_score,
                    }
                )
        logger.info("CSV export written: %s", csv_path)

        return html_path, csv_path
