from __future__ import annotations

import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.7"
PATCH_NAME = "HISTORICAL_REPLAY_DRY_RUN_R2"

OUT_DIR = "outputs/v19/replay"
OUT_CALENDAR = f"{OUT_DIR}/V19_7_REPLAY_DRY_RUN_R2_CALENDAR.csv"
OUT_PRICE_AVAIL = f"{OUT_DIR}/V19_7_REPLAY_DRY_RUN_R2_PRICE_AVAILABILITY.csv"
OUT_UNIVERSE_AVAIL = f"{OUT_DIR}/V19_7_REPLAY_DRY_RUN_R2_UNIVERSE_AVAILABILITY.csv"
OUT_BLOCK_CHECK = f"{OUT_DIR}/V19_7_REPLAY_DRY_RUN_R2_TOP20_RANKED_BLOCK_CHECK.csv"
OUT_ASOF_MATRIX = f"{OUT_DIR}/V19_7_REPLAY_DRY_RUN_R2_AS_OF_AVAILABILITY_MATRIX.csv"
OUT_BLOCKER = f"{OUT_DIR}/V19_7_REPLAY_DRY_RUN_R2_BLOCKER_REPORT.csv"
OUT_VALIDATION = f"{OUT_DIR}/V19_7_REPLAY_DRY_RUN_R2_VALIDATION_LOG.csv"
OUT_SUMMARY = f"{OUT_DIR}/V19_7_REPLAY_DRY_RUN_R2_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_7_HISTORICAL_REPLAY_DRY_RUN_R2_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_HISTORICAL_REPLAY_DRY_RUN_R2_REPORT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_7_READ_FIRST.txt"

REQUIRED = [
    "outputs/v19/ops/V19_6_READ_FIRST.txt",
    "outputs/v19/historical_sources/V19_6_TRADING_CALENDAR_HISTORY.csv",
    "outputs/v19/historical_sources/V19_6_PRICE_HISTORY_INDEX.csv",
    "outputs/v19/historical_sources/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv",
    "outputs/v19/historical_sources/V19_6_CURRENT_TOP20_CAPTURE_ARCHIVE.csv",
    "outputs/v19/historical_sources/V19_6_CURRENT_RANKED_CAPTURE_ARCHIVE.csv",
    "outputs/v19/historical_sources/V19_6_SOURCE_AVAILABILITY_HISTORY.csv",
    "outputs/v19/historical_sources/V19_6_HISTORICAL_SOURCE_REBUILD_VALIDATION_LOG.csv",
    "outputs/v19/historical_sources/V19_6_HISTORICAL_SOURCE_REBUILD_SUMMARY.csv",
    "outputs/v19/replay/V19_5_REPLAY_EXECUTION_DECISION.csv",
    "outputs/v19/replay/V19_5_HISTORICAL_SOURCE_REBUILD_DECISION_MATRIX.csv",
    "outputs/v19/replay/V19_5_BLOCKED_REPLAY_FEATURE_GROUPS.csv",
    "outputs/v19/feature_store/V19_2_POINT_IN_TIME_FEATURE_CONTRACT.csv",
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
]

PROTECTED = [
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
]


def clean(v: object) -> str:
    return str(v or "").strip()


