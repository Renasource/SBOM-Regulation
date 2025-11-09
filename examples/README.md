# SBOM Examples

This directory contains sample SBOM files for testing and demonstration purposes.

## Files

### Valid Examples

- **`valid_spdx.json`** - A complete SPDX 2.3 SBOM with all NTIA minimum elements
  - Format: SPDX 2.3 (JSON)
  - Components: 4 packages
  - Dependencies: Fully mapped
  - Expected Score: 95-100/100 (Grade A)

- **`valid_cyclonedx.json`** - A complete CycloneDX 1.4 SBOM
  - Format: CycloneDX 1.4 (JSON)
  - Components: 3 libraries + main application
  - Dependencies: Fully mapped
  - Expected Score: 95-100/100 (Grade A)

### Invalid Examples

- **`invalid_spdx.json`** - An incomplete SPDX SBOM missing key elements
  - Missing: Supplier names, versions, identifiers, licenses
  - Missing: SBOM author (only tool listed)
  - Expected Score: 30-40/100 (Grade F)

## Usage

Test the validator with these examples:

```bash
# Validate a good SBOM
sbom-validate examples/valid_spdx.json

# Validate and generate HTML report
sbom-validate examples/valid_cyclonedx.json --report html --output report.html

# Test with invalid SBOM
sbom-validate examples/invalid_spdx.json

# Verbose mode
sbom-validate examples/valid_spdx.json -v
```

## Creating Your Own Examples

You can use these files as templates for creating your own SBOMs. Make sure to include:

### NTIA Minimum Elements (Required)

1. **Supplier Name** - Who supplies each component
2. **Component Name** - Name of each software component
3. **Version** - Version of each component
4. **Unique Identifiers** - PURL, CPE, or other identifiers
5. **Dependencies** - Relationships between components
6. **Author** - Who created the SBOM
7. **Timestamp** - When the SBOM was created

### Additional Quality Elements (Recommended)

- **Licenses** - License information for components
- **Hashes** - Checksums for integrity verification
- **Download URLs** - Where to obtain components
- **Descriptions** - What each component does

## Jordan Compliance

For Jordan government procurement, your SBOM should score at least **70/100** (Grade C or better).

For optimal compliance and to demonstrate best practices, aim for:
- **90-100/100** (Grade A) - Excellent
- **80-89/100** (Grade B) - Very Good
- **70-79/100** (Grade C) - Good

## Tools for Generating SBOMs

You can generate SBOMs using various tools:

### SPDX Format
- [syft](https://github.com/anchore/syft) - Multi-language SBOM generator
- [scancode-toolkit](https://github.com/nexB/scancode-toolkit) - Comprehensive code scanner
- [tern](https://github.com/tern-tools/tern) - Container SBOM generator

### CycloneDX Format
- [cyclonedx-cli](https://github.com/CycloneDX/cyclonedx-cli) - CLI tools
- [cdxgen](https://github.com/CycloneDX/cdxgen) - Universal SBOM generator
- Language-specific plugins for Maven, NPM, etc.

### Converting Between Formats
- Use the validator's output to check compliance
- Convert using [sbom-utility](https://github.com/CycloneDX/sbom-utility)

## Support

For questions or issues:
- GitHub Issues: https://github.com/renasource/sbom-validator/issues
- Email: contact@renasource.jo
- Documentation: https://docs.renasource.jo
