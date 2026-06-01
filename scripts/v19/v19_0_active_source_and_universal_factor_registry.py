from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence


PATCH_VERSION = "V19.0"
PATCH_NAME = "ACTIVE_SOURCE_AND_UNIVERSAL_FACTOR_REGISTRY"

OUT_ACTIVE = "outputs/v19/registry/V19_0_ACTIVE_SOURCE_REGISTRY.csv"
OUT_FEATURE = "outputs/v19/registry/V19_1_UNIVERSAL_FACTOR_REGISTRY.csv"
OUT_ROLE_SUM = "outputs/v19/registry/V19_1_FACTOR_ROLE_SUMMARY.csv"
OUT_PIT_SUM = "outputs/v19/registry/V19_1_POINT_IN_TIME_READINESS_SUMMARY.csv"
OUT_REPORT = "outputs/v19/read_center/V19_0_ACTIVE_SOURCE_AND_FACTOR_REGISTRY_REPORT.md"
OUT_REPORT_CURRENT = "outputs/v19/read_center/V19_CURRENT_ACTIVE_SOURCE_AND_FACTOR_REGISTRY_REPORT.md"
OUT_READ_FIRST = "outputs/v19/ops/V19_0_READ_FIRST.txt"

PROTECTED_PATHS = [
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
]

REQUIRED_FILES = [
    "outputs/v18/ops/V18_FINAL_SEAL_READ_FIRST.txt",
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
]

SEED_SOURCES = [
    "outputs/v18/ops/V18_FINAL_SEAL_READ_FIRST.txt",
    "outputs/v18/read_center/V18_CURRENT_FINAL_SEAL_RESEARCH_BASELINE.md",
    "outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv",
    "outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv",
    "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv",
    "outputs/v18/strategy_research/V18_50D2_SIMULATION_ENTRY_STRATEGY_MATRIX.csv",
    "outputs/v18/factor_audit/V18_51A_FACTOR_IMPACT_ABLATION_AUDIT.csv",
    "outputs/v18/factor_audit/V18_51B_SHADOW_WEIGHT_SCENARIOS.csv",
    "outputs/v18/backtest/V18_52A_BACKTEST_READINESS_AUDIT.csv",
    "outputs/v18/backtest/V18_52B_SIGNAL_LEVEL_BACKTEST_INPUTS.csv",
    "outputs/v18/decision_research/V18_53B_TRADING_DECISION_MATRIX.csv",
    "outputs/v18/decision_research/V18_53C_EXIT_STRATEGY_MATRIX.csv",
    "outputs/v18/decision_research/V18_53D_POSITION_PORTFOLIO_MATRIX.csv",
]


@dataclass
class SourceMeta:
    source_id: str
    source_path: str
    source_exists: str
    source_category: str
    source_module_guess: str
    v18_patch_guess: str
    is_required_for_v19_start: str
    is_sealed_v18_artifact: str
    is_current_alias: str
    is_legacy_or_archive_guess: str
    row_count: str
    column_count: str
    modified_time: str
    read_status: str
    blocking_issue: str
    notes: str


def clean(v: object) -> str:
    return str(v or "").strip()


def bool_text(v: bool) -> str:
    return "TRUE" if v else "FALSE"


def to_int(v: object) -> int:
    try:
        return int(float(clean(v)))
    except Exception:
        return 0


def parse_bool(v: object) -> bool:
    return clean(v).upper() in {"TRUE", "1", "YES", "Y"}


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


def read_kv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            out[k.strip().upper()] = v.strip()
    return out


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