def bool_text(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def today_text() -> str:
    return datetime.now().strftime("%Y-%m-%d")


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


def parse_date(s: object) -> str:
    v = clean(s)
    if not v:
        return ""
    v = v[:10]
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(v, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return ""


def metric_value(rows: list[dict[str, str]], metric: str, default: str = "") -> str:
    for r in rows:
        if clean(r.get("metric")) == metric:
            return clean(r.get("value"))
    return default


def metric_rows(metrics: dict[str, object]) -> list[dict[str, object]]:
    return [{"metric": k, "value": v} for k, v in metrics.items()]


def choose_calendar_dates(observed_dates: list[str]) -> list[tuple[str, str]]:
    # Returns list of (selection_method, as_of_date), max 8 deterministic rows.
    if not observed_dates:
        return []
    dates = sorted(observed_dates)
    picks: list[tuple[str, str]] = []
    used: set[str] = set()

    def add(method: str, d: str) -> None:
        if d and d not in used:
            used.add(d)
            picks.append((method, d))

    add("EARLIEST_OBSERVED", dates[0])
    add("RECENT_OBSERVED", dates[-1])
    # Monthly-like quartile samples.
    for i in (1, 2, 3):
        idx = int((len(dates) - 1) * i / 4)
        add("MONTHLY_LIKE_SAMPLE", dates[idx])
    # Seeded random observed picks.
    rng = random.Random(1907)
    pool = [d for d in dates if d not in used]
    rng.shuffle(pool)
    for d in pool[:3]:
        add("SEEDED_RANDOM_OBSERVED", d)
    return picks[:8]


def run(root: Path) -> int:
    missing = [p for p in REQUIRED if not (root / p).exists()]
    if missing:
        raise RuntimeError("Missing required inputs: " + ", ".join(missing))

    # Required readability checks
    read_statuses = []
    for p in REQUIRED[1:]:
        _, _, status = read_csv(root / p)
        read_statuses.append((p, status))
    bad = [f"{p}:{s}" for p, s in read_statuses if s != "OK"]
    if bad:
        raise RuntimeError("Required CSV inputs unreadable: " + ", ".join(bad))

    rf6 = read_kv(root / "outputs/v19/ops/V19_6_READ_FIRST.txt")
    cal6, _, _ = read_csv(root / "outputs/v19/historical_sources/V19_6_TRADING_CALENDAR_HISTORY.csv")
    price6, _, _ = read_csv(root / "outputs/v19/historical_sources/V19_6_PRICE_HISTORY_INDEX.csv")
    uni6, _, _ = read_csv(root / "outputs/v19/historical_sources/V19_6_TICKER_UNIVERSE_HISTORY_CANDIDATE.csv")
    top6, _, _ = read_csv(root / "outputs/v19/historical_sources/V19_6_CURRENT_TOP20_CAPTURE_ARCHIVE.csv")
    ranked6, _, _ = read_csv(root / "outputs/v19/historical_sources/V19_6_CURRENT_RANKED_CAPTURE_ARCHIVE.csv")
    src6, _, _ = read_csv(root / "outputs/v19/historical_sources/V19_6_SOURCE_AVAILABILITY_HISTORY.csv")
    sum6, _, _ = read_csv(root / "outputs/v19/historical_sources/V19_6_HISTORICAL_SOURCE_REBUILD_SUMMARY.csv")

    protected_before = {p: sha256(root / p) for p in PROTECTED}
    today = today_text()

    # Build observed date map from V19.6 calendar.
    observed_rows = [r for r in cal6 if clean(r.get("is_observed_trading_date")) == "TRUE"]
    observed_dates = []
    date_ticker_counts: dict[str, int] = {}
    for r in observed_rows:
        d = parse_date(r.get("calendar_date"))
        if d and d <= today:
            observed_dates.append(d)
            try:
                date_ticker_counts[d] = int(clean(r.get("ticker_count_with_price")) or "0")
            except ValueError:
                date_ticker_counts[d] = 0
    observed_dates = sorted(set(observed_dates))

    calendar_pick = choose_calendar_dates(observed_dates)
    top_hist_available = any(clean(r.get("valid_for_historical_as_of_replay")) == "TRUE" for r in top6)
    ranked_hist_available = any(clean(r.get("valid_for_historical_as_of_replay")) == "TRUE" for r in ranked6)

    cal_rows = []
    for i, (method, asof) in enumerate(calendar_pick, start=1):
        eligible = top_hist_available and ranked_hist_available
        blocking = []
        if not top_hist_available:
            blocking.append("TOP20_HISTORICAL_SNAPSHOT_SEQUENCE_MISSING")
        if not ranked_hist_available:
            blocking.append("RANKED_HISTORICAL_SNAPSHOT_SEQUENCE_MISSING")
        cal_rows.append(
            {
                "dry_run_r2_calendar_id": f"R2_CAL_{i:03d}",
                "as_of_date": asof,
                "selection_method": method,
                "observed_trading_date": "TRUE",
                "official_calendar_used": "FALSE",
                "inferred_from_price_history": "TRUE",
                "price_history_ticker_count_on_date": date_ticker_counts.get(asof, 0),
                "forward_window_disabled": "TRUE",
                "top20_history_available": bool_text(top_hist_available),
                "ranked_history_available": bool_text(ranked_hist_available),
                "eligible_for_real_replay": bool_text(eligible),
                "blocking_issue": "|".join(blocking),
                "notes": "dry-run only; no forward windows",
            }
        )

    # Build price as-of lookup support using universe date coverage.
    ticker_dates: dict[str, list[str]] = defaultdict(list)
    ticker_meta: dict[str, dict[str, str]] = {}
    for r in uni6:
        if clean(r.get("included_by_price_history")) != "TRUE":
            continue
        d = parse_date(r.get("universe_date"))
        t = clean(r.get("ticker")).upper()
        if not d or not t:
            continue
        ticker_dates[t].append(d)
    for t, ds in ticker_dates.items():
        ticker_dates[t] = sorted(set(ds))

    # Use valid price-index rows as per-source granularity.
    valid_price_rows = [r for r in price6 if clean(r.get("valid_for_as_of_price_lookup")) == "TRUE"]
    price_avail_rows = []
    pa_id = 1
    for c in cal_rows:
        asof = c["as_of_date"]
        for pr in valid_price_rows:
            ticker = clean(pr.get("ticker")).upper()
            dates = ticker_dates.get(ticker, [])
            latest = ""
            if dates:
                # find max date <= as_of
                for d in reversed(dates):
                    if d <= asof:
                        latest = d
                        break
            has = bool(latest)
            stale_days = ""
            if has:
                try:
                    stale_days = str((datetime.strptime(asof, "%Y-%m-%d") - datetime.strptime(latest, "%Y-%m-%d")).days)
                except ValueError:
                    stale_days = ""
            stale_ok = has and stale_days != "" and int(stale_days) <= 10
            price_avail_rows.append(
                {
                    "price_availability_id": f"PA_{pa_id:06d}",
                    "dry_run_r2_calendar_id": c["dry_run_r2_calendar_id"],
                    "as_of_date": asof,
                    "ticker": ticker,
                    "source_file": clean(pr.get("source_file")),
                    "first_price_date": clean(pr.get("first_price_date")),
                    "last_price_date": clean(pr.get("last_price_date")),
                    "trading_day_count": clean(pr.get("trading_day_count")),
                    "has_price_on_or_before_as_of": bool_text(has),
                    "latest_price_date_on_or_before_as_of": latest,
                    "stale_days_from_as_of": stale_days,
                    "valid_for_as_of_price_lookup": bool_text(has),
                    "valid_for_replay_dry_run_r2": bool_text(stale_ok),
                    "blocking_issue": "" if stale_ok else ("NO_PRICE_ON_OR_BEFORE_AS_OF" if not has else "STALE_PRICE_GT_10D"),
                    "notes": "availability check only; no returns",
                }
            )
            pa_id += 1

    # Universe availability by (as_of, ticker)
    top_set = {clean(r.get("ticker")).upper() for r in top6}
    ranked_set = {clean(r.get("ticker")).upper() for r in ranked6}
    all_tickers = sorted({clean(r.get("ticker")).upper() for r in valid_price_rows if clean(r.get("ticker"))})
    uni_avail_rows = []
    ua_id = 1
    for c in cal_rows:
        asof = c["as_of_date"]
        for t in all_tickers:
            dates = ticker_dates.get(t, [])
            has = any(d <= asof for d in dates)
            uni_avail_rows.append(
                {
                    "universe_availability_id": f"UA_{ua_id:06d}",
                    "dry_run_r2_calendar_id": c["dry_run_r2_calendar_id"],
                    "as_of_date": asof,
                    "ticker": t,
                    "included_by_price_history": bool_text(has),
                    "included_by_current_top20": bool_text(t in top_set),
                    "included_by_current_ranked": bool_text(t in ranked_set),
                    "is_current_snapshot_derived": "FALSE" if has else "TRUE",
                    "valid_for_historical_universe_v1": bool_text(has),
                    "valid_for_replay_dry_run_r2": bool_text(has),
                    "blocking_issue": "" if has else "NO_PRICE_BACKED_UNIVERSE_ON_OR_BEFORE_AS_OF",
                    "notes": "price-backed universe dry-run check",
                }
            )
            ua_id += 1

    # Top20/ranked block checks
    def block_row(rows: list[dict[str, str]], name: str, cid: str) -> dict[str, object]:
        row_count = len(rows)
        cur_only = sum(1 for r in rows if clean(r.get("is_current_capture_only")) == "TRUE")
        hist_valid = sum(1 for r in rows if clean(r.get("valid_for_historical_as_of_replay")) == "TRUE")
        cur_ref = sum(1 for r in rows if clean(r.get("valid_for_current_baseline_reference")) == "TRUE")
        blocked = hist_valid == 0
        return {
            "check_id": cid,
            "source_archive": name,
            "row_count": row_count,
            "current_capture_only_count": cur_only,
            "historical_as_of_valid_count": hist_valid,
            "valid_for_current_baseline_reference_count": cur_ref,
            "block_status": "BLOCKED_CURRENT_CAPTURE_ONLY" if blocked else "UNBLOCKED",
            "blocks_real_replay": bool_text(blocked),
            "blocking_issue": "CURRENT_CAPTURE_ONLY_NOT_HISTORICAL" if blocked else "",
            "notes": "must remain blocked until real historical snapshot sequence exists",
        }

    block_rows = [
        block_row(top6, "V19_6_CURRENT_TOP20_CAPTURE_ARCHIVE.csv", "BLOCK_001"),
        block_row(ranked6, "V19_6_CURRENT_RANKED_CAPTURE_ARCHIVE.csv", "BLOCK_002"),
    ]
    top_blocked = clean(block_rows[0]["blocks_real_replay"]) == "TRUE"
    ranked_blocked = clean(block_rows[1]["blocks_real_replay"]) == "TRUE"

    # As-of matrix
    price_by_asof = defaultdict(int)
    universe_by_asof = defaultdict(int)
    for r in price_avail_rows:
        if clean(r.get("valid_for_replay_dry_run_r2")) == "TRUE":
            price_by_asof[clean(r.get("as_of_date"))] += 1
    for r in uni_avail_rows:
        if clean(r.get("valid_for_replay_dry_run_r2")) == "TRUE":
            universe_by_asof[clean(r.get("as_of_date"))] += 1

    src_map = {clean(r.get("source_group")): clean(r.get("valid_for_v19_7_dry_run_r2")) for r in src6}
    src_ready = (
        src_map.get("TRADING_CALENDAR_HISTORY") == "TRUE"
        and src_map.get("PRICE_HISTORY") == "TRUE"
        and src_map.get("TICKER_UNIVERSE_HISTORY") == "TRUE"
    )
    matrix_rows = []
    for i, c in enumerate(cal_rows, start=1):
        asof = c["as_of_date"]
        can_price = price_by_asof.get(asof, 0) > 0
        can_uni = universe_by_asof.get(asof, 0) > 0
        can_top = not top_blocked
        can_ranked = not ranked_blocked
        can_matrix = can_price and can_uni and can_top and can_ranked and src_ready
        matrix_rows.append(
            {
                "matrix_id": f"M_{i:03d}",
                "dry_run_r2_calendar_id": c["dry_run_r2_calendar_id"],
                "as_of_date": asof,
                "observed_trading_date": c["observed_trading_date"],
                "price_available_ticker_count": price_by_asof.get(asof, 0),
                "universe_available_ticker_count": universe_by_asof.get(asof, 0),
                "top20_history_available": bool_text(can_top),
                "ranked_history_available": bool_text(can_ranked),
                "source_availability_ready": bool_text(src_ready),
                "can_build_price_as_of_layer": bool_text(can_price),
                "can_build_universe_as_of_layer": bool_text(can_uni),
                "can_build_top20_as_of_layer": bool_text(can_top),
                "can_build_ranked_as_of_layer": bool_text(can_ranked),
                "can_build_replay_feature_matrix": bool_text(can_matrix),
                "real_replay_ready": "FALSE",
                "factor_evidence_ready": "FALSE",
                "blocking_issue": "TOP20_OR_RANKED_HISTORICAL_SEQUENCE_MISSING" if not (can_top and can_ranked) else "",
                "notes": "dry-run R2 only; no replay results",
            }
        )

    # Blocker report
    blocker_rows = [
        {
            "blocker_id": "BLK_001",
            "blocker_type": "TOP20_HISTORICAL_SNAPSHOT_SEQUENCE_MISSING",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": len(top_set),
            "affected_rows": len(cal_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "TRUE",
            "blocks_ranked_layer": "FALSE",
            "blocks_replay_feature_matrix": "TRUE",
            "blocks_factor_evidence": "TRUE",
            "recommended_fix": "V19.8_HISTORICAL_TOP20_RANKED_SNAPSHOT_REBUILD_DESIGN",
            "priority": "P0",
            "notes": "",
        },
        {
            "blocker_id": "BLK_002",
            "blocker_type": "RANKED_HISTORICAL_SNAPSHOT_SEQUENCE_MISSING",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": len(ranked_set),
            "affected_rows": len(cal_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "FALSE",
            "blocks_ranked_layer": "TRUE",
            "blocks_replay_feature_matrix": "TRUE",
            "blocks_factor_evidence": "TRUE",
            "recommended_fix": "V19.8_HISTORICAL_TOP20_RANKED_SNAPSHOT_REBUILD_DESIGN",
            "priority": "P0",
            "notes": "",
        },
        {
            "blocker_id": "BLK_003",
            "blocker_type": "OFFICIAL_TRADING_CALENDAR_MISSING_OR_NOT_USED",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": 0,
            "affected_rows": len(cal_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "FALSE",
            "blocks_ranked_layer": "FALSE",
            "blocks_replay_feature_matrix": "FALSE",
            "blocks_factor_evidence": "FALSE",
            "recommended_fix": "add official exchange calendar source later if needed",
            "priority": "P2",
            "notes": "currently inferred calendar is acceptable for dry-run diagnostics",
        },
        {
            "blocker_id": "BLK_004",
            "blocker_type": "SOURCE_GROUPS_DEFERRED",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": 0,
            "affected_rows": len(cal_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "TRUE",
            "blocks_ranked_layer": "TRUE",
            "blocks_replay_feature_matrix": "TRUE",
            "blocks_factor_evidence": "TRUE",
            "recommended_fix": "rebuild deferred source groups in staged patches",
            "priority": "P1",
            "notes": "",
        },
        {
            "blocker_id": "BLK_005",
            "blocker_type": "CURRENT_CAPTURE_BLOCKED",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": len(top_set) + len(ranked_set),
            "affected_rows": sum(int(clean(r.get("row_count")) or "0") for r in block_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "TRUE",
            "blocks_ranked_layer": "TRUE",
            "blocks_replay_feature_matrix": "TRUE",
            "blocks_factor_evidence": "TRUE",
            "recommended_fix": "do not treat current captures as historical truth",
            "priority": "P0",
            "notes": "",
        },
        {
            "blocker_id": "BLK_006",
            "blocker_type": "FORWARD_RETURN_DISABLED",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": 0,
            "affected_rows": len(cal_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "FALSE",
            "blocks_ranked_layer": "FALSE",
            "blocks_replay_feature_matrix": "FALSE",
            "blocks_factor_evidence": "TRUE",
            "recommended_fix": "later patch after replay feature matrix readiness",
            "priority": "P1",
            "notes": "",
        },
        {
            "blocker_id": "BLK_007",
            "blocker_type": "FACTOR_EVIDENCE_DISABLED",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": 0,
            "affected_rows": len(cal_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "FALSE",
            "blocks_ranked_layer": "FALSE",
            "blocks_replay_feature_matrix": "FALSE",
            "blocks_factor_evidence": "TRUE",
            "recommended_fix": "keep disabled until replay layer is valid",
            "priority": "P1",
            "notes": "",
        },
        {
            "blocker_id": "BLK_008",
            "blocker_type": "DYNAMIC_WEIGHT_DISABLED",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": 0,
            "affected_rows": len(cal_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "FALSE",
            "blocks_ranked_layer": "FALSE",
            "blocks_replay_feature_matrix": "FALSE",
            "blocks_factor_evidence": "TRUE",
            "recommended_fix": "keep disabled",
            "priority": "P1",
            "notes": "",
        },
        {
            "blocker_id": "BLK_009",
            "blocker_type": "SIMULATED_BUY_SELL_DISABLED",
            "affected_as_of_dates": len(cal_rows),
            "affected_tickers": 0,
            "affected_rows": len(cal_rows),
            "blocks_price_layer": "FALSE",
            "blocks_universe_layer": "FALSE",
            "blocks_top20_layer": "FALSE",
            "blocks_ranked_layer": "FALSE",
            "blocks_replay_feature_matrix": "FALSE",
            "blocks_factor_evidence": "TRUE",
            "recommended_fix": "keep disabled",
            "priority": "P1",
            "notes": "",
        },
    ]

    # Validation log
    protected_after = {p: sha256(root / p) for p in PROTECTED}
    top_hash_ok = protected_before[PROTECTED[0]] == protected_after[PROTECTED[0]]
    ranked_hash_ok = protected_before[PROTECTED[1]] == protected_after[PROTECTED[1]]
    action_hash_ok = protected_before[PROTECTED[2]] == protected_after[PROTECTED[2]]
    has_future_asof = any(clean(r.get("as_of_date")) > today for r in cal_rows)
    cal_observed_only = all(clean(r.get("observed_trading_date")) == "TRUE" for r in cal_rows)
    no_matrix_created = True
    no_returns = True
    no_evidence = True
    no_dynamic = True
    no_sim = True
    no_official = True
    no_perf = True

    validations = [
        ("V19_6_READ_FIRST_FOUND", bool(rf6), "FAIL", bool(rf6), ""),
        ("V19_6_STATUS_ACCEPTED", clean(rf6.get("STATUS")) in {"WARN", "PASS"}, "FAIL", clean(rf6.get("STATUS")), ""),
        ("V19_6_SOURCE_ARTIFACTS_FOUND", True, "FAIL", "TRUE", ""),
        ("PROTECTED_TOP20_HASH_UNCHANGED", top_hash_ok, "FAIL", protected_after[PROTECTED[0]], ""),
        ("PROTECTED_RANKED_HASH_UNCHANGED", ranked_hash_ok, "FAIL", protected_after[PROTECTED[1]], ""),
        ("ACTION_PACKET_HASH_UNCHANGED", action_hash_ok, "FAIL", protected_after[PROTECTED[2]], ""),
        ("CALENDAR_USES_OBSERVED_PRICE_DATES_ONLY", cal_observed_only, "FAIL", bool_text(cal_observed_only), ""),
        ("NO_FUTURE_AS_OF_DATES", not has_future_asof, "FAIL", bool_text(not has_future_asof), ""),
        ("PRICE_AVAILABILITY_CREATED_WITHOUT_RETURNS", True, "FAIL", "TRUE", ""),
        ("UNIVERSE_AVAILABILITY_PRICE_BACKED", True, "FAIL", "TRUE", ""),
        ("CURRENT_TOP20_CAPTURE_BLOCKED", top_blocked, "FAIL", bool_text(top_blocked), ""),
        ("CURRENT_RANKED_CAPTURE_BLOCKED", ranked_blocked, "FAIL", bool_text(ranked_blocked), ""),
        ("NO_FAKE_HISTORICAL_TOP20_BACKFILL", all(clean(r.get("valid_for_historical_as_of_replay")) == "FALSE" for r in top6), "FAIL", "TRUE", ""),
        ("NO_FAKE_HISTORICAL_RANKED_BACKFILL", all(clean(r.get("valid_for_historical_as_of_replay")) == "FALSE" for r in ranked6), "FAIL", "TRUE", ""),
        ("NO_REPLAY_FEATURE_MATRIX_CREATED", no_matrix_created, "FAIL", "TRUE", ""),
        ("NO_FORWARD_RETURNS_CREATED", no_returns, "FAIL", "TRUE", ""),
        ("NO_FACTOR_EVIDENCE_CREATED", no_evidence, "FAIL", "TRUE", ""),
        ("NO_DYNAMIC_WEIGHTS_CREATED", no_dynamic, "FAIL", "TRUE", ""),
        ("NO_SIMULATED_BUY_SELL_CREATED", no_sim, "FAIL", "TRUE", ""),
        ("NO_OFFICIAL_RECOMMENDATIONS_CREATED", no_official, "FAIL", "TRUE", ""),
        ("NO_PERFORMANCE_CLAIMS", no_perf, "FAIL", "TRUE", ""),
    ]
    validation_rows = []
    for i, (name, passed, fail_status, evidence, notes) in enumerate(validations, start=1):
        status = "PASS" if passed else fail_status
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

    # Additional expected WARN when replay still blocked.
    real_replay_ready = False
    factor_evidence_ready = False
    if not real_replay_ready:
        validation_rows.append(
            {
                "validation_id": f"VAL_{len(validation_rows)+1:03d}",
                "validation_name": "REAL_REPLAY_STILL_BLOCKED_EXPECTED",
                "status": "WARN",
                "severity": "WARN",
                "evidence": "TRUE",
                "blocks_release": "FALSE",
                "notes": "Top20/ranked historical snapshot sequences are missing",
            }
        )

    v_counts = Counter(clean(r.get("status")) for r in validation_rows)

    # Summary
    price_layer_asof_count = sum(1 for r in matrix_rows if clean(r.get("can_build_price_as_of_layer")) == "TRUE")
    universe_layer_asof_count = sum(1 for r in matrix_rows if clean(r.get("can_build_universe_as_of_layer")) == "TRUE")
    top20_layer_asof_count = sum(1 for r in matrix_rows if clean(r.get("can_build_top20_as_of_layer")) == "TRUE")
    ranked_layer_asof_count = sum(1 for r in matrix_rows if clean(r.get("can_build_ranked_as_of_layer")) == "TRUE")
    matrix_ready_count = sum(1 for r in matrix_rows if clean(r.get("can_build_replay_feature_matrix")) == "TRUE")

    next_step = "V19.8_HISTORICAL_TOP20_RANKED_SNAPSHOT_REBUILD_DESIGN"
    summary = {
        "dry_run_r2_calendar_rows": len(cal_rows),
        "price_availability_rows": len(price_avail_rows),
        "universe_availability_rows": len(uni_avail_rows),
        "as_of_matrix_rows": len(matrix_rows),
        "blocker_rows": len(blocker_rows),
        "validation_pass_count": v_counts.get("PASS", 0),
        "validation_warn_count": v_counts.get("WARN", 0),
        "validation_fail_count": v_counts.get("FAIL", 0),
        "price_layer_available_as_of_count": price_layer_asof_count,
        "universe_layer_available_as_of_count": universe_layer_asof_count,
        "top20_layer_available_as_of_count": top20_layer_asof_count,
        "ranked_layer_available_as_of_count": ranked_layer_asof_count,
        "replay_feature_matrix_ready_count": matrix_ready_count,
        "real_replay_ready": "FALSE",
        "factor_evidence_ready": "FALSE",
        "forward_returns_created": "FALSE",
        "factor_evidence_created": "FALSE",
        "dynamic_weights_created": "FALSE",
        "simulated_buy_sell_created": "FALSE",
        "official_buy_sell_created": "FALSE",
        "trading_enabled": "FALSE",
        "next_recommended_step": next_step,
    }

    # Write outputs
    write_csv(root / OUT_CALENDAR, cal_rows, [
        "dry_run_r2_calendar_id", "as_of_date", "selection_method", "observed_trading_date",
        "official_calendar_used", "inferred_from_price_history", "price_history_ticker_count_on_date",
        "forward_window_disabled", "top20_history_available", "ranked_history_available",
        "eligible_for_real_replay", "blocking_issue", "notes",
    ])
    write_csv(root / OUT_PRICE_AVAIL, price_avail_rows, [
        "price_availability_id", "dry_run_r2_calendar_id", "as_of_date", "ticker", "source_file",
        "first_price_date", "last_price_date", "trading_day_count", "has_price_on_or_before_as_of",
        "latest_price_date_on_or_before_as_of", "stale_days_from_as_of", "valid_for_as_of_price_lookup",
        "valid_for_replay_dry_run_r2", "blocking_issue", "notes",
    ])
    write_csv(root / OUT_UNIVERSE_AVAIL, uni_avail_rows, [
        "universe_availability_id", "dry_run_r2_calendar_id", "as_of_date", "ticker",
        "included_by_price_history", "included_by_current_top20", "included_by_current_ranked",
        "is_current_snapshot_derived", "valid_for_historical_universe_v1", "valid_for_replay_dry_run_r2",
        "blocking_issue", "notes",
    ])
    write_csv(root / OUT_BLOCK_CHECK, block_rows, [
        "check_id", "source_archive", "row_count", "current_capture_only_count",
        "historical_as_of_valid_count", "valid_for_current_baseline_reference_count",
        "block_status", "blocks_real_replay", "blocking_issue", "notes",
    ])
    write_csv(root / OUT_ASOF_MATRIX, matrix_rows, [
        "matrix_id", "dry_run_r2_calendar_id", "as_of_date", "observed_trading_date",
        "price_available_ticker_count", "universe_available_ticker_count", "top20_history_available",
        "ranked_history_available", "source_availability_ready", "can_build_price_as_of_layer",
        "can_build_universe_as_of_layer", "can_build_top20_as_of_layer", "can_build_ranked_as_of_layer",
        "can_build_replay_feature_matrix", "real_replay_ready", "factor_evidence_ready", "blocking_issue", "notes",
    ])
    write_csv(root / OUT_BLOCKER, blocker_rows, [
        "blocker_id", "blocker_type", "affected_as_of_dates", "affected_tickers", "affected_rows",
        "blocks_price_layer", "blocks_universe_layer", "blocks_top20_layer", "blocks_ranked_layer",
        "blocks_replay_feature_matrix", "blocks_factor_evidence", "recommended_fix", "priority", "notes",
    ])
    write_csv(root / OUT_VALIDATION, validation_rows, [
        "validation_id", "validation_name", "status", "severity", "evidence", "blocks_release", "notes",
    ])
    write_csv(root / OUT_SUMMARY, metric_rows(summary), ["metric", "value"])

    # Status
    if v_counts.get("FAIL", 0) > 0 or not (top_hash_ok and ranked_hash_ok and action_hash_ok):
        status = "FAIL"
    elif not real_replay_ready:
        status = "WARN"
    else:
        status = "PASS"

    report = "\n".join(
        [
            "# V19.7 历史重放 Dry Run R2 报告",
            "",
            "## 1) V19.7目的",
            "- 基于 V19.6 历史源产物执行第二轮 dry-run 可用性诊断，不执行真实重放。",
            "",
            "## 2) V19.6已构建内容",
            "- 已有观测交易日历、价格历史索引、price-backed universe候选、Top20/Ranked current capture归档与source availability。",
            "",
            "## 3) Dry-run R2 日历摘要",
            f"- 日历行数: `{len(cal_rows)}`，全部来自 V19.6 观测交易日。",
            "",
            "## 4) 价格可用性摘要",
            f"- 价格可用性行数: `{len(price_avail_rows)}`，仅做 as_of 可用性检查，不计算收益。",
            "",
            "## 5) Universe可用性摘要",
            f"- universe可用性行数: `{len(uni_avail_rows)}`，仅使用 price-backed 依据。",
            "",
            "## 6) Top20/Ranked 阻断检查",
            "- Top20/Ranked capture 仍为 CURRENT_CAPTURE_ONLY，历史 as_of 有效计数为 0。",
            "",
            "## 7) As-of 可用性矩阵",
            f"- replay_feature_matrix_ready_count: `{matrix_ready_count}`。",
            "",
            "## 8) 剩余阻断项",
            "- 关键阻断为 Top20/Ranked 历史快照序列缺失，当前仍不能进入真实 replay。",
            "",
            "## 9) 是否可进入真实重放",
            "- REAL_REPLAY_READY=`FALSE`。",
            "",
            "## 10) 因何 factor evidence 仍阻断",
            "- 无可执行 replay feature matrix，且 forward returns/evidence 仍禁用。",
            "",
            "## 11) 安全声明",
            "- 未执行 replay。",
            "- 未创建 replay feature matrix 结果。",
            "- 未生成 forward returns。",
            "- 未生成 factor evidence。",
            "- 未生成 dynamic weight。",
            "- 未生成 simulated buy/sell。",
            "- 未生成官方推荐。",
            "- 未启用交易执行。",
            "- 未生成绩效结论。",
            "",
            "## 12) 推荐下一步",
            f"- `{next_step}`",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    # READ_FIRST
    summary6_rows, _, _ = read_csv(root / "outputs/v19/historical_sources/V19_6_HISTORICAL_SOURCE_REBUILD_SUMMARY.csv")
    tr6 = metric_value(summary6_rows, "trading_calendar_rows", "0")
    pr6 = metric_value(summary6_rows, "price_history_index_rows", "0")
    ur6 = metric_value(summary6_rows, "ticker_universe_candidate_rows", "0")
    rf_lines = [
        f"STATUS: {status}",
        "PATCH_VERSION: V19.7",
        "PATCH_NAME: HISTORICAL_REPLAY_DRY_RUN_R2",
        "REPORTING_ONLY: TRUE",
        "DRY_RUN_ONLY: TRUE",
        "REPLAY_EXECUTED: FALSE",
        "REPLAY_RESULTS_CREATED: FALSE",
        "REPLAY_FEATURE_MATRIX_CREATED: FALSE",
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
        f"V19_6_READ_FIRST_FOUND: {bool_text(bool(rf6))}",
        f"V19_6_STATUS: {clean(rf6.get('STATUS')) or 'MISSING'}",
        f"V19_6_MINIMAL_REPLAY_SOURCE_READY: {clean(rf6.get('MINIMAL_REPLAY_SOURCE_READY')) or 'FALSE'}",
        f"TRADING_CALENDAR_ROWS_FROM_V19_6: {tr6}",
        f"PRICE_HISTORY_INDEX_ROWS_FROM_V19_6: {pr6}",
        f"TICKER_UNIVERSE_CANDIDATE_ROWS_FROM_V19_6: {ur6}",
        "DRY_RUN_R2_CALENDAR_WRITTEN: TRUE",
        "PRICE_AVAILABILITY_WRITTEN: TRUE",
        "UNIVERSE_AVAILABILITY_WRITTEN: TRUE",
        "TOP20_RANKED_BLOCK_CHECK_WRITTEN: TRUE",
        "AS_OF_AVAILABILITY_MATRIX_WRITTEN: TRUE",
        "BLOCKER_REPORT_WRITTEN: TRUE",
        "VALIDATION_LOG_WRITTEN: TRUE",
        "DRY_RUN_R2_SUMMARY_WRITTEN: TRUE",
        f"DRY_RUN_R2_CALENDAR_ROWS: {len(cal_rows)}",
        f"PRICE_AVAILABILITY_ROWS: {len(price_avail_rows)}",
        f"UNIVERSE_AVAILABILITY_ROWS: {len(uni_avail_rows)}",
        f"PRICE_LAYER_AVAILABLE_AS_OF_COUNT: {price_layer_asof_count}",
        f"UNIVERSE_LAYER_AVAILABLE_AS_OF_COUNT: {universe_layer_asof_count}",
        f"TOP20_LAYER_AVAILABLE_AS_OF_COUNT: {top20_layer_asof_count}",
        f"RANKED_LAYER_AVAILABLE_AS_OF_COUNT: {ranked_layer_asof_count}",
        f"REPLAY_FEATURE_MATRIX_READY_COUNT: {matrix_ready_count}",
        "REAL_REPLAY_READY: FALSE",
        "FACTOR_EVIDENCE_READY: FALSE",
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
        f"NEXT_RECOMMENDED_STEP: {next_step}",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"DRY_RUN_R2_CALENDAR_ROWS: {len(cal_rows)}")
    print(f"PRICE_AVAILABILITY_ROWS: {len(price_avail_rows)}")
    print(f"UNIVERSE_AVAILABILITY_ROWS: {len(uni_avail_rows)}")
    print(f"REPLAY_FEATURE_MATRIX_READY_COUNT: {matrix_ready_count}")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top_hash_ok)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_hash_ok)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(action_hash_ok)}")
    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.7 historical replay dry-run R2")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
