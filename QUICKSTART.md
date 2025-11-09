# Quick Start Guide - SBOM Validator

Get started with the SBOM Validator in 5 minutes!

---

## 1. Installation (30 seconds)

```bash
# Navigate to the project
cd /home/oss-terminator/Renasource/tools/sbom-validator

# Install in development mode
pip install -e .
```

---

## 2. Verify Installation (10 seconds)

```bash
# Check version
sbom-validate --version

# View help
sbom-validate --help
```

Expected output:
```
SBOM Validator v1.0.0
```

---

## 3. Try Example Files (1 minute)

### Test with a perfect SBOM (Score: 100/100)

```bash
sbom-validate examples/valid_spdx.json
```

You should see:
```
Overall Score: 100/100 (Grade: A)
Status: ✓ PASS - Excellent SBOM quality!
```

### Test with an incomplete SBOM (Score: 38/100)

```bash
sbom-validate examples/invalid_spdx.json
```

You should see:
```
Overall Score: 38/100 (Grade: F)
Status: ✗ FAIL - Does not meet minimum requirements
```

### Test CycloneDX format

```bash
sbom-validate examples/valid_cyclonedx.json
```

---

## 4. Generate Reports (1 minute)

### HTML Report

```bash
sbom-validate examples/valid_spdx.json \
  --report html \
  --output my_report.html

# Open in browser
open my_report.html  # macOS
xdg-open my_report.html  # Linux
```

### JSON Report (for CI/CD)

```bash
sbom-validate examples/valid_spdx.json \
  --report json \
  --output report.json

# View with jq
cat report.json | jq '.overall'
```

---

## 5. Validate Your Own SBOM (2 minutes)

### Place your SBOM file

```bash
# Copy your SBOM to the validator directory
cp /path/to/your/sbom.json .
```

### Run validation

```bash
# Auto-detect format
sbom-validate sbom.json

# Or specify format
sbom-validate sbom.json --format spdx
sbom-validate sbom.json --format cyclonedx
```

### Get detailed output

```bash
sbom-validate sbom.json -v
```

---

## 6. Common Commands

### Basic validation
```bash
sbom-validate sbom.json
```

### Strict mode (fail on warnings)
```bash
sbom-validate sbom.json --strict
```

### Set minimum score
```bash
sbom-validate sbom.json --min-score 80
```

### Multiple reports at once
```bash
sbom-validate sbom.json --report json --output report.json && \
sbom-validate sbom.json --report html --output report.html
```

---

## 7. Understanding the Output

### Score Ranges

| Score | Grade | Meaning |
|-------|-------|---------|
| 90-100 | A | Excellent - Production ready |
| 80-89 | B | Very Good - Minor improvements |
| 70-79 | C | Good - Meets requirements |
| 60-69 | D | Acceptable - Needs work |
| 0-59 | F | Fail - Missing critical elements |

### NTIA Elements Checked

✅ **Supplier Name** - Who provides each component  
✅ **Component Name** - Name of each software component  
✅ **Version** - Version of each component  
✅ **Unique Identifiers** - PURL, CPE identifiers  
✅ **Dependencies** - Component relationships  
✅ **Author** - SBOM creator  
✅ **Timestamp** - Creation date/time  

---

## 8. Troubleshooting

### Command not found

```bash
# Use Python module directly
python -m sbom_validator.cli sbom.json
```

### Import errors

```bash
# Reinstall dependencies
pip install -r requirements.txt
pip install -e .
```

### File not found

```bash
# Use absolute path
sbom-validate /full/path/to/sbom.json

# Or navigate to directory first
cd /path/to/sboms
sbom-validate sbom.json
```

---

## 9. Next Steps

### Learn More
- Read the [full documentation](README.md)
- Check the [usage guide](docs/usage.md)
- Explore the [API documentation](docs/api.md)

### Integrate with CI/CD
```yaml
# GitHub Actions example
- name: Validate SBOM
  run: |
    pip install -e .
    sbom-validate sbom.json --min-score 70
```

### Generate SBOM
Use tools like:
- [syft](https://github.com/anchore/syft) for SPDX
- [cdxgen](https://github.com/CycloneDX/cdxgen) for CycloneDX

---

## 10. Get Help

**Documentation:** https://docs.renasource.jo  
**Issues:** https://github.com/renasource/sbom-validator/issues  
**Email:** contact@renasource.jo  

---

## Success! 🎉

You're now ready to validate SBOMs for Jordan's regulatory framework!

**Common Use Cases:**

- ✅ Validate SBOMs before releases
- ✅ Check compliance for government procurement
- ✅ Integrate into CI/CD pipelines
- ✅ Generate reports for stakeholders
- ✅ Improve SBOM quality over time

---

**Made with ❤️ in Jordan 🇯🇴**
