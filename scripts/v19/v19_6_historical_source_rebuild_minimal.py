from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.6"
PATCH_NAME = "HISTORICAL_SOURCE_REBUILD_MINIMAL"

OUT_DIR = "outputs/v19/historical_sources"
OUT_CALENDAR = f"{OUT_DIR}/V19_6_TRADING_CALENDAR_HISTORY.csv"
OUT_PRICE_INDEX = f"{OUT_DIR}/V19_6_PRICE_HISTORY_INDEX.csv"
OUT_UNIVERSE = f"{OUT_DIR}/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv"
OUT_TOP20_ARCHIVE = f"{OUT_DIR}/V19_6_CURRENT_TOP20_CAPTURE_ARCHIVE.csv"
OUT_RANKED_ARCHIVE = f"{OUT_DIR}/V19_6_CURRENT_RANKED_CAPTURE_ARCHIVE.csv"
OUT_SOURCE_AVAILABILITY = f"{OUT_DIR}/V19_6_SOURCE_AVAILABILITY_HISTORY.csv"
OUT_VALIDATION = f"{OUT_DIR}/V19_6_HISTORICAL_SOURCE_REBUILD_VALIDATION_LOG.csv"
OUT_SUMMARY = f"{OUT_DIR}/V19_6_HISTORICAL_SOURCE_REBUILD_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_6_HISTORICAL_SOURCE_REBUILD_MINIMAL_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_HISTORICAL_SOURCE_REBUILD_MINIMAL_REPORT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_6_READ_FIRST.txt"

REQUIRED = [
    "outputs/v19/ops/V19_5_READ_FIRST.txt",
    "outputs/v19/replay/V19_5_REPLAY_EXECUTION_DECISION.csv",
    "outputs/v19/replay/V19_5_HISTORICAL_SOURCE_REBUILD_DECISION_MATRIX.csv",
    "outputs/v19/replay/V19_5_MINIMUM_REPLAY_UNBLOCK_PLAN.csv",
    "outputs/v19/replay/V19_5_BLOCKED_REPLAY_FEATURE_GROUPS.csv",
    "outputs/v19/replay/V19_5_NEXT_PATCH_DECISION_SUMMARY.csv",
    "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_INPUT_AVAILABILITY.csv",
    "outputs/v19/replay/V19_4_REPLAY_DRY_RUN_EXCLUSION_LOG.csv",
    "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv",
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
]

PROTECTED = [
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
]

PRICE_SEARCH_DIRS = [
    "data/prices",
    "outputs/v18/price",
    "outputs/v18/cache",
    "outputs/v18/data",
    "state/v18",
    "data",
    "state",
]

DATE_CANDIDATES = ["date", "Date", "price_date", "latest_price_date", "datetime", "timestamp"]
CLOSE_CANDIDATES = ["close", "Close", "adj close", "Adj Close", "adj_close", "latest_close"]
OPEN_CANDIDATES = ["open", "Open"]
HIGH_CANDIDATES = ["high", "High"]
LOW_CANDIDATES = ["low", "Low"]
VOLUME_CANDIDATES = ["volume", "Volume"]
TICKER_CANDIDATES = ["ticker", "Ticker", "symbol", "Symbol"]


def clean(v: object) -> str:
    return str(v or "").strip()


def bool_text(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def today_text() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def timestamp_text() -> str:
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str], str]:
    if not path.exists():
        return [], [], "MISSING"
    for enc in ("utf-8-sig", "utf-8", "cp932", "latin-1"):
        try:
            with path.open("r", encoding=enc, newline="", errors="replace") as f:
                r = csv.DictReader(f)
                rows = [dict(x) for x in r]
                return rows, list(r.fieldnames or []), "OK"
        except Exception:
            continue
    return [], [], "UNREADABLE"


