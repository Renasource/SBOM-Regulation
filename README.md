# SBOM Validator 🇯🇴

**Official SBOM validation tool for Jordan's regulatory framework**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](.github/workflows/tests.yml)

A production-ready tool for validating Software Bill of Materials (SBOM) files against international standards and Jordan's NTIA minimum elements requirements.

---

## 🌟 Features

- ✅ **Multiple Format Support**
  - SPDX 2.2, 2.3 (JSON, YAML, Tag-Value)
  - CycloneDX 1.3, 1.4, 1.5 (JSON, XML)
  - SWID Tags (basic support)

- ✅ **Comprehensive Validation**
  - Schema validation
  - NTIA minimum elements compliance
  - Additional quality metrics
  - Dependency depth analysis

- ✅ **Flexible Reporting**
  - Colored terminal output
  - JSON export (CI/CD ready)
  - HTML reports (responsive design)
  - PDF reports (optional)

- ✅ **Developer Friendly**
  - Clear error messages with suggestions
  - Auto-format detection
  - Batch processing support
  - Detailed documentation

---

## 📋 NTIA Minimum Elements

This tool validates against the seven required NTIA elements:

1. **Supplier Name** - Who supplies each component
2. **Component Name** - Name of each software component
3. **Version** - Version of each component
4. **Unique Identifiers** - PURL, CPE, or other identifiers
5. **Dependency Relationship** - How components relate to each other
6. **Author of SBOM Data** - Who created the SBOM
7. **Timestamp** - When the SBOM was created

---

## 🚀 Quick Start

### Installation

#### Via pip (Recommended)
```bash
pip install sbom-validator-jordan
```

#### From Source
```bash
git clone https://github.com/renasource/sbom-validator
cd sbom-validator
pip install -e .
```

#### Using Docker
```bash
docker pull renasource/sbom-validator:latest
docker run -v $(pwd):/sboms renasource/sbom-validator sbom.json
```

### Basic Usage

```bash
# Validate an SBOM file
sbom-validate sbom.spdx.json

# Generate HTML report
sbom-validate sbom.json --report html --output report.html

# JSON output for CI/CD
sbom-validate sbom.json --output-format json

# Strict mode (fail on warnings)
sbom-validate sbom.json --strict

# Set minimum passing score
sbom-validate sbom.json --min-score 80

# Verbose output
sbom-validate sbom.json -v
```

---

## 📊 Example Output

### Terminal Report

```
╔══════════════════════════════════════════════════════════════╗
║              SBOM Validation Report                          ║
╚══════════════════════════════════════════════════════════════╝

File: sbom.spdx.json
Format: SPDX 2.3 (JSON)
Date: 2025-01-10 14:30:22

═══════════════════════════════════════════════════════════════

Schema Validation: ✓ PASS

═══════════════════════════════════════════════════════════════

NTIA Minimum Elements:

  ✓ Supplier Name       [15/15] Acme Corporation
  ✓ Component Name      [15/15] 47 components
  ✓ Version             [15/15] All 47 components versioned
  ✓ Unique Identifier   [10/10] 47 with external refs (PURL/CPE)
  ✓ Dependencies        [20/20] 89 relationships (3 levels)
  ✓ SBOM Author         [10/10] Acme Security Team
  ✓ Timestamp           [15/15] 2025-01-10T12:00:00Z

─────────────────────────────────────────────────────────────

Additional Quality Checks:

  ✓ License Information  [5/5]  95% of components have licenses
  ✓ File Hashes         [5/5]  SHA-256 hashes present
  ✓ Download URLs       [3/3]  URLs provided for 89% of components
  ✓ Dependency Depth    [7/7]  3 levels (Good coverage)

═══════════════════════════════════════════════════════════════

Overall Score: 95/100 (Grade: A)
Status: ✓ PASS - Excellent SBOM quality!

═══════════════════════════════════════════════════════════════

Recommendations:
  • Consider adding licenses for remaining 5% of components
  • All requirements met for Jordan government procurement

═══════════════════════════════════════════════════════════════
```

---

## 📖 Documentation

### Command-Line Options

```
Usage: sbom-validate [OPTIONS] SBOM_FILE

Options:
  --format [spdx|cyclonedx|swid|auto]
                                  SBOM format (auto-detect by default)
  --report [terminal|json|html|pdf]
                                  Report format
  --output PATH                   Output file path for report
  --strict                        Fail on warnings
  --min-score INTEGER             Minimum passing score (0-100)
  --output-format [text|json]     Output format for terminal
  -v, --verbose                   Verbose output
  --fail-on-error                 Exit with error code if validation fails
  --version                       Show version and exit
  --help                          Show this message and exit
```

### Scoring System

The validator uses a 100-point scoring system:

| Grade | Score | Description |
|-------|-------|-------------|
| **A** | 90-100 | Excellent - Meets all requirements with high quality |
| **B** | 80-89 | Very Good - Meets requirements with minor improvements needed |
| **C** | 70-79 | Good - Meets minimum requirements |
| **D** | 60-69 | Acceptable - Just meets requirements |
| **F** | 0-59 | Fail - Does not meet minimum requirements |

