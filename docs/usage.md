# Usage Guide

Complete guide to using the SBOM Validator.

---

## Table of Contents

1. [Basic Usage](#basic-usage)
2. [Command-Line Options](#command-line-options)
3. [Report Formats](#report-formats)
4. [Validation Modes](#validation-modes)
5. [Use Cases](#use-cases)
6. [Best Practices](#best-practices)

---

## Basic Usage

### Validate a Single File

```bash
sbom-validate sbom.json
```

Output:
```
╔══════════════════════════════════════════════════════════════╗
║              SBOM Validation Report                          ║
╚══════════════════════════════════════════════════════════════╝

File: sbom.json
Format: SPDX 2.3 (JSON)
...
Overall Score: 85/100 (Grade: B)
Status: ✓ PASS
```

### Specify Format

```bash
# Auto-detect (default)
sbom-validate sbom.json

# Explicit format
sbom-validate sbom.json --format spdx
sbom-validate sbom.json --format cyclonedx
```

### Verbose Mode

```bash
sbom-validate sbom.json -v
```

Shows detailed progress:
```
SBOM Validator v1.0.0
Jordan SBOM Regulatory Framework

Loading SBOM file: sbom.json
Detected format: SPDX
Validating SBOM...
Validation complete. Score: 85/100
...
```

---

## Command-Line Options

### Full Options List

```bash
sbom-validate --help
```

### Options Reference

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `SBOM_FILE` | Path | *required* | Path to SBOM file to validate |
| `--format` | Choice | `auto` | SBOM format: spdx, cyclonedx, swid, auto |
| `--report` | Choice | `terminal` | Report format: terminal, json, html, pdf |
| `--output` | Path | None | Output file path for report |
| `--strict` | Flag | False | Fail on warnings (not just errors) |
| `--min-score` | Integer | 60 | Minimum passing score (0-100) |
| `--output-format` | Choice | `text` | Terminal output: text or json |
| `-v, --verbose` | Flag | False | Show detailed output |
| `--fail-on-error` | Flag | True | Exit with error code if validation fails |
| `--version` | Flag | - | Show version and exit |
| `--help` | Flag | - | Show help message |

---

## Report Formats

### 1. Terminal Report (Default)

```bash
sbom-validate sbom.json
```

Features:
- ✅ Colored output
- ✅ Human-readable
- ✅ Immediate feedback
- ✅ Works in CI/CD logs

### 2. JSON Report

```bash
sbom-validate sbom.json --report json
sbom-validate sbom.json --report json --output report.json
```

Output structure:
```json
{
  "validation_date": "2025-01-10T14:30:00",
  "file": "sbom.json",
  "format": {
    "type": "spdx",
    "version": "2.3"
  },
  "overall": {
    "valid": true,
    "score": 85,
    "grade": "B"
  },
  "ntia_elements": { ... },
  "errors": [],
  "warnings": [],
  "recommendations": []
}
```

Perfect for:
- CI/CD automation
- Programmatic processing
- Dashboard integration
- Metrics tracking

### 3. HTML Report

```bash
sbom-validate sbom.json --report html --output report.html
```

Features:
- 🎨 Professional design
- 📊 Visual score card
- 📱 Mobile responsive
- 🖨️ Print-ready

View in browser:
```bash
open report.html  # macOS
xdg-open report.html  # Linux
start report.html  # Windows
```

### 4. PDF Report

```bash
sbom-validate sbom.json --report pdf --output report.pdf
```

**Requirements:** `pip install weasyprint`

Perfect for:
- Official documentation
- Compliance records
- Audit reports
- Stakeholder presentations

---

## Validation Modes

### 1. Standard Mode (Default)

```bash
sbom-validate sbom.json
```

- Validates schema
- Checks NTIA elements
- Warns on missing optional fields
- Passes if score ≥ 60

### 2. Strict Mode

```bash
sbom-validate sbom.json --strict
```

- Fails on warnings (not just errors)
- Higher quality bar
- Recommended for production SBOMs

### 3. Custom Score Threshold

```bash
sbom-validate sbom.json --min-score 80
```

- Set custom minimum score
- Useful for organizational standards
- Jordan government recommends 70+

### 4. CI/CD Mode

```bash
sbom-validate sbom.json --output-format json --fail-on-error
```

- JSON output for parsing
- Non-zero exit code on failure
- Silent operation (no colors)
- Perfect for automation

---

## Use Cases

### Use Case 1: Manual Validation

**Scenario:** Developer wants to check SBOM quality

```bash
sbom-validate sbom.spdx.json -v
```

### Use Case 2: Generate Report for Stakeholders

**Scenario:** Security team needs HTML report for review

```bash
sbom-validate sbom.json \
  --report html \
  --output reports/$(date +%Y%m%d)_sbom_report.html
```

### Use Case 3: CI/CD Pipeline

**Scenario:** Automated validation in GitHub Actions

```yaml
- name: Validate SBOM
  run: |
    sbom-validate sbom.json \
      --output-format json \
      --min-score 70 \
      --fail-on-error
```

### Use Case 4: Batch Processing

**Scenario:** Validate multiple SBOMs

```bash
#!/bin/bash
for sbom in sboms/*.json; do
  echo "Validating: $sbom"
  sbom-validate "$sbom" \
    --report html \
    --output "reports/$(basename $sbom .json).html"
done
```

### Use Case 5: Pre-Commit Hook

**Scenario:** Prevent commits with invalid SBOMs

```bash
#!/bin/bash
# .git/hooks/pre-commit

if [ -f "sbom.json" ]; then
  sbom-validate sbom.json --min-score 70 || {
    echo "❌ SBOM validation failed. Please fix before committing."
    exit 1
  }
fi
```

### Use Case 6: Compliance Check

**Scenario:** Verify Jordan regulatory compliance

```bash
sbom-validate sbom.json \
  --min-score 70 \
  --strict \
  --report pdf \
  --output compliance_report.pdf
```

---

## Best Practices

### 1. Version Control Your SBOMs

```bash
git add sbom.json
git commit -m "Update SBOM for v2.1.0"
```

### 2. Validate Regularly

- After dependency updates
- Before releases
- In CI/CD pipeline
- During security audits

### 3. Set Appropriate Thresholds

| Environment | Min Score | Strict Mode |
|-------------|-----------|-------------|
| Development | 60 | No |
| Staging | 70 | No |
| Production | 80 | Yes |
| Government | 70+ | Yes |

### 4. Automate Report Generation

```bash
# Weekly SBOM validation report
0 9 * * 1 sbom-validate /app/sbom.json --report html --output /reports/weekly_$(date +\%Y\%m\%d).html
```

### 5. Monitor Trends

Track scores over time:
```bash
sbom-validate sbom.json --output-format json | \
  jq '.overall.score' >> scores.log
```

### 6. Document Results

```bash
# Generate comprehensive documentation
sbom-validate sbom.json --report html --output docs/sbom_validation.html -v
```

---

## Examples

### Example 1: Quick Check

```bash
sbom-validate sbom.json
```

### Example 2: Detailed Analysis

```bash
sbom-validate sbom.json -v --report html --output detailed_report.html
```

### Example 3: CI/CD Integration

```bash
sbom-validate sbom.json --output-format json --min-score 70 --fail-on-error > validation.json
```

### Example 4: Multiple Formats

```bash
# Terminal + JSON + HTML
sbom-validate sbom.json && \
sbom-validate sbom.json --report json --output report.json && \
sbom-validate sbom.json --report html --output report.html
```

---

## Interpreting Results

### Score Ranges

- **90-100 (A):** Excellent - Ready for production
- **80-89 (B):** Very Good - Minor improvements possible
- **70-79 (C):** Good - Meets requirements
- **60-69 (D):** Acceptable - Needs improvement
- **0-59 (F):** Fail - Significant issues

### Common Issues and Fixes

| Issue | Fix |
|-------|-----|
| Missing supplier names | Add `supplier` field to each component |
| No version info | Ensure all components have `version` field |
| Missing dependencies | Add relationships/dependencies section |
| No SBOM author | Add creator information to metadata |
| Missing timestamp | Add creation timestamp to document |

---

## Advanced Usage

### Custom Workflows

```bash
# Validate + email report if fails
sbom-validate sbom.json --report html --output report.html || \
  mail -s "SBOM Validation Failed" team@example.com < report.html
```

### Integration with Other Tools

```bash
# Generate SBOM then validate
syft packages dir:. -o spdx-json=sbom.json
sbom-validate sbom.json --min-score 80
```

### Monitoring in Production

```bash
# Health check endpoint validation
curl https://api.example.com/sbom > sbom.json
sbom-validate sbom.json --min-score 70 || alert "SBOM validation failed"
```

---

## Troubleshooting

### Issue: "File not found"

**Solution:**
```bash
# Use absolute path
sbom-validate /full/path/to/sbom.json

# Or navigate to directory
cd /path/to/sboms
sbom-validate sbom.json
```

### Issue: "Unable to determine SBOM format"

**Solution:**
```bash
# Explicitly specify format
sbom-validate sbom.json --format spdx
```

### Issue: "Low score but looks correct"

**Action:**
- Check warnings in verbose mode: `sbom-validate sbom.json -v`
- Review recommendations
- Ensure all NTIA elements present
- Verify data quality (not just presence)

---

## Getting Help

```bash
# Built-in help
sbom-validate --help

# Version info
sbom-validate --version
```

**Need more help?**
- 📧 Email: contact@renasource.jo
- 🐛 Issues: https://github.com/renasource/sbom-validator/issues
- 📖 Docs: https://docs.renasource.jo

---

**Next:** Check out the [API Documentation](api.md) for programmatic usage