def guess_category(rel: str) -> str:
    s = rel.replace("\\", "/").lower()
    if "v18_final_seal" in s:
        return "SEALED_BASELINE"
    if "current_top_ranked" in s:
        return "CURRENT_TOP20"
    if "current_ranked_candidates" in s:
        return "CURRENT_RANKED"
    if "action_plan" in s:
        return "ACTION_PACKET"
    if "/strategy_research/" in s:
        return "STRATEGY_RESEARCH"
    if "/factor_audit/" in s and "51b" in s:
        return "SHADOW_WEIGHT"
    if "/factor_audit/" in s:
        return "FACTOR_AUDIT"
    if "/backtest/" in s and "52a" in s:
        return "BACKTEST_READINESS"
    if "/backtest/" in s and "52b" in s:
        return "SIGNAL_BACKTEST"
    if "53b_trading_decision_matrix" in s:
        return "DECISION_MATRIX"
    if "53c_exit_strategy_matrix" in s:
        return "EXIT_MATRIX"
    if "53d_position_portfolio_matrix" in s:
        return "POSITION_PORTFOLIO_MATRIX"
    if "/technical_timing/" in s:
        return "TECHNICAL_TIMING"
    if "event" in s and "risk" in s:
        return "EVENT_RISK"
    if "options" in s and "risk" in s:
        return "OPTIONS_RISK"
    if "/read_center/" in s:
        return "READ_CENTER_REPORT"
    if "/ops/" in s and s.endswith(".txt"):
        return "OPS_READ_FIRST"
    if "/ops/" in s:
        return "OPTIONAL_RESEARCH_OUTPUT"
    return "UNKNOWN"


def guess_module(rel: str) -> str:
    name = Path(rel).name.upper()
    if name.startswith("V18_") or name.startswith("V19_"):
        return name.split("_READ_FIRST")[0].split(".")[0]
    return "UNKNOWN"


def guess_patch(rel: str) -> str:
    m = guess_module(rel)
    return m.replace("_", ".") if m.startswith("V18") else "UNKNOWN"


def resolve_path(root: Path, rel: str) -> tuple[Path, bool, str]:
    p = root / rel
    if p.exists():
        return p, True, rel
    name = Path(rel).name
    cands = list((root / "outputs" / "v18").rglob(name))
    if cands:
        c = cands[0]
        return c, True, str(c.relative_to(root)).replace("\\", "/")
    return p, False, rel


def is_date_field(col: str) -> bool:
    c = col.lower()
    return any(x in c for x in ("date", "time", "as_of", "timestamp"))


def classify_role(col: str, source_category: str) -> str:
    c = col.lower()
    if any(x in c for x in ("ticker", "symbol", "security", "company", "name")):
        return "IDENTIFIER"
    if is_date_field(c):
        return "DATE_FIELD"
    if any(x in c for x in ("rank", "score", "composite", "factor_score", "technical_score", "momentum", "quality", "growth", "valuation")):
        return "ALPHA_CANDIDATE"
    if any(x in c for x in ("ma", "rsi", "kdj", "macd", "breakout", "pullback", "distance_to_ma", "near_ma", "candidate_flag", "signal")):
        return "TIMING_SIGNAL"
    if any(x in c for x in ("risk", "volatility", "drawdown", "warning", "stale", "freshness", "cache")):
        return "RISK_FEATURE"
    if any(x in c for x in ("source_gate", "status", "pass", "fail", "read_first", "research_only", "trading_allowed", "broker", "order")):
        return "DATA_QUALITY_GATE"
    if any(x in c for x in ("exit", "trim")):
        return "EXIT_SIGNAL_CANDIDATE"
    if any(x in c for x in ("weight", "position", "cash", "holding", "quantity")):
        return "POSITION_SCALER_CANDIDATE"
    if any(x in c for x in ("buy", "sell", "action", "decision_state")):
        return "OUTPUT_ACTION_STATE"
    if source_category in {"OPS_READ_FIRST", "READ_CENTER_REPORT"}:
        return "AUDIT_ONLY"
    return "UNKNOWN_REVIEW_REQUIRED"