### Jordan Compliance

For Jordan government procurement and regulatory compliance:

- **Minimum Required:** 60/100 (Grade D)
- **Recommended:** 70/100+ (Grade C or better)
- **Optimal:** 90/100+ (Grade A)

---

## 🎯 Use Cases

### 1. CI/CD Integration

```yaml
# .github/workflows/sbom-validation.yml
name: SBOM Validation

on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Validate SBOM
        run: |
          pip install sbom-validator-jordan
          sbom-validate sbom.json --output-format json --min-score 70
```

### 2. Pre-commit Hook

```bash
#!/bin/bash
# .git/hooks/pre-commit

if [ -f "sbom.json" ]; then
  sbom-validate sbom.json --min-score 70 || exit 1
fi
```

### 3. Batch Validation

```bash
# Validate all SBOM files in a directory
for file in sboms/*.json; do
  sbom-validate "$file" --report html --output "reports/$(basename $file .json).html"
done
```

### 4. Docker Integration

```bash
# Validate SBOM in current directory
docker run -v $(pwd):/sboms renasource/sbom-validator:latest sbom.json

# Generate HTML report
docker run -v $(pwd):/sboms renasource/sbom-validator:latest \
  sbom.json --report html --output /sboms/report.html
```

---

## 🛠️ Development

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/renasource/sbom-validator
cd sbom-validator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements-dev.txt
pip install -e .
```

### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=sbom_validator --cov-report=html

# Run specific test file
pytest tests/test_spdx.py

# Run with verbose output
pytest -v
```

### Code Quality

```bash
# Format code
black sbom_validator tests

# Sort imports
isort sbom_validator tests

# Lint code
flake8 sbom_validator

# Type checking
mypy sbom_validator
```

---

## 📝 Examples

See the [`examples/`](examples/) directory for sample SBOM files:

- [`valid_spdx.json`](examples/valid_spdx.json) - Complete SPDX SBOM (Score: ~95)
- [`valid_cyclonedx.json`](examples/valid_cyclonedx.json) - Complete CycloneDX SBOM (Score: ~95)
- [`invalid_spdx.json`](examples/invalid_spdx.json) - Incomplete SBOM (Score: ~35)

Test with these examples:

```bash
sbom-validate examples/valid_spdx.json
sbom-validate examples/valid_cyclonedx.json
sbom-validate examples/invalid_spdx.json
```

---

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### How to Contribute

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🆘 Support

### Get Help

- **Documentation:** [https://docs.renasource.jo](https://docs.renasource.jo)
- **GitHub Issues:** [https://github.com/renasource/sbom-validator/issues](https://github.com/renasource/sbom-validator/issues)
- **Email:** contact@renasource.jo
- **Website:** [https://renasource.jo](https://renasource.jo)

### Frequently Asked Questions

**Q: What SBOM format should I use?**  
A: Both SPDX and CycloneDX are excellent choices. SPDX is more widely adopted for compliance, while CycloneDX is popular in security contexts.

**Q: How do I generate an SBOM?**  
A: Use tools like [syft](https://github.com/anchore/syft), [cdxgen](https://github.com/CycloneDX/cdxgen), or language-specific tools.

**Q: What's the minimum score for Jordan compliance?**  
A: 60/100, but we recommend aiming for 70+ for government procurement.

**Q: Can I use this in my CI/CD pipeline?**  
A: Yes! Use `--output-format json` and `--fail-on-error` for CI/CD integration.

**Q: Does this tool modify my SBOM files?**  
A: No, it only reads and validates. It never modifies your files.

---

## 🌟 Related Projects

- **[SPDX Tools](https://github.com/spdx/tools)** - Official SPDX tools
- **[CycloneDX](https://cyclonedx.org/)** - CycloneDX specification and tools
- **[Syft](https://github.com/anchore/syft)** - SBOM generation tool
- **[Grype](https://github.com/anchore/grype)** - Vulnerability scanner for SBOMs

---

## 📊 Project Status

- **Status:** Active Development
- **Version:** 1.0.0
- **Last Updated:** January 2025
- **Maintainer:** Renasource Team

---

## 🎉 Acknowledgments

- NTIA Software Component Transparency Initiative
- SPDX Project & Linux Foundation
- CycloneDX Community
- Jordan Ministry of Digital Economy and Entrepreneurship
- All contributors and users

---

## 🇯🇴 About Renasource

Renasource is leading the development of Jordan's SBOM regulatory framework and supporting the country's position as a regional leader in software supply chain security.

**Visit us:** [https://renasource.jo](https://renasource.jo)

---

<div align="center">

**Made with ❤️ in Jordan 🇯🇴**

[Documentation](https://docs.renasource.jo) • [Report Bug](https://github.com/renasource/sbom-validator/issues) • [Request Feature](https://github.com/renasource/sbom-validator/issues)

</div>
