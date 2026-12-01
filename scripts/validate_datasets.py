"""Audit ClinicalNote AI JSONL files without changing their contents.

This validator checks schema structure and limited cross-field consistency. It
does not approve examples, prove clinical correctness, or establish source rights.
Only the Python standard library is required.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
TASK_A_SCHEMA_PATH = SCHEMA_DIR / "task_a_v1.json"
TASK_B_SCHEMA_PATH = SCHEMA_DIR / "task_b_v1.json"

TASK_SCHEMAS = {
    "task-a": json.loads(TASK_A_SCHEMA_PATH.read_text(encoding="utf-8")),
    "task-b": json.loads(TASK_B_SCHEMA_PATH.read_text(encoding="utf-8")),
}

REVIEW_STATES = {
    "pending_human_validation",
    "human_validated",
    "needs_correction",
    "blocked_source_issue",
    "rejected",
}
BLOCKED_REUSE_STATES = {"unknown", "permission_required", "prohibited", "pending_verification"}
NUMBER_RE = re.compile(r"(?<![\w])\d+(?:[.,/]\d+)*(?![\w])")
NEGATION_RE = re.compile(r"\b(?:no|not|never|avoid|without|unless)\b", re.IGNORECASE)


@dataclass
class Finding:
    severity: str
    category: str
    path: str
    message: str
    example_id: str | None = None


@dataclass
class FileResult:
    path: str
    kind: str
    lines_seen: int = 0
    parsed_records: int = 0
    valid_records: int = 0
    invalid_records: int = 0
    findings: list[Finding] = field(default_factory=list)
    review_rows: list[tuple[str, str]] = field(default_factory=list)
    provenance_rows: list[tuple[str, str, str]] = field(default_factory=list)


@dataclass
class AuditResult:
    files: list[FileResult]
    findings: list[Finding]

    @property
    def records_inspected(self) -> int:
        return sum(result.lines_seen for result in self.files)

    @property
    def parsed_records(self) -> int:
        return sum(result.parsed_records for result in self.files)

    @property
    def valid_records(self) -> int:
        return sum(result.valid_records for result in self.files)

    @property
    def invalid_records(self) -> int:
        return sum(result.invalid_records for result in self.files)


def _schema_type_ok(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def _resolve_local_ref(schema: dict[str, Any], ref: str) -> dict[str, Any] | None:
    if not ref.startswith("#/"):
        return None
    current: Any = schema
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current if isinstance(current, dict) else None


def validate_against_schema(value: Any, schema: dict[str, Any], root_schema: dict[str, Any], path: str = "$" ) -> list[tuple[str, str]]:
    """Validate the JSON Schema subset used by the checked-in v1 schemas."""
    errors: list[tuple[str, str]] = []
    if "$ref" in schema:
        target = _resolve_local_ref(root_schema, schema["$ref"])
        if target is None:
            return [("schema_definition", f"Unresolvable schema reference {schema['$ref']}")]
        return validate_against_schema(value, target, root_schema, path)

    expected_type = schema.get("type")
    if expected_type is not None:
        types = expected_type if isinstance(expected_type, list) else [expected_type]
        if not any(_schema_type_ok(value, item) for item in types):
            return [("invalid_type", f"{path} must have type {' or '.join(types)}")]

    if "const" in schema and value != schema["const"]:
        errors.append(("invalid_value", f"{path} must equal {schema['const']!r}"))
    if "enum" in schema and value not in schema["enum"]:
        errors.append(("invalid_enum", f"{path} must be one of {schema['enum']!r}"))

    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(("missing_or_empty", f"{path} is shorter than minLength"))
        if "format" in schema and value:
            fmt = schema["format"]
            try:
                if fmt == "date":
                    date.fromisoformat(value)
                elif fmt == "date-time":
                    datetime.fromisoformat(value.replace("Z", "+00:00"))
                elif fmt == "uri":
                    parsed = urlparse(value)
                    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                        raise ValueError
            except ValueError:
                errors.append(("invalid_format", f"{path} is not a valid {fmt}"))

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(("invalid_value", f"{path} must be >= {schema['minimum']}"))
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(("invalid_value", f"{path} must be <= {schema['maximum']}"))

    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(("missing_or_empty", f"{path} has fewer items than minItems"))
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True, ensure_ascii=False) for x in value}) != len(value):
            errors.append(("duplicate_item", f"{path} must contain unique items"))
        if "items" in schema:
            for index, item in enumerate(value):
                errors.extend(validate_against_schema(item, schema["items"], root_schema, f"{path}[{index}]"))

    if isinstance(value, dict):
        for required in schema.get("required", []):
            if required not in value:
                errors.append(("missing_required_field", f"{path}.{required} is required"))
        properties = schema.get("properties", {})
        for key, child in value.items():
            if key in properties:
                errors.extend(validate_against_schema(child, properties[key], root_schema, f"{path}.{key}"))
            elif schema.get("additionalProperties") is False:
                errors.append(("unexpected_field", f"{path}.{key} is not allowed by the schema"))
    return errors


def _finding(severity: str, category: str, path: Path, message: str, example_id: str | None = None) -> Finding:
    return Finding(severity, category, str(path), message, example_id)


def _check_source_metadata(record: dict[str, Any], path: Path, example_id: str | None, add) -> None:
    sources = record.get("source")
    if not isinstance(sources, list):
        return
    ids: set[str] = set()
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            continue
        source_id = source.get("source_id")
        if isinstance(source_id, str):
            if source_id in ids:
                add("error", "source_metadata", f"Duplicate source_id {source_id!r} in one record", example_id)
            ids.add(source_id)
        reuse = source.get("reuse_status")
        if isinstance(reuse, str) and reuse in BLOCKED_REUSE_STATES:
            add("warning", "provenance_blocked", f"source[{index}] reuse_status={reuse!r}; rights are not established", example_id)
        url = source.get("url")
        if url not in (None, ""):
            parsed = urlparse(url) if isinstance(url, str) else None
            if not parsed or parsed.scheme not in {"http", "https"} or not parsed.netloc:
                add("error", "source_metadata", f"source[{index}].url is not an absolute HTTP(S) URL", example_id)
        license_url = source.get("license_url")
        if license_url not in (None, ""):
            parsed = urlparse(license_url) if isinstance(license_url, str) else None
            if not parsed or parsed.scheme not in {"http", "https"} or not parsed.netloc:
                add("error", "source_metadata", f"source[{index}].license_url is not an absolute HTTP(S) URL", example_id)
        access_date = source.get("access_date")
        if access_date not in (None, ""):
            try:
                date.fromisoformat(access_date)
            except (TypeError, ValueError):
                add("error", "source_metadata", f"source[{index}].access_date must be YYYY-MM-DD or null", example_id)


def _check_a(record: dict[str, Any], path: Path, add) -> None:
    example_id = record.get("example_id") if isinstance(record.get("example_id"), str) else None
    context = record.get("context")
    abbreviation = record.get("abbreviation")
    span = record.get("abbreviation_span")
    if isinstance(context, str) and isinstance(abbreviation, str) and isinstance(span, dict):
        start, end = span.get("start"), span.get("end")
        if not isinstance(start, int) or isinstance(start, bool) or not isinstance(end, int) or isinstance(end, bool):
            add("error", "invalid_span", "abbreviation_span offsets must be integers", example_id)
        elif start < 0 or end <= start or end > len(context):
            add("error", "invalid_span", "abbreviation_span must be a non-empty in-bounds half-open span", example_id)
        elif context[start:end] != abbreviation:
            add("error", "invalid_span", "context[abbreviation_span] does not equal the exact abbreviation", example_id)

    sources = record.get("source") if isinstance(record.get("source"), list) else []
    source_ids = {item.get("source_id") for item in sources if isinstance(item, dict) and isinstance(item.get("source_id"), str)}
    candidates = record.get("candidate_meanings", [])
    for index, candidate in enumerate(candidates if isinstance(candidates, list) else []):
        if not isinstance(candidate, dict):
            continue
        missing = set(candidate.get("source_ids", [])) - source_ids
        if missing:
            add("error", "source_reference", f"candidate_meanings[{index}] references missing source IDs: {sorted(missing)}", example_id)

    source_label = record.get("original_source_label")
    source_label_source_id = record.get("original_source_label_source_id")
    if source_label is not None and source_label_source_id not in source_ids:
        add("error", "source_reference", "original_source_label_source_id must refer to an entry in source", example_id)

    ambiguity = record.get("ambiguity_status")
    resolution = record.get("resolution_status")
    meaning = record.get("verified_meaning")
    resolved = record.get("resolved_instruction")
    if resolution == "resolved":
        if ambiguity != "clear_in_context":
            add("error", "unsafe_abbreviation_resolution", "Only clear_in_context records may have resolution_status=resolved", example_id)
        if not isinstance(meaning, str) or not meaning.strip():
            add("error", "unsafe_abbreviation_resolution", "A resolved record requires verified_meaning", example_id)
        if not isinstance(resolved, str) or not resolved:
            add("error", "unsafe_abbreviation_resolution", "A resolved record requires resolved_instruction", example_id)
        elif isinstance(context, str) and isinstance(span, dict) and isinstance(span.get("start"), int) and isinstance(span.get("end"), int) and isinstance(meaning, str):
            start, end = span["start"], span["end"]
            if 0 <= start < end <= len(context):
                expected = context[:start] + meaning + context[end:]
                if resolved != expected:
                    add("error", "instruction_not_preserved", "resolved_instruction must equal the original context with only the target abbreviation replaced by verified_meaning", example_id)
        candidate_values = {c.get("meaning") for c in candidates if isinstance(c, dict) and isinstance(c.get("meaning"), str)} if isinstance(candidates, list) else set()
        if meaning not in candidate_values:
            add("error", "source_reference", "verified_meaning must match a sourced candidate_meaning", example_id)
    elif resolution == "abstain_for_human_review":
        if ambiguity == "clear_in_context":
            add("error", "unsafe_abbreviation_resolution", "An abstention cannot be marked clear_in_context", example_id)
        if meaning is not None or resolved is not None:
            add("error", "unsafe_abbreviation_resolution", "An abstention must leave verified_meaning and resolved_instruction null", example_id)
    if record.get("validation_status") != "human_validated":
        add("warning", "review_pending", f"validation_status={record.get('validation_status')!r}; not human validated", example_id)
    review = record.get("review")
    if record.get("validation_status") == "human_validated" and isinstance(review, dict) and (not review.get("reviewer_role") or not review.get("reviewed_at")):
        add("error", "review_metadata", "human_validated requires reviewer_role and reviewed_at", example_id)
    _check_source_metadata(record, path, example_id, add)


def _check_b(record: dict[str, Any], path: Path, add) -> None:
    example_id = record.get("example_id") if isinstance(record.get("example_id"), str) else None
    text = record.get("source_text")
    facts = record.get("critical_clinical_facts")
    fact_categories: set[str] = set()
    fact_ids: set[str] = set()
    covered_spans: list[tuple[int, int]] = []
    output_fact_checks: list[tuple[str, str]] = []
    if isinstance(facts, list) and isinstance(text, str):
        for index, fact in enumerate(facts):
            if not isinstance(fact, dict):
                continue
            fact_id = fact.get("fact_id")
            if isinstance(fact_id, str):
                if fact_id in fact_ids:
                    add("error", "duplicate_fact_id", f"Duplicate fact_id {fact_id!r}", example_id)
                fact_ids.add(fact_id)
            category = fact.get("category")
            if isinstance(category, str):
                fact_categories.add(category)
            span = fact.get("source_span")
            if not isinstance(span, dict):
                continue
            start, end, span_text = span.get("start"), span.get("end"), span.get("text")
            if not isinstance(start, int) or isinstance(start, bool) or not isinstance(end, int) or isinstance(end, bool):
                continue
            if start < 0 or end <= start or end > len(text):
                add("error", "invalid_span", f"critical_clinical_facts[{index}].source_span is empty or out of bounds", example_id)
            elif text[start:end] != span_text:
                add("error", "invalid_span", f"critical_clinical_facts[{index}].source_span.text does not match source_text", example_id)
            else:
                covered_spans.append((start, end))
                required_outputs = fact.get("required_in_outputs", [])
                value = fact.get("canonical_value") or span_text
                if isinstance(value, str) and isinstance(required_outputs, list):
                    output_fact_checks.extend((target, value) for target in required_outputs if target in {"simple_english", "bengali"})

        uncovered_numbers = [m.group(0) for m in NUMBER_RE.finditer(text) if not any(a <= m.start() and b >= m.end() for a, b in covered_spans)]
        if uncovered_numbers:
            add("warning", "possible_missing_fact", f"Numeric source tokens are not covered by fact spans: {uncovered_numbers}; heuristic only", example_id)
        if NEGATION_RE.search(text) and not (fact_categories & {"negation", "restriction"}):
            add("warning", "possible_missing_fact", "Source contains an English negation/restriction cue without a negation or restriction fact; heuristic only", example_id)

    for output_key, expected in output_fact_checks:
        output = record.get(output_key)
        if isinstance(output, str) and output.strip() and expected.casefold() not in output.casefold():
            add("warning", "possible_fact_omission", f"Fact value {expected!r} is not found verbatim in {output_key}; translation/normalization may explain this, so human comparison is required", example_id)

    statuses = [record.get("clinical_validation_status"), record.get("english_validation_status"), record.get("bengali_validation_status"), record.get("fact_inventory_status")]
    outputs = [record.get("simple_english"), record.get("bengali")]
    if any(isinstance(s, str) and s in {"blocked_source_issue", "rejected", "needs_correction"} for s in statuses):
        state = "blocked, rejected, or needs correction"
    elif any(s != "human_validated" for s in statuses):
        state = "pending or incomplete review"
    else:
        state = "all review statuses marked human_validated"
    if state != "all review statuses marked human_validated":
        add("warning", "review_pending", state, example_id)
    if state == "all review statuses marked human_validated" and any(not isinstance(value, str) or not value.strip() for value in outputs):
        add("error", "review_status_consistency", "Human-validated Task B outputs must contain both language strings", example_id)
    raw_flags = record.get("issue_flags", [])
    flags = {item for item in raw_flags if isinstance(item, str)} if isinstance(raw_flags, list) else set()
    if flags & {"ambiguous_source", "contradictory_source", "incomplete_source"} and any(isinstance(value, str) and value.strip() for value in outputs):
        add("error", "blocked_source_output", "Ambiguous, contradictory, or incomplete source has a rewrite; resolve/clear the source issue before drafting", example_id)
    _check_source_metadata(record, path, example_id, add)


def _seed_findings(record: dict[str, Any], kind: str, path: Path) -> list[Finding]:
    findings: list[Finding] = []
    seed_id = record.get("seed_id") if isinstance(record.get("seed_id"), str) else None
    required = {"seed_id", "abbreviation", "verified_meaning", "source"} if kind == "seed-a" else {"seed_id", "source_instruction", "source"}
    for name in sorted(required - record.keys()):
        findings.append(_finding("error", "missing_required_field", path, f"Seed input missing required field {name!r}", seed_id))
    if not isinstance(seed_id, str) or not seed_id.strip():
        findings.append(_finding("error", "missing_or_empty", path, "seed_id must be a non-empty string", seed_id))
    source = record.get("source")
    if not isinstance(source, dict) or not source.get("name"):
        findings.append(_finding("error", "source_metadata", path, "Seed source must be an object with a non-empty name", seed_id))
    elif not source.get("reuse_status"):
        findings.append(_finding("warning", "provenance_blocked", path, "Seed source has no reuse_status; source rights are not established", seed_id))
    if kind == "seed-a" and record.get("verified_meaning") and not record.get("pilot_context"):
        findings.append(_finding("warning", "seed_incomplete", path, "Abbreviation seed has no pilot_context", seed_id))
    if kind == "seed-b" and ("pilot_simple_english" not in record or "pilot_bengali" not in record):
        findings.append(_finding("warning", "seed_incomplete", path, "Discharge seed lacks one or both pilot draft fields", seed_id))
    findings.append(_finding("warning", "not_final_task_schema", path, f"{kind} is an input seed format, not a v1.0.0 task record; it is not training data", seed_id))
    return findings


def _normalize_source_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def audit_files(inputs: list[tuple[Path, str]]) -> AuditResult:
    """Audit a list of (path, kind) pairs; kinds: task-a, task-b, seed-a, seed-b."""
    file_results: list[FileResult] = []
    all_findings: list[Finding] = []
    seen_record_ids: dict[str, tuple[str, int]] = {}
    seen_seed_ids: dict[str, tuple[str, int]] = {}
    duplicate_groups: dict[str, list[tuple[str, str, str, int]]] = defaultdict(list)
    source_texts: dict[tuple[str, str], tuple[str, int]] = {}

    for path, kind in inputs:
        result = FileResult(str(path), kind)
        file_results.append(result)
        if kind not in {"task-a", "task-b", "seed-a", "seed-b"}:
            result.findings.append(_finding("error", "input_configuration", path, f"Unknown input kind {kind!r}"))
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError as error:
            finding = _finding("error", "file_read", path, f"Cannot read file: {error}")
            result.findings.append(finding)
            all_findings.append(finding)
            continue

        for line_number, line in enumerate(lines, 1):
            if not line.strip():
                continue
            result.lines_seen += 1
            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                result.findings.append(_finding("error", "malformed_json", path, f"Line {line_number}: {error.msg} at column {error.colno}"))
                result.invalid_records += 1
                continue
            result.parsed_records += 1
            if not isinstance(record, dict):
                result.findings.append(_finding("error", "invalid_type", path, f"Line {line_number}: each JSONL record must be an object"))
                result.invalid_records += 1
                continue

            local_findings: list[Finding] = []

            def add(severity: str, category: str, message: str, example_id: str | None = None) -> None:
                local_findings.append(_finding(severity, category, path, f"Line {line_number}: {message}", example_id))

            if kind in {"task-a", "task-b"}:
                schema = TASK_SCHEMAS[kind]
                for category, message in validate_against_schema(record, schema, schema):
                    add("error", category, message, record.get("example_id") if isinstance(record.get("example_id"), str) else None)
                if kind == "task-a":
                    _check_a(record, path, add)
                    source_text = record.get("context")
                else:
                    _check_b(record, path, add)
                    source_text = record.get("source_text")

                example_id = record.get("example_id")
                if isinstance(example_id, str) and example_id.strip():
                    if example_id in seen_record_ids:
                        old_path, old_line = seen_record_ids[example_id]
                        add("error", "duplicate_id", f"example_id {example_id!r} already appeared at {old_path}:{old_line}", example_id)
                    else:
                        seen_record_ids[example_id] = (str(path), line_number)

                if isinstance(source_text, str) and source_text.strip():
                    fingerprint = _normalize_source_text(source_text)
                    key = (kind, fingerprint)
                    if key in source_texts:
                        old_path, old_line = source_texts[key]
                        add("warning", "duplicate_source_text", f"Normalized source text duplicates {old_path}:{old_line}; clinical differences must be reviewed", example_id if isinstance(example_id, str) else None)
                    else:
                        source_texts[key] = (str(path), line_number)

                group_id = record.get("duplicate_group_id")
                if isinstance(group_id, str) and group_id.strip():
                    if kind == "task-a":
                        lineage = record.get("source_lineage", {})
                        lineage_key = f"{lineage.get('dataset')}:{lineage.get('record_id')}" if isinstance(lineage, dict) else "invalid"
                    else:
                        sources = record.get("source", [])
                        lineage_key = ",".join(sorted(s.get("source_id", "") for s in sources if isinstance(s, dict)))
                    duplicate_groups[group_id].append((kind, lineage_key, str(path), line_number))
            else:
                seed_id = record.get("seed_id")
                local_findings.extend(_seed_findings(record, kind, path))
                seed_source = record.get("source")
                if not isinstance(seed_source, dict) or not isinstance(seed_source.get("reuse_status"), str) or seed_source.get("reuse_status") in BLOCKED_REUSE_STATES:
                    result.provenance_rows.append((str(seed_id or "<missing-seed-id>"), str(seed_source.get("name", "<missing-source>") if isinstance(seed_source, dict) else "<missing-source>"), str(seed_source.get("reuse_status", "missing") if isinstance(seed_source, dict) else "missing")))
                if isinstance(seed_id, str) and seed_id.strip():
                    if seed_id in seen_seed_ids:
                        old_path, old_line = seen_seed_ids[seed_id]
                        add("error", "duplicate_id", f"seed_id {seed_id!r} already appeared at {old_path}:{old_line}", seed_id)
                    else:
                        seen_seed_ids[seed_id] = (str(path), line_number)

            result.findings.extend(local_findings)
            if any(f.severity == "error" for f in local_findings):
                result.invalid_records += 1
            else:
                result.valid_records += 1

            if kind in {"task-a", "task-b"}:
                example_id = record.get("example_id")
                if kind == "task-a":
                    statuses = [("validation_status", record.get("validation_status"))]
                else:
                    statuses = [(key, record.get(key)) for key in ("clinical_validation_status", "english_validation_status", "bengali_validation_status", "fact_inventory_status")]
                for status_name, status in statuses:
                    if status is not None and status != "human_validated":
                        result.review_rows.append((str(example_id), f"{status_name}={status}"))
                for source in record.get("source", []) if isinstance(record.get("source"), list) else []:
                    if isinstance(source, dict):
                        reuse_status = source.get("reuse_status")
                        if not isinstance(reuse_status, str) or reuse_status in BLOCKED_REUSE_STATES:
                            result.provenance_rows.append((str(example_id), str(source.get("source_id", "<missing-source-id>")), str(reuse_status or "missing")))
                if not isinstance(record.get("source"), list) or not record.get("source"):
                    result.provenance_rows.append((str(example_id), "<missing-or-invalid-source>", "missing"))

        all_findings.extend(result.findings)

    group_findings: list[Finding] = []
    for group_id, entries in duplicate_groups.items():
        if len(entries) > 1:
            kinds = {item[0] for item in entries}
            lineage_keys = {item[1] for item in entries}
            if len(kinds) > 1 or len(lineage_keys) > 1:
                first_path, first_line = entries[0][2], entries[0][3]
                group_findings.append(_finding("warning", "duplicate_group_inconsistency", Path(first_path), f"duplicate_group_id {group_id!r} spans task kinds or source lineage groups: {entries}"))
    all_findings.extend(group_findings)
    if group_findings:
        file_results[0].findings.extend(group_findings)

    for result in file_results:
        # Counts are per parsed object: global duplicate errors must affect the file record's validity too.
        error_lines = {f.message.split(":", 1)[0] for f in result.findings if f.severity == "error"}
        if error_lines:
            result.invalid_records = min(result.lines_seen, max(result.invalid_records, len(error_lines)))
            result.valid_records = max(0, result.parsed_records - result.invalid_records)

    return AuditResult(file_results, all_findings)


def render_report(audit: AuditResult, report_path: Path) -> str:
    errors = [f for f in audit.findings if f.severity == "error"]
    warnings = [f for f in audit.findings if f.severity == "warning"]
    error_counts = Counter(f.category for f in errors)
    warning_counts = Counter(f.category for f in warnings)
    lines = [
        "# ClinicalNote AI — Dataset Validation Audit",
        "",
        "**Validator:** audit-only schema validator v1  ",
        "**Schema version:** 1.0.0  ",
        "**Generated:** 2026-12-01  ",
        "**Disposition:** Read-only audit. This report does not approve examples, change statuses, establish source permissions, or establish clinical safety.",
        "",
        "## Files inspected",
        "",
        "| File | Role | Lines/records inspected | Parsed JSON objects | Passed applicable checks | Invalid |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for result in audit.files:
        lines.append(f"| `{result.path}` | `{result.kind}` | {result.lines_seen} | {result.parsed_records} | {result.valid_records} | {result.invalid_records} |")
    lines.extend([
        "",
        f"Total non-empty JSONL lines inspected: **{audit.records_inspected}**. Parsed objects: **{audit.parsed_records}**. Records passing their applicable checks: **{audit.valid_records}**. Invalid records: **{audit.invalid_records}**.",
        "",
        "Seed files receive only lightweight legacy-input checks, not the final Task A or Task B schema. Their passed count must not be read as approval or final-schema conformance.",
        "",
        "## Findings by category",
        "",
        "| Severity | Category | Count |",
        "|---|---|---:|",
    ])
    for category, count in sorted(error_counts.items()):
        lines.append(f"| Error | `{category}` | {count} |")
    for category, count in sorted(warning_counts.items()):
        lines.append(f"| Warning | `{category}` | {count} |")
    if not errors and not warnings:
        lines.append("| — | No findings | 0 |")
    lines.extend(["", "## Records awaiting review", ""])
    pending: list[tuple[str, str, str]] = []
    for result in audit.files:
        pending.extend((result.path, example_id, status) for example_id, status in result.review_rows)
    if pending:
        lines.extend(["| File | Record ID | Status |", "|---|---|---|"])
        for path, example_id, status in pending:
            lines.append(f"| `{path}` | `{example_id}` | `{status}` |")
    else:
        lines.append("No final task records with review statuses were present.")
    lines.extend(["", "## Provenance / licensing blocks", ""])
    blocked: list[tuple[str, str, str]] = []
    for result in audit.files:
        blocked.extend((result.path, *row) for row in result.provenance_rows)
    if blocked:
        lines.extend(["| File | Record ID | Source ID | Reuse status |", "|---|---|---|---|"])
        for path, record_id, source_id, reuse_status in blocked:
            lines.append(f"| `{path}` | `{record_id}` | `{source_id}` | `{reuse_status}` |")
    else:
        lines.append("No final-record source reuse statuses were available to classify. Missing or invalid provenance is still an error/warning above.")
    lines.extend(["", "## Duplicate findings", ""])
    duplicate_findings = [f for f in audit.findings if f.category in {"duplicate_id", "duplicate_item", "duplicate_source_text", "duplicate_group_inconsistency"}]
    if duplicate_findings:
        for finding in duplicate_findings:
            lines.append(f"- **{finding.severity.upper()} `{finding.category}`** `{finding.path}`: {finding.message}")
    else:
        lines.append("No duplicate IDs, exact source-text duplicates, or duplicate-group inconsistencies detected in the inspected records.")
    lines.extend(["", "## Detailed errors and warnings", ""])
    if audit.findings:
        for finding in audit.findings:
            who = f" ({finding.example_id})" if finding.example_id else ""
            lines.append(f"- **{finding.severity.upper()} `{finding.category}`** `{finding.path}`{who}: {finding.message}")
    else:
        lines.append("No errors or warnings.")
    lines.extend([
        "",
        "## Training eligibility",
        "",
        "**No training eligibility can be established by this audit.** The validator is intentionally non-promoting. Schema validity only means fields and limited cross-field relationships passed checks; it does not establish clinical fidelity, Bengali quality, complete fact extraction, source permission, or reviewer approval. Pending, blocked, rejected, unknown-rights, or schema-invalid records must not be used as training data.",
        "",
        "## Limitations",
        "",
        "- Numeric coverage and English negation checks are heuristics that can miss clinical facts or flag non-clinical numbers. They do not guarantee safety.",
        "- The validator cannot prove a candidate meaning is clinically correct or that an inventory includes every fact. A human reviewer must compare source and outputs.",
        "- Existing seed files are checked against a lightweight seed-input structure, not the final task schema. Existing pilot records are evaluated against schema v1.0.0 and may fail because they predate it.",
        "- No file is corrected or rewritten by this validator.",
        "",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-a", action="append", default=[], metavar="PATH", help="Task A v1 JSONL; repeat for more files")
    parser.add_argument("--task-b", action="append", default=[], metavar="PATH", help="Task B v1 JSONL; repeat for more files")
    parser.add_argument("--seed-a", action="append", default=[], metavar="PATH", help="Raw Task A seed JSONL (read-only seed checks)")
    parser.add_argument("--seed-b", action="append", default=[], metavar="PATH", help="Raw Task B seed JSONL (read-only seed checks)")
    parser.add_argument("--report", type=Path, help="New Markdown report path; existing paths are never overwritten")
    args = parser.parse_args(argv)

    inputs: list[tuple[Path, str]] = []
    inputs.extend((Path(p), "task-a") for p in args.task_a)
    inputs.extend((Path(p), "task-b") for p in args.task_b)
    inputs.extend((Path(p), "seed-a") for p in args.seed_a)
    inputs.extend((Path(p), "seed-b") for p in args.seed_b)
    if not inputs:
        parser.error("Provide at least one --task-a, --task-b, --seed-a, or --seed-b file")

    report_path = args.report
    if report_path is not None and report_path.exists():
        parser.error(f"Report already exists; refusing to overwrite: {report_path}")
    audit = audit_files(inputs)
    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(render_report(audit, report_path), encoding="utf-8", newline="\n")

    print(f"Inspected {audit.records_inspected} non-empty lines; parsed {audit.parsed_records}; passed applicable checks {audit.valid_records}; invalid {audit.invalid_records}.")
    print(f"Errors: {sum(f.severity == 'error' for f in audit.findings)}; warnings: {sum(f.severity == 'warning' for f in audit.findings)}.")
    if report_path:
        print(f"Wrote audit report: {report_path}")
    return 1 if any(f.severity == "error" for f in audit.findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
