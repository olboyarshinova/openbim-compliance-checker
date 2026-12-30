import json
from pathlib import Path

from compliance_checker.core.findings import Finding


def save_json_report(
    findings: list[Finding],
    output_path: str | Path,
    model_file: str,
    validator_findings: dict[str, list[Finding]] | None = None,
) -> None:
    """Save validation findings as a JSON report."""

    report = {
        "model_file": model_file,
        "total_findings": len(findings),
        "summary": {
            "by_severity": {},
            "by_status": {},
        },
        "validators": {},
        "findings": [],
    }

    for finding in findings:
        severity = finding.severity.value
        status = finding.status.value

        report["summary"]["by_severity"][severity] = (
            report["summary"]["by_severity"].get(severity, 0) + 1
        )

        report["summary"]["by_status"][status] = (
            report["summary"]["by_status"].get(status, 0) + 1
        )

        report["findings"].append({
            "rule_id": finding.rule_id,
            "element_type": finding.element_type,
            "element_name": finding.element_name,
            "global_id": finding.global_id,
            "property_set": finding.property_set,
            "property_name": finding.property_name,
            "status": status,
            "severity": severity,
            "message": finding.message,
            "actual_value": finding.actual_value,
            "expected_value": finding.expected_value,
        })

    if validator_findings is not None:
        for validator_name, validator_results in validator_findings.items():
            report["validators"][validator_name] = {
                "total_findings": len(validator_results),
            }

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            default=str,
        )