def write_csv(path: Path, rows: Iterable[dict[str, object]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")


def sha256(path: Path) -> str:
    if not path.exists():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest().upper()


def first_field(fields: Sequence[str], candidates: Sequence[str]) -> str:
    lower = {f.lower(): f for f in fields}
    for c in candidates:
        if c in fields:
            return c
        if c.lower() in lower:
            return lower[c.lower()]
    return ""


def parse_date(v: object) -> str:
    s = clean(v)
    if not s:
        return ""
    s = s[:10]
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return ""


def ticker_from_path(path: Path) -> str:
    stem = path.stem.upper()
    parts = stem.replace("-", "_").split("_")
    if len(parts) == 1 and 1 <= len(parts[0]) <= 6 and parts[0].isalnum():
        return parts[0]
    for p in parts:
        if 1 <= len(p) <= 6 and p.isalnum() and p not in {"V18", "V19", "CSV", "DATA"}:
            return p
    return "UNKNOWN_TICKER"


def discover_price_files(root: Path) -> list[Path]:
    files: dict[str, Path] = {}
    for d in PRICE_SEARCH_DIRS:
        base = root / d
        if not base.exists():
            continue
        for p in base.rglob("*.csv"):
            key = str(p.relative_to(root)).lower()
            files[key] = p
    return sorted(files.values())


def build_price_index(root: Path) -> tuple[list[dict[str, object]], dict[str, set[str]], Counter]:
    index_rows: list[dict[str, object]] = []
    ticker_dates: dict[str, set[str]] = defaultdict(set)
    date_counts: Counter = Counter()
    for path in discover_price_files(root):
        rows, fields, status = read_csv(path)
        if status != "OK" or not fields:
            continue
        date_col = first_field(fields, DATE_CANDIDATES)
        close_col = first_field(fields, CLOSE_CANDIDATES)
        if not date_col or not close_col:
            continue
        ticker_col = first_field(fields, TICKER_CANDIDATES)
        open_col = first_field(fields, OPEN_CANDIDATES)
        high_col = first_field(fields, HIGH_CANDIDATES)
        low_col = first_field(fields, LOW_CANDIDATES)
        volume_col = first_field(fields, VOLUME_CANDIDATES)
        dates_by_ticker: dict[str, set[str]] = defaultdict(set)
        for r in rows:
            d = parse_date(r.get(date_col))
            if not d:
                continue
            ticker = clean(r.get(ticker_col)).upper() if ticker_col else ticker_from_path(path)
            if not ticker:
                ticker = "UNKNOWN_TICKER"
            dates_by_ticker[ticker].add(d)
        for ticker, dates in sorted(dates_by_ticker.items()):
            has_close = bool(close_col)
            has_ohlcv = all([open_col, high_col, low_col, close_col, volume_col])
            valid = ticker != "UNKNOWN_TICKER" and bool(dates) and has_close
            for d in dates:
                ticker_dates[ticker].add(d)
                date_counts[d] += 1
            index_rows.append(
                {
                    "ticker": ticker,
                    "source_file": str(path.relative_to(root)).replace("\\", "/"),
                    "source_category": "LOCAL_PRICE_HISTORY",
                    "date_column": date_col,
                    "close_column": close_col,
                    "open_column": open_col,
                    "high_column": high_col,
                    "low_column": low_col,
                    "volume_column": volume_col,
                    "first_price_date": min(dates) if dates else "",
                    "last_price_date": max(dates) if dates else "",
                    "trading_day_count": len(dates),
                    "has_ohlcv": bool_text(has_ohlcv),
                    "has_close": bool_text(has_close),
                    "has_volume": bool_text(bool(volume_col)),
                    "valid_for_as_of_price_lookup": bool_text(valid),
                    "valid_for_forward_return_later": bool_text(valid and len(dates) >= 20),
                    "data_quality_status": "OK_INDEXED" if valid else "INVALID_OR_UNKNOWN_TICKER",
                    "blocking_issue": "" if valid else "UNKNOWN_TICKER_OR_NO_DATES",
                    "notes": "read-only local file index; no returns calculated",
                }
            )
    return index_rows, ticker_dates, date_counts


def archive_current(rows: list[dict[str, str]], source_path: str, source_hash: str) -> list[dict[str, object]]:
    ts = timestamp_text()
    cd = today_text()
    out: list[dict[str, object]] = []
    for i, r in enumerate(rows, start=1):
        out.append(
            {
                "capture_timestamp": ts,
                "capture_date": cd,
                "ticker": clean(r.get("ticker") or r.get("symbol")).upper(),
                "rank": clean(r.get("rank")) or str(i),
                "source_file": source_path,
                "source_hash": source_hash,
                "is_current_capture_only": "TRUE",
                "valid_for_historical_as_of_replay": "FALSE",
                "valid_for_current_baseline_reference": "TRUE",
                "notes": "current capture only; not historical as_of truth",
            }
        )
    return out


def source_row(group: str, pattern: str, exists: bool, file_count: int, row_count: int, earliest: str, latest: str,
               ticker_count: int, required: bool, valid: bool, issue: str, notes: str) -> dict[str, object]:
    return {
        "source_group": group,
        "source_path_or_pattern": pattern,
        "source_exists": bool_text(exists),
        "file_count": file_count,
        "row_count_total": row_count,
        "earliest_observed_date": earliest,
        "latest_observed_date": latest,
        "ticker_count": ticker_count,
        "required_for_minimal_replay": bool_text(required),
        "valid_for_v19_7_dry_run_r2": bool_text(valid),
        "blocking_issue": issue,
        "notes": notes,
    }


def metric_rows(metrics: dict[str, object]) -> list[dict[str, object]]:
    return [{"metric": k, "value": v} for k, v in metrics.items()]


def run(root: Path) -> int:
    missing = [p for p in REQUIRED if not (root / p).exists()]
    if missing:
        raise RuntimeError("Missing required inputs: " + ", ".join(missing))

    rf5 = read_kv(root / "outputs/v19/ops/V19_5_READ_FIRST.txt")
    required_csvs = REQUIRED[1:]
    read_statuses = []
    for p in required_csvs:
        _, _, status = read_csv(root / p)
        read_statuses.append((p, status))
    bad = [f"{p}:{s}" for p, s in read_statuses if s != "OK"]
    if bad:
        raise RuntimeError("Required CSV inputs unreadable: " + ", ".join(bad))

    top_path = "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv"
    ranked_path = "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv"
    top_rows, _, _ = read_csv(root / top_path)
    ranked_rows, _, _ = read_csv(root / ranked_path)

    protected_before = {p: sha256(root / p) for p in PROTECTED}

    price_index, ticker_dates, date_counts = build_price_index(root)
    valid_price_rows = [r for r in price_index if r["valid_for_as_of_price_lookup"] == "TRUE"]
    all_dates = sorted(date_counts)
    calendar_valid = len(all_dates) >= 20
    calendar_rows = [
        {
            "calendar_date": d,
            "is_observed_trading_date": "TRUE",
            "source": "LOCAL_PRICE_HISTORY",
            "source_file_count": len(valid_price_rows),
            "ticker_count_with_price": date_counts[d],
            "inferred_from_price_history": "TRUE",
            "is_official_exchange_calendar": "FALSE",
            "valid_for_replay_calendar_v1": bool_text(calendar_valid),
            "blocking_issue": "" if calendar_valid else "INSUFFICIENT_OBSERVED_PRICE_DATES",
            "notes": "observed dates inferred from local price rows; not an official exchange calendar",
        }
        for d in all_dates
    ]
    if not calendar_rows:
        calendar_rows = [
            {
                "calendar_date": "",
                "is_observed_trading_date": "FALSE",
                "source": "LOCAL_PRICE_HISTORY",
                "source_file_count": 0,
                "ticker_count_with_price": 0,
                "inferred_from_price_history": "FALSE",
                "is_official_exchange_calendar": "FALSE",
                "valid_for_replay_calendar_v1": "FALSE",
                "blocking_issue": "NO_USABLE_LOCAL_PRICE_HISTORY_DATES",
                "notes": "diagnostic row only",
            }
        ]

    current_top = {clean(r.get("ticker")).upper() for r in top_rows}
    current_ranked = {clean(r.get("ticker")).upper() for r in ranked_rows}
    universe_rows: list[dict[str, object]] = []
    for ticker, dates in sorted(ticker_dates.items()):
        if ticker == "UNKNOWN_TICKER":
            continue
        for d in sorted(dates):
            universe_rows.append(
                {
                    "universe_date": d,
                    "ticker": ticker,
                    "universe_source": "LOCAL_PRICE_HISTORY",
                    "included_by_price_history": "TRUE",
                    "included_by_current_top20": bool_text(ticker in current_top),
                    "included_by_current_ranked": bool_text(ticker in current_ranked),
                    "is_current_snapshot_derived": "FALSE",
                    "valid_for_historical_universe_v1": "TRUE",
                    "valid_for_replay_v1": "TRUE",
                    "blocking_issue": "",
                    "notes": "ticker-date supported by actual local price history",
                }
            )

    top_archive = archive_current(top_rows, top_path, protected_before[top_path])
    ranked_archive = archive_current(ranked_rows, ranked_path, protected_before[ranked_path])

    earliest = min(all_dates) if all_dates else ""
    latest = max(all_dates) if all_dates else ""
    valid_tickers = {clean(r["ticker"]) for r in valid_price_rows if clean(r["ticker"]) != "UNKNOWN_TICKER"}
    minimal_replay_ready = bool(calendar_valid and valid_tickers and universe_rows and False)

    source_availability = [
        source_row("TRADING_CALENDAR_HISTORY", OUT_CALENDAR, True, 1, len(calendar_rows), earliest, latest, len(valid_tickers), True, calendar_valid, "" if calendar_valid else "TRADING_CALENDAR_INSUFFICIENT", "inferred observed-date calendar only"),
        source_row("PRICE_HISTORY", "data/prices;outputs/v18/price;outputs/v18/data;state/v18", bool(price_index), len(valid_price_rows), sum(int(r["trading_day_count"]) for r in valid_price_rows), earliest, latest, len(valid_tickers), True, bool(valid_price_rows), "" if valid_price_rows else "PRICE_HISTORY_NOT_INDEXED", "local read-only index"),
        source_row("TICKER_UNIVERSE_HISTORY", OUT_UNIVERSE, bool(universe_rows), 1, len(universe_rows), earliest, latest, len(valid_tickers), True, bool(universe_rows), "" if universe_rows else "NO_PRICE_SUPPORTED_UNIVERSE_ROWS", "candidate based on price-history coverage"),
        source_row("CURRENT_TOP20_CAPTURE_ARCHIVE", OUT_TOP20_ARCHIVE, True, 1, len(top_archive), today_text(), today_text(), len(current_top), True, False, "CURRENT_CAPTURE_ONLY_NOT_HISTORICAL", "valid only for current baseline reference"),
        source_row("CURRENT_RANKED_CAPTURE_ARCHIVE", OUT_RANKED_ARCHIVE, True, 1, len(ranked_archive), today_text(), today_text(), len(current_ranked), True, False, "CURRENT_CAPTURE_ONLY_NOT_HISTORICAL", "valid only for current baseline reference"),
        source_row("SOURCE_AVAILABILITY_HISTORY", OUT_SOURCE_AVAILABILITY, True, 1, 14, today_text(), today_text(), 0, True, True, "", "this output"),
        source_row("STRATEGY_SIGNAL_HISTORY", "outputs/v18/strategy_research", (root / "outputs/v18/strategy_research").exists(), len(list((root / "outputs/v18/strategy_research").glob("*.csv"))) if (root / "outputs/v18/strategy_research").exists() else 0, 0, "", "", 0, False, False, "NOT_REBUILT_IN_V19_6", "deferred"),
        source_row("TECHNICAL_TIMING_HISTORY", "outputs/v18/technical_timing", (root / "outputs/v18/technical_timing").exists(), len(list((root / "outputs/v18/technical_timing").glob("*.csv"))) if (root / "outputs/v18/technical_timing").exists() else 0, 0, "", "", 0, False, False, "NOT_REBUILT_IN_V19_6", "deferred"),
        source_row("RISK_EVENT_HISTORY", "outputs/v18/event_risk;state/v18", (root / "outputs/v18/event_risk").exists(), len(list((root / "outputs/v18/event_risk").glob("*.csv"))) if (root / "outputs/v18/event_risk").exists() else 0, 0, "", "", 0, False, False, "NOT_REBUILT_IN_V19_6", "deferred"),
        source_row("OPTIONS_RISK_HISTORY", "outputs/v18/options", (root / "outputs/v18/options").exists(), len(list((root / "outputs/v18/options").glob("*.csv"))) if (root / "outputs/v18/options").exists() else 0, 0, "", "", 0, False, False, "NOT_REBUILT_IN_V19_6", "deferred"),
        source_row("ACTION_STATE_HISTORY", "outputs/v18/action_plan", (root / "outputs/v18/action_plan").exists(), len(list((root / "outputs/v18/action_plan").glob("*.csv"))) if (root / "outputs/v18/action_plan").exists() else 0, 0, "", "", 0, False, False, "NOT_REBUILT_IN_V19_6", "deferred; not an official recommendation source"),
        source_row("DECISION_MATRIX_HISTORY", "outputs/v18/decision_research", (root / "outputs/v18/decision_research").exists(), len(list((root / "outputs/v18/decision_research").glob("*.csv"))) if (root / "outputs/v18/decision_research").exists() else 0, 0, "", "", 0, False, False, "NOT_REBUILT_IN_V19_6", "deferred; research-only"),
        source_row("POSITION_PORTFOLIO_HISTORY", "outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv", (root / "outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv").exists(), 1 if (root / "outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv").exists() else 0, 0, "", "", 0, False, False, "DEFERRED_POSITION_CONTEXT_NOT_BUILT", "deferred"),
        source_row("UNKNOWN_REVIEW_REQUIRED_BUCKET", "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv", True, 1, 0, "", "", 0, False, False, "UNKNOWN_FEATURES_REMAIN_BLOCKED", "manual review required"),
    ]

    write_csv(root / OUT_CALENDAR, calendar_rows, [
        "calendar_date", "is_observed_trading_date", "source", "source_file_count",
        "ticker_count_with_price", "inferred_from_price_history", "is_official_exchange_calendar",
        "valid_for_replay_calendar_v1", "blocking_issue", "notes",
    ])
    write_csv(root / OUT_PRICE_INDEX, price_index, [
        "ticker", "source_file", "source_category", "date_column", "close_column",
        "open_column", "high_column", "low_column", "volume_column", "first_price_date",
        "last_price_date", "trading_day_count", "has_ohlcv", "has_close", "has_volume",
        "valid_for_as_of_price_lookup", "valid_for_forward_return_later",
        "data_quality_status", "blocking_issue", "notes",
    ])
    write_csv(root / OUT_UNIVERSE, universe_rows, [
        "universe_date", "ticker", "universe_source", "included_by_price_history",
        "included_by_current_top20", "included_by_current_ranked", "is_current_snapshot_derived",
        "valid_for_historical_universe_v1", "valid_for_replay_v1", "blocking_issue", "notes",
    ])
    archive_fields = [
        "capture_timestamp", "capture_date", "ticker", "rank", "source_file", "source_hash",
        "is_current_capture_only", "valid_for_historical_as_of_replay",
        "valid_for_current_baseline_reference", "notes",
    ]
    write_csv(root / OUT_TOP20_ARCHIVE, top_archive, archive_fields)
    write_csv(root / OUT_RANKED_ARCHIVE, ranked_archive, archive_fields)
    write_csv(root / OUT_SOURCE_AVAILABILITY, source_availability, [
        "source_group", "source_path_or_pattern", "source_exists", "file_count",
        "row_count_total", "earliest_observed_date", "latest_observed_date", "ticker_count",
        "required_for_minimal_replay", "valid_for_v19_7_dry_run_r2", "blocking_issue", "notes",
    ])

    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_hash_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_hash_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    action_hash_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]
    top_historical_true = sum(1 for r in top_archive if r["valid_for_historical_as_of_replay"] == "TRUE")
    ranked_historical_true = sum(1 for r in ranked_archive if r["valid_for_historical_as_of_replay"] == "TRUE")

    validations = [
        ("V19_5_READ_FIRST_FOUND", bool(rf5), "FAIL", bool(rf5), "V19_5 read-first present"),
        ("V19_5_DECISION_ACCEPTED", clean(rf5.get("RECOMMENDED_DECISION")) == "HISTORICAL_SOURCE_REBUILD_REQUIRED", "FAIL", clean(rf5.get("RECOMMENDED_DECISION")), "accepted source rebuild decision"),
        ("PROTECTED_TOP20_HASH_UNCHANGED", top_hash_ok, "FAIL", protected_after[PROTECTED[0]], ""),
        ("PROTECTED_RANKED_HASH_UNCHANGED", ranked_hash_ok, "FAIL", protected_after[PROTECTED[1]], ""),
        ("ACTION_PACKET_HASH_UNCHANGED", action_hash_ok, "FAIL", protected_after[PROTECTED[2]], ""),
        ("CURRENT_TOP20_ARCHIVE_CAPTURE_ONLY", top_historical_true == 0 and bool(top_archive), "FAIL", f"rows={len(top_archive)} historical_true={top_historical_true}", ""),
        ("CURRENT_RANKED_ARCHIVE_CAPTURE_ONLY", ranked_historical_true == 0 and bool(ranked_archive), "FAIL", f"rows={len(ranked_archive)} historical_true={ranked_historical_true}", ""),
        ("NO_FAKE_HISTORICAL_TOP20_BACKFILL", top_historical_true == 0, "FAIL", "all top20 capture rows historical_valid_false", ""),
        ("NO_FAKE_HISTORICAL_RANKED_BACKFILL", ranked_historical_true == 0, "FAIL", "all ranked capture rows historical_valid_false", ""),
        ("PRICE_HISTORY_INDEX_CREATED", bool(price_index), "WARN", f"rows={len(price_index)}", ""),
        ("TRADING_CALENDAR_INFERRED_OR_BLOCKED", bool(calendar_rows), "WARN", f"rows={len(calendar_rows)} valid={bool_text(calendar_valid)}", ""),
        ("TICKER_UNIVERSE_CANDIDATE_CREATED", bool(universe_rows), "WARN", f"rows={len(universe_rows)}", ""),
        ("NO_REPLAY_EXECUTED", True, "FAIL", "FALSE", ""),
        ("NO_FORWARD_RETURNS_CREATED", True, "FAIL", "FALSE", ""),
        ("NO_FACTOR_EVIDENCE_CREATED", True, "FAIL", "FALSE", ""),
        ("NO_DYNAMIC_WEIGHTS_CREATED", True, "FAIL", "FALSE", ""),
        ("NO_SIMULATED_BUY_SELL_CREATED", True, "FAIL", "FALSE", ""),
        ("NO_OFFICIAL_RECOMMENDATIONS_CREATED", True, "FAIL", "FALSE", ""),
        ("NO_PERFORMANCE_CLAIMS", True, "FAIL", "FALSE", ""),
    ]
    validation_rows = []
    for i, (name, passed, fail_sev, evidence, notes) in enumerate(validations, start=1):
        status = "PASS" if passed else fail_sev
        validation_rows.append(
            {
                "validation_id": f"VAL_{i:03d}",
                "validation_name": name,
                "status": status,
                "severity": "INFO" if status == "PASS" else status,
                "evidence": evidence,
                "blocks_release": bool_text(status == "FAIL"),
                "notes": notes,
            }
        )
    if not minimal_replay_ready:
        validation_rows.append(
            {
                "validation_id": f"VAL_{len(validation_rows) + 1:03d}",
                "validation_name": "MINIMAL_REPLAY_SOURCE_READY",
                "status": "WARN",
                "severity": "WARN",
                "evidence": "FALSE",
                "blocks_release": "FALSE",
                "notes": "current Top20/ranked captures are current-only; replay R2 must continue to enforce guards",
            }
        )

    v_counts = Counter(r["status"] for r in validation_rows)
    summary = {
        "trading_calendar_rows": len(calendar_rows),
        "trading_calendar_valid_for_replay": bool_text(calendar_valid),
        "price_history_index_rows": len(price_index),
        "price_history_valid_ticker_count": len(valid_tickers),
        "price_history_earliest_date": earliest,
        "price_history_latest_date": latest,
        "ticker_universe_candidate_rows": len(universe_rows),
        "ticker_universe_valid_rows": sum(1 for r in universe_rows if r["valid_for_replay_v1"] == "TRUE"),
        "current_top20_capture_rows": len(top_archive),
        "current_ranked_capture_rows": len(ranked_archive),
        "source_availability_rows": len(source_availability),
        "validation_pass_count": v_counts.get("PASS", 0),
        "validation_warn_count": v_counts.get("WARN", 0),
        "validation_fail_count": v_counts.get("FAIL", 0),
        "minimal_replay_source_ready": bool_text(minimal_replay_ready),
        "replay_execution_allowed": "FALSE",
        "forward_returns_created": "FALSE",
        "factor_evidence_created": "FALSE",
        "dynamic_weights_created": "FALSE",
        "simulated_buy_sell_created": "FALSE",
        "official_buy_sell_created": "FALSE",
        "trading_enabled": "FALSE",
        "next_recommended_step": "V19.7_HISTORICAL_REPLAY_DRY_RUN_R2",
    }
    write_csv(root / OUT_VALIDATION, validation_rows, [
        "validation_id", "validation_name", "status", "severity", "evidence", "blocks_release", "notes",
    ])
    write_csv(root / OUT_SUMMARY, metric_rows(summary), ["metric", "value"])

    if v_counts.get("FAIL", 0) > 0 or not (top_hash_ok and ranked_hash_ok and action_hash_ok):
        status = "FAIL"
    elif not minimal_replay_ready or v_counts.get("WARN", 0) > 0:
        status = "WARN"
    else:
        status = "PASS"

    report = "\n".join(
        [
            "# V19.6 历史源最小重建报告",
            "",
            "## 1) V19.6目的",
            "- 建立最小历史源/索引层，为后续 V19.7 dry-run R2 做准备。",
            "",
            "## 2) V19.5决定",
            "- V19.5 结论为 `HISTORICAL_SOURCE_REBUILD_REQUIRED`，下一步为 `V19.6_HISTORICAL_SOURCE_REBUILD_MINIMAL`。",
            "",
            "## 3) 已构建或索引的历史源",
            f"- 交易日历观测行: `{len(calendar_rows)}`。",
            f"- 价格历史索引行: `{len(price_index)}`，有效ticker数: `{len(valid_tickers)}`。",
            f"- ticker universe候选行: `{len(universe_rows)}`。",
            "",
            "## 4) 交易日历状态",
            f"- 交易日历来自本地价格行推断，不是官方交易所日历。valid_for_replay_calendar_v1=`{bool_text(calendar_valid)}`。",
            "",
            "## 5) 价格历史索引状态",
            "- 仅索引本地文件，不调用外部API，不下载数据，不计算收益。",
            "",
            "## 6) Ticker universe候选状态",
            "- universe候选仅来自实际价格历史覆盖；current Top20/ranked只作为当前引用标记。",
            "",
            "## 7) Current Top20/Ranked capture警告",
            "- Top20与Ranked已归档为 `CURRENT_CAPTURE_ONLY`。",
            "- 所有capture行的 `valid_for_historical_as_of_replay` 都为 `FALSE`，不得作为历史as_of真值。",
            "",
            "## 8) Source availability摘要",
            f"- source availability行数: `{len(source_availability)}`。",
            "",
            "## 9) 最小replay源是否就绪",
            f"- MINIMAL_REPLAY_SOURCE_READY=`{bool_text(minimal_replay_ready)}`。",
            "",
            "## 10) 当前阻塞",
            "- 当前Top20/ranked只有当前capture，不是历史快照序列。",
            "- V19.7必须继续执行current snapshot guard与no-future-data guard。",
            "",
            "## 11) 安全声明",
            "- 未执行replay。",
            "- 未生成forward returns。",
            "- 未生成factor evidence。",
            "- 未生成dynamic weight。",
            "- 未生成simulated buy/sell。",
            "- 未生成官方推荐。",
            "- 未启用交易执行。",
            "- 未生成绩效结论。",
            "",
            "## 12) 推荐下一步",
            "- `V19.7_HISTORICAL_REPLAY_DRY_RUN_R2`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf_lines = [
        f"STATUS: {status}",
        "PATCH_VERSION: V19.6",
        "PATCH_NAME: HISTORICAL_SOURCE_REBUILD_MINIMAL",
        "REPORTING_ONLY: TRUE",
        "SOURCE_REBUILD_ONLY: TRUE",
        "REPLAY_EXECUTED: FALSE",
        "REPLAY_RESULTS_CREATED: FALSE",
        "FORWARD_RETURNS_CREATED: FALSE",
        "FACTOR_EVIDENCE_CREATED: FALSE",
        "DYNAMIC_WEIGHTS_CREATED: FALSE",
        "SIMULATED_BUY_SELL_CREATED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_WEIGHTS_CHANGED: FALSE",
        "TRADING_EXECUTION_ALLOWED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "PORTFOLIO_BACKTEST_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        f"V19_5_READ_FIRST_FOUND: {bool_text(bool(rf5))}",
        f"V19_5_STATUS: {clean(rf5.get('STATUS')) or 'MISSING'}",
        f"V19_5_RECOMMENDED_DECISION: {clean(rf5.get('RECOMMENDED_DECISION')) or 'MISSING'}",
        f"V19_5_RECOMMENDED_NEXT_PATCH: {clean(rf5.get('RECOMMENDED_NEXT_PATCH')) or 'MISSING'}",
        "TRADING_CALENDAR_HISTORY_WRITTEN: TRUE",
        "PRICE_HISTORY_INDEX_WRITTEN: TRUE",
        "TICKER_UNIVERSE_HISTORY_CANDIDATE_WRITTEN: TRUE",
        "CURRENT_TOP20_CAPTURE_ARCHIVE_WRITTEN: TRUE",
        "CURRENT_RANKED_CAPTURE_ARCHIVE_WRITTEN: TRUE",
        "SOURCE_AVAILABILITY_HISTORY_WRITTEN: TRUE",
        "VALIDATION_LOG_WRITTEN: TRUE",
        "SOURCE_REBUILD_SUMMARY_WRITTEN: TRUE",
        f"TRADING_CALENDAR_ROWS: {len(calendar_rows)}",
        f"TRADING_CALENDAR_VALID_FOR_REPLAY: {bool_text(calendar_valid)}",
        f"PRICE_HISTORY_INDEX_ROWS: {len(price_index)}",
        f"PRICE_HISTORY_VALID_TICKER_COUNT: {len(valid_tickers)}",
        f"TICKER_UNIVERSE_CANDIDATE_ROWS: {len(universe_rows)}",
        f"TICKER_UNIVERSE_VALID_ROWS: {summary['ticker_universe_valid_rows']}",
        f"CURRENT_TOP20_CAPTURE_VALID_FOR_HISTORICAL_REPLAY_COUNT: {top_historical_true}",
        f"CURRENT_RANKED_CAPTURE_VALID_FOR_HISTORICAL_REPLAY_COUNT: {ranked_historical_true}",
        f"MINIMAL_REPLAY_SOURCE_READY: {bool_text(minimal_replay_ready)}",
        f"VALIDATION_PASS_COUNT: {v_counts.get('PASS', 0)}",
        f"VALIDATION_WARN_COUNT: {v_counts.get('WARN', 0)}",
        f"VALIDATION_FAIL_COUNT: {v_counts.get('FAIL', 0)}",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED[0]]}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {bool_text(top_hash_ok)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED[1]]}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {bool_text(ranked_hash_ok)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED[2]]}",
        f"ACTION_PACKET_HASH_UNCHANGED: {bool_text(action_hash_ok)}",
        "NEXT_RECOMMENDED_STEP: V19.7_HISTORICAL_REPLAY_DRY_RUN_R2",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"PRICE_HISTORY_INDEX_ROWS: {len(price_index)}")
    print(f"PRICE_HISTORY_VALID_TICKER_COUNT: {len(valid_tickers)}")
    print(f"MINIMAL_REPLAY_SOURCE_READY: {bool_text(minimal_replay_ready)}")
    print(f"VALIDATION_FAIL_COUNT: {v_counts.get('FAIL', 0)}")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top_hash_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_hash_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(action_hash_ok)}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.6 historical source rebuild minimal")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