def run(root: Path) -> int:
    v18_root = root / "outputs" / "v18"
    if not v18_root.exists():
        raise RuntimeError("Missing outputs/v18 directory.")

    protected_before = {p: sha256(root / p) for p in PROTECTED_PATHS}

    discovered: dict[str, tuple[Path, bool, str]] = {}
    for rel in SEED_SOURCES:
        discovered[rel] = resolve_path(root, rel)

    # Add broad scan candidates (safe read-only inventory)
    for folder in ["ops", "read_center", "strategy_research", "factor_audit", "backtest", "decision_research", "technical_timing", "event_risk", "options"]:
        d = v18_root / folder
        if d.exists():
            for p in d.rglob("*"):
                if p.is_file() and p.suffix.lower() in {".csv", ".txt", ".md"}:
                    rel = str(p.relative_to(root)).replace("\\", "/")
                    if rel not in discovered:
                        discovered[rel] = (p, True, rel)

    required_missing = []
    required_map: dict[str, Path] = {}
    for rel in REQUIRED_FILES:
        p, ok, _ = resolve_path(root, rel)
        if not ok:
            required_missing.append(rel)
        else:
            required_map[rel] = p

    active_rows: list[SourceMeta] = []
    feature_rows: list[dict[str, object]] = []
    source_idx = 0
    feature_idx = 0

    for rel, (p, ok, used) in sorted(discovered.items(), key=lambda x: x[0].lower()):
        source_idx += 1
        category = guess_category(used)
        rows: list[dict[str, str]] = []
        fields: list[str] = []
        read_status = "MISSING"
        row_count = ""
        col_count = ""
        if ok and p.suffix.lower() == ".csv":
            rows, fields, read_status = read_csv(p)
            row_count = str(len(rows)) if read_status == "OK" else ""
            col_count = str(len(fields)) if read_status == "OK" else ""
        elif ok:
            read_status = "OK"
        mtime = datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S") if ok else ""
        blocking = "NONE"
        if rel in REQUIRED_FILES and not ok:
            blocking = "REQUIRED_SOURCE_MISSING"
        required = rel in REQUIRED_FILES
        active_rows.append(
            SourceMeta(
                source_id=f"SRC_{source_idx:04d}",
                source_path=used,
                source_exists=bool_text(ok),
                source_category=category,
                source_module_guess=guess_module(used),
                v18_patch_guess=guess_patch(used),
                is_required_for_v19_start=bool_text(required),
                is_sealed_v18_artifact=bool_text("final_seal" in used.lower()),
                is_current_alias=bool_text("current_" in Path(used).name.lower()),
                is_legacy_or_archive_guess=bool_text("legacy" in used.lower() or "archive" in used.lower()),
                row_count=row_count,
                column_count=col_count,
                modified_time=mtime,
                read_status=read_status,
                blocking_issue=blocking,
                notes="",
            )
        )

        if not (ok and p.suffix.lower() == ".csv" and read_status == "OK" and fields):
            continue

        for f in fields:
            vals = [clean(r.get(f)) for r in rows]
            non_null_vals = [x for x in vals if x != ""]
            non_null = len(non_null_vals)
            dtype = "string"
            if non_null_vals:
                if all(v.replace(".", "", 1).replace("-", "", 1).isdigit() for v in non_null_vals[:50]):
                    dtype = "numeric"
                elif is_date_field(f):
                    dtype = "date_like"
            role = classify_role(f, category)
            requires_as_of = role == "DATE_FIELD" or is_date_field(f)
            pit_ready = requires_as_of and ("as_of" in f.lower() or "signal_date" in f.lower() or "latest_price_date" in f.lower())
            hist_rebuild = not pit_ready and role in {"ALPHA_CANDIDATE", "TIMING_SIGNAL", "RISK_FEATURE", "POSITION_SCALER_CANDIDATE", "EXIT_SIGNAL_CANDIDATE"}
            leak_risk = "HIGH" if (role in {"ALPHA_CANDIDATE", "TIMING_SIGNAL"} and not pit_ready) else ("MEDIUM" if role in {"RISK_FEATURE", "POSITION_SCALER_CANDIDATE", "EXIT_SIGNAL_CANDIDATE"} else "LOW")
            audit_only = role in {"AUDIT_ONLY", "IDENTIFIER", "OUTPUT_ACTION_STATE"} or category in {"OPS_READ_FIRST", "READ_CENTER_REPORT"}
            can_backtest = role in {"ALPHA_CANDIDATE", "TIMING_SIGNAL", "RISK_FEATURE"} and not audit_only and pit_ready
            can_dyn = role in {"ALPHA_CANDIDATE", "TIMING_SIGNAL", "RISK_FEATURE", "POSITION_SCALER_CANDIDATE"} and not audit_only and pit_ready and leak_risk != "HIGH"
            priority = "P0" if can_backtest else ("P1" if role in {"ALPHA_CANDIDATE", "TIMING_SIGNAL", "RISK_FEATURE"} else "P2")
            feature_idx += 1
            feature_rows.append(
                {
                    "feature_id": f"FEAT_{feature_idx:05d}",
                    "feature_name": f,
                    "source_path": used,
                    "source_module_guess": guess_module(used),
                    "source_category": category,
                    "observed_dtype": dtype,
                    "non_null_count": str(non_null),
                    "sample_values": "|".join(non_null_vals[:3]),
                    "feature_role": role,
                    "can_enter_backtest": bool_text(can_backtest),
                    "can_enter_dynamic_weighting": bool_text(can_dyn),
                    "can_be_positive_alpha": bool_text(role == "ALPHA_CANDIDATE"),
                    "can_be_negative_alpha_or_penalty": bool_text(role in {"ALPHA_CANDIDATE", "RISK_FEATURE"}),
                    "can_be_timing_signal": bool_text(role == "TIMING_SIGNAL"),
                    "can_be_risk_filter": bool_text(role in {"RISK_FEATURE", "DATA_QUALITY_GATE"}),
                    "can_be_position_scaler": bool_text(role == "POSITION_SCALER_CANDIDATE"),
                    "can_be_exit_signal": bool_text(role == "EXIT_SIGNAL_CANDIDATE"),
                    "can_be_data_quality_gate": bool_text(role == "DATA_QUALITY_GATE"),
                    "audit_only": bool_text(audit_only),
                    "point_in_time_requirement": "AS_OF_REQUIRED" if requires_as_of else "STANDARD",
                    "point_in_time_ready_now": bool_text(pit_ready),
                    "future_leakage_risk": leak_risk,
                    "requires_historical_rebuild": bool_text(hist_rebuild),
                    "requires_as_of_date": bool_text(requires_as_of),
                    "recommended_v19_use": "V19.2_FEATURE_STORE_INPUT" if role not in {"AUDIT_ONLY", "OUTPUT_ACTION_STATE", "UNKNOWN_REVIEW_REQUIRED"} else "AUDIT_TRACK_ONLY",
                    "priority": priority,
                    "notes": "",
                }
            )

    role_counter = Counter(r["feature_role"] for r in feature_rows)
    bucket_counter: dict[tuple[str, str, str, str, str], int] = defaultdict(int)
    for r in feature_rows:
        key = (
            r["feature_role"],
            r["can_enter_backtest"],
            r["can_enter_dynamic_weighting"],
            r["point_in_time_ready_now"],
            r["future_leakage_risk"],
        )
        bucket_counter[key] += 1

    role_summary_rows = []
    for (role, b, d, p, l), cnt in sorted(bucket_counter.items(), key=lambda x: (-x[1], x[0][0])):
        role_summary_rows.append(
            {
                "feature_role": role,
                "can_enter_backtest": b,
                "can_enter_dynamic_weighting": d,
                "point_in_time_ready_now": p,
                "future_leakage_risk": l,
                "priority": "P0" if b == "TRUE" else "P1",
                "count": str(cnt),
            }
        )

    total_features = len(feature_rows)
    pit_ready_count = sum(1 for r in feature_rows if r["point_in_time_ready_now"] == "TRUE")
    rebuild_count = sum(1 for r in feature_rows if r["requires_historical_rebuild"] == "TRUE")
    asof_count = sum(1 for r in feature_rows if r["requires_as_of_date"] == "TRUE")
    high_leak = sum(1 for r in feature_rows if r["future_leakage_risk"] == "HIGH")
    bt_now = sum(1 for r in feature_rows if r["can_enter_backtest"] == "TRUE")
    dyn_now = sum(1 for r in feature_rows if r["can_enter_dynamic_weighting"] == "TRUE")
    audit_only_count = sum(1 for r in feature_rows if r["audit_only"] == "TRUE")
    unknown_count = sum(1 for r in feature_rows if r["feature_role"] == "UNKNOWN_REVIEW_REQUIRED")

    pit_summary_rows = [
        {"metric": "total_features", "value": str(total_features)},
        {"metric": "point_in_time_ready_now_count", "value": str(pit_ready_count)},
        {"metric": "requires_historical_rebuild_count", "value": str(rebuild_count)},
        {"metric": "requires_as_of_date_count", "value": str(asof_count)},
        {"metric": "high_future_leakage_risk_count", "value": str(high_leak)},
        {"metric": "can_enter_backtest_now_count", "value": str(bt_now)},
        {"metric": "can_enter_dynamic_weighting_now_count", "value": str(dyn_now)},
        {"metric": "audit_only_count", "value": str(audit_only_count)},
        {"metric": "unknown_review_required_count", "value": str(unknown_count)},
    ]

    write_csv(
        root / OUT_ACTIVE,
        [x.__dict__ for x in active_rows],
        [
            "source_id", "source_path", "source_exists", "source_category", "source_module_guess",
            "v18_patch_guess", "is_required_for_v19_start", "is_sealed_v18_artifact", "is_current_alias",
            "is_legacy_or_archive_guess", "row_count", "column_count", "modified_time", "read_status",
            "blocking_issue", "notes",
        ],
    )
    write_csv(
        root / OUT_FEATURE,
        feature_rows,
        [
            "feature_id", "feature_name", "source_path", "source_module_guess", "source_category", "observed_dtype",
            "non_null_count", "sample_values", "feature_role", "can_enter_backtest", "can_enter_dynamic_weighting",
            "can_be_positive_alpha", "can_be_negative_alpha_or_penalty", "can_be_timing_signal", "can_be_risk_filter",
            "can_be_position_scaler", "can_be_exit_signal", "can_be_data_quality_gate", "audit_only",
            "point_in_time_requirement", "point_in_time_ready_now", "future_leakage_risk", "requires_historical_rebuild",
            "requires_as_of_date", "recommended_v19_use", "priority", "notes",
        ],
    )
    write_csv(
        root / OUT_ROLE_SUM,
        role_summary_rows,
        [
            "feature_role", "can_enter_backtest", "can_enter_dynamic_weighting",
            "point_in_time_ready_now", "future_leakage_risk", "priority", "count",
        ],
    )
    write_csv(root / OUT_PIT_SUM, pit_summary_rows, ["metric", "value"])

    protected_after = {p: sha256(root / p) for p in PROTECTED_PATHS}
    top20_unchanged = protected_before[PROTECTED_PATHS[0]] == protected_after[PROTECTED_PATHS[0]]
    ranked_unchanged = protected_before[PROTECTED_PATHS[1]] == protected_after[PROTECTED_PATHS[1]]
    action_unchanged = protected_before[PROTECTED_PATHS[2]] == protected_after[PROTECTED_PATHS[2]]

    rf_final = read_kv(required_map.get("outputs/v18/ops/V18_FINAL_SEAL_READ_FIRST.txt", root / "_missing_"))
    top_rows, _, top_status = read_csv(required_map.get("outputs/v18/candidates/V18_CURRENT_TOP_RANKED_CANDIDATES.csv", root / "_missing_"))
    ranked_rows, _, ranked_status = read_csv(required_map.get("outputs/v18/candidates/V18_CURRENT_RANKED_CANDIDATES.csv", root / "_missing_"))
    action_exists = (root / "outputs/v18/action_plan/V18_50A_DAILY_OPERATOR_ACTION_PACKET.csv").exists()
    v18_status = clean(rf_final.get("STATUS"))
    v18_forward_pending = parse_bool(rf_final.get("V18_52B_FORWARD_RETURNS_PENDING", "TRUE"))
    position_context_built = parse_bool(rf_final.get("POSITION_CONTEXT_BUILT", "FALSE"))
    portfolio_ready = parse_bool(rf_final.get("PORTFOLIO_BACKTEST_READY", "FALSE"))

    required_ok = (
        len(required_missing) == 0
        and top_status == "OK"
        and ranked_status == "OK"
        and len(top_rows) == 20
        and len(ranked_rows) > 0
    )
    protected_ok = top20_unchanged and ranked_unchanged and action_unchanged
    optional_missing_count = sum(1 for s in active_rows if s.source_exists == "FALSE" and s.is_required_for_v19_start == "FALSE")

    if not required_ok or not protected_ok:
        status = "FAIL"
    elif optional_missing_count > 0 or rebuild_count > 0 or v18_forward_pending:
        status = "WARN"
    else:
        status = "PASS"

    report = "\n".join(
        [
            "# V19.0 Active Source & Universal Factor Registry",
            "",
            "## 1) V19目标",
            "- V19起点仅做盘点与分类：活动数据源、通用因子/信号/风险字段、点时可用性。",
            "",
            "## 2) 扫描范围",
            f"- 扫描文件数: `{len(active_rows)}`",
            f"- 字段注册条目: `{len(feature_rows)}`",
            "",
            "## 3) 必需源状态",
            f"- V18最终封印文件存在: `{bool_text(bool(rf_final))}` (`{v18_status}`)",
            f"- Current Top20 行数: `{len(top_rows)}`",
            f"- Current Ranked 行数: `{len(ranked_rows)}`",
            "",
            "## 4) 可选源状态",
            f"- OPTIONAL_MISSING 数量: `{optional_missing_count}`",
            "",
            "## 5) 因子角色分布",
            *[f"- {k}: {v}" for k, v in role_counter.most_common(12)],
            "",
            "## 6) 点时(Point-in-time)就绪",
            f"- point_in_time_ready_now: `{pit_ready_count}` / `{total_features}`",
            f"- requires_historical_rebuild: `{rebuild_count}`",
            f"- high_future_leakage_risk: `{high_leak}`",
            "",
            "## 7) 可进入未来回测的字段",
            f"- can_enter_backtest_now_count: `{bt_now}`",
            "",
            "## 8) 可进入未来动态权重的字段",
            f"- can_enter_dynamic_weighting_now_count: `{dyn_now}`",
            "",
            "## 9) 被泄漏风险/历史重建阻塞的字段",
            f"- blocked_by_rebuild_or_leakage: `{rebuild_count + high_leak}`",
            "",
            "## 10) 边界声明",
            "- 本补丁未创建动态权重、未修改官方排名、未创建买卖建议、未启用交易执行。",
            "",
            "## 11) 下一步",
            "- 推荐进入 `V19.2_POINT_IN_TIME_FEATURE_STORE_DESIGN`。",
            "",
        ]
    )
    write_text(root / OUT_REPORT, report)
    write_text(root / OUT_REPORT_CURRENT, report)

    rf_lines = [
        f"STATUS: {status}",
        f"PATCH_VERSION: {PATCH_VERSION}",
        f"PATCH_NAME: {PATCH_NAME}",
        "REPORTING_ONLY: TRUE",
        "INVENTORY_ONLY: TRUE",
        f"V18_FINAL_SEAL_FOUND: {bool_text(bool(rf_final))}",
        f"V18_FINAL_SEAL_STATUS: {v18_status or 'MISSING'}",
        f"CURRENT_TOP20_FOUND: {bool_text(top_status == 'OK')}",
        f"CURRENT_TOP20_ROW_COUNT: {len(top_rows)}",
        f"CURRENT_RANKED_FOUND: {bool_text(ranked_status == 'OK')}",
        f"CURRENT_RANKED_ROW_COUNT: {len(ranked_rows)}",
        f"ACTION_PACKET_FOUND: {bool_text(action_exists)}",
        f"PROTECTED_TOP20_HASH_BEFORE: {protected_before[PROTECTED_PATHS[0]]}",
        f"PROTECTED_TOP20_HASH_AFTER: {protected_after[PROTECTED_PATHS[0]]}",
        f"PROTECTED_TOP20_HASH_UNCHANGED: {bool_text(top20_unchanged)}",
        f"PROTECTED_RANKED_HASH_BEFORE: {protected_before[PROTECTED_PATHS[1]]}",
        f"PROTECTED_RANKED_HASH_AFTER: {protected_after[PROTECTED_PATHS[1]]}",
        f"PROTECTED_RANKED_HASH_UNCHANGED: {bool_text(ranked_unchanged)}",
        f"ACTION_PACKET_HASH_BEFORE: {protected_before[PROTECTED_PATHS[2]]}",
        f"ACTION_PACKET_HASH_AFTER: {protected_after[PROTECTED_PATHS[2]]}",
        f"ACTION_PACKET_HASH_UNCHANGED: {bool_text(action_unchanged)}",
        "ACTIVE_SOURCE_REGISTRY_WRITTEN: TRUE",
        "UNIVERSAL_FACTOR_REGISTRY_WRITTEN: TRUE",
        "FACTOR_ROLE_SUMMARY_WRITTEN: TRUE",
        "POINT_IN_TIME_READINESS_SUMMARY_WRITTEN: TRUE",
        "DYNAMIC_WEIGHTS_CREATED: FALSE",
        "OFFICIAL_WEIGHTS_CHANGED: FALSE",
        "OFFICIAL_RANKING_CHANGED: FALSE",
        "OFFICIAL_BUY_SELL_RECOMMENDATION_CREATED: FALSE",
        "TRADING_EXECUTION_ALLOWED: FALSE",
        "BROKER_API_USED: FALSE",
        "ORDER_EXECUTION_USED: FALSE",
        "PORTFOLIO_BACKTEST_CREATED: FALSE",
        "PERFORMANCE_CLAIMS_CREATED: FALSE",
        "NEXT_RECOMMENDED_STEP: V19.2_POINT_IN_TIME_FEATURE_STORE_DESIGN",
    ]
    write_text(root / OUT_READ_FIRST, "\n".join(rf_lines) + "\n")

    print(f"STATUS: {status}")
    print(f"FEATURE_ROWS: {len(feature_rows)}")
    print(f"TOP20_HASH_UNCHANGED: {bool_text(top20_unchanged)}")
    print(f"RANKED_HASH_UNCHANGED: {bool_text(ranked_unchanged)}")
    print(f"ACTION_HASH_UNCHANGED: {bool_text(action_unchanged)}")
    print(f"V18_52B_FORWARD_RETURNS_PENDING: {bool_text(v18_forward_pending)}")
    print(f"POSITION_CONTEXT_BUILT: {bool_text(position_context_built)}")
    print(f"PORTFOLIO_BACKTEST_READY: {bool_text(portfolio_ready)}")

    return 0 if status != "FAIL" else 1


def main() -> int:
    p = argparse.ArgumentParser(description="V19.0 active source and universal factor registry (reporting-only)")
    p.add_argument("--root", "--project-root", dest="root", default="D:/us-tech-quant")
    args = p.parse_args()
    return run(Path(args.root).resolve())


if __name__ == "__main__":
    raise SystemExit(main())

