# API Documentation

Use the SBOM Validator programmatically in your Python code.

---

## Installation

```bash
pip install sbom-validator-jordan
```

---

## Quick Start

```python
from sbom_validator.validators.spdx import SPDXValidator
from sbom_validator.utils import load_sbom

# Load SBOM
sbom_data, format_type = load_sbom('sbom.json')

# Create validator
validator = SPDXValidator()

# Validate
result = validator.validate(sbom_data, 'sbom.json')

# Check result
print(f"Valid: {result.is_valid}")
print(f"Score: {result.score}/100")
print(f"Grade: {result.grade}")
```

---

## Core Classes

### ValidationResult

Main result object containing all validation information.

```python
from sbom_validator.validators.base import ValidationResult

# Properties
result.file_path          # str: Path to validated file
result.format_type        # str: 'spdx', 'cyclonedx', or 'swid'
result.format_version     # str: Version of format
result.is_valid           # bool: Overall validation status
result.schema_valid       # bool: Schema validation result
result.score              # int: 0-100 compliance score
result.grade              # str: Letter grade (A-F)
result.ntia_elements      # Dict[str, ElementCheck]: NTIA element results
result.quality_checks     # Dict[str, ElementCheck]: Quality check results
result.errors             # List[ValidationIssue]: Validation errors
result.warnings           # List[ValidationIssue]: Validation warnings
result.recommendations    # List[str]: Improvement recommendations
result.metadata           # Dict[str, Any]: SBOM metadata

# Methods
result.get_summary()      # Dict: Summary of results
result.add_error(msg)     # Add error
result.add_warning(msg)   # Add warning
result.add_recommendation(msg)  # Add recommendation
```

### Validators

#### SPDXValidator

```python
from sbom_validator.validators.spdx import SPDXValidator

validator = SPDXValidator()

# Main validation
result = validator.validate(sbom_data, file_path)

# Schema validation only
is_valid, errors = validator.validate_schema(sbom_data)

# Extract components
components = validator.extract_components(sbom_data)

# Extract metadata
metadata = validator.extract_metadata(sbom_data)
```

#### CycloneDXValidator

```python
from sbom_validator.validators.cyclonedx import CycloneDXValidator

validator = CycloneDXValidator()
result = validator.validate(sbom_data, file_path)
```

#### NTIAValidator

```python
from sbom_validator.validators.ntia import NTIAValidator

validator = NTIAValidator()
result = validator.validate(sbom_data, file_path, format_type='spdx')

# Access NTIA element results
for name, element in result.ntia_elements.items():
    print(f"{name}: {element.present} ({element.score}/{element.max_score})")
```

### Report Generator

```python
from sbom_validator.reports.generator import ReportGenerator

generator = ReportGenerator()

# Generate terminal report
terminal_report = generator.generate(result, format_type='terminal')
print(terminal_report)

# Generate JSON report
json_report = generator.generate(result, format_type='json')

# Generate HTML report
html_report = generator.generate(
    result, 
    format_type='html',
    output_path='report.html'
)

# Generate PDF report (requires weasyprint)
pdf_report = generator.generate(
    result,
    format_type='pdf',
    output_path='report.pdf'
)
```

### Utility Functions

```python
from sbom_validator.utils import (
    load_sbom,
    detect_format,
    load_json,
    load_yaml,
    get_nested_value,
    calculate_grade,
    format_timestamp
)

# Load SBOM (auto-detect format)
sbom_data, format_type = load_sbom('sbom.json')

# Detect format
format_type = detect_format('sbom.json')

# Load specific formats
data = load_json('sbom.json')
data = load_yaml('sbom.yaml')

# Get nested values
value = get_nested_value(data, 'packages.0.name', default='unknown')

# Calculate grade
grade = calculate_grade(85)  # Returns 'B'

# Format timestamp
formatted = format_timestamp('2025-01-10T12:00:00Z')
```

---

## Examples

### Example 1: Basic Validation

```python
from sbom_validator.validators.spdx import SPDXValidator
from sbom_validator.utils import load_sbom

def validate_sbom(file_path):
    """Validate an SBOM file."""
    # Load SBOM
    sbom_data, format_type = load_sbom(file_path)
    
    # Select validator
    if format_type == 'spdx':
        validator = SPDXValidator()
    else:
        raise ValueError(f"Unsupported format: {format_type}")
    
    # Validate
    result = validator.validate(sbom_data, file_path)
    
    # Print results
    print(f"Score: {result.score}/100 (Grade: {result.grade})")
    print(f"Valid: {result.is_valid}")
    
    return result

# Usage
result = validate_sbom('sbom.json')
```

### Example 2: Batch Validation

```python
from pathlib import Path
from sbom_validator.validators.spdx import SPDXValidator
from sbom_validator.utils import load_sbom

def validate_directory(directory):
    """Validate all SBOM files in a directory."""
    results = {}
    
    for sbom_file in Path(directory).glob('*.json'):
        try:
            sbom_data, format_type = load_sbom(str(sbom_file))
            validator = SPDXValidator()
            result = validator.validate(sbom_data, str(sbom_file))
            results[sbom_file.name] = result
        except Exception as e:
            print(f"Error validating {sbom_file}: {e}")
    
    return results

# Usage
results = validate_directory('sboms/')
for filename, result in results.items():
    print(f"{filename}: {result.score}/100")
```

### Example 3: Custom Report

```python
from sbom_validator.validators.spdx import SPDXValidator
from sbom_validator.utils import load_sbom

def generate_custom_report(file_path):
    """Generate custom validation report."""
    sbom_data, _ = load_sbom(file_path)
    validator = SPDXValidator()
    result = validator.validate(sbom_data, file_path)
    
    report = {
        'file': result.file_path,
        'score': result.score,
        'grade': result.grade,
        'passed': result.is_valid,
        'missing_elements': [
            name for name, elem in result.ntia_elements.items()
            if not elem.present
        ],
        'recommendation_count': len(result.recommendations),
    }
    
    return report

# Usage
report = generate_custom_report('sbom.json')
print(f"Missing elements: {report['missing_elements']}")
```

### Example 4: Integration with Flask

```python
from flask import Flask, request, jsonify
from sbom_validator.validators.spdx import SPDXValidator
from sbom_validator.utils import load_sbom
import tempfile
import os

app = Flask(__name__)

@app.route('/validate', methods=['POST'])
def validate_endpoint():
    """API endpoint for SBOM validation."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    # Save temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name
    
    try:
        # Validate
        sbom_data, format_type = load_sbom(tmp_path)
        validator = SPDXValidator()
        result = validator.validate(sbom_data, file.filename)
        
        # Return results
        return jsonify({
            'valid': result.is_valid,
            'score': result.score,
            'grade': result.grade,
            'errors': [e.message for e in result.errors],
            'recommendations': result.recommendations
        })
    
    finally:
        os.unlink(tmp_path)

if __name__ == '__main__':
    app.run(debug=True)
```

### Example 5: CLI Integration

```python
import sys
from sbom_validator.validators.spdx import SPDXValidator
from sbom_validator.utils import load_sbom
from sbom_validator.reports.generator import ReportGenerator

def main():
    if len(sys.argv) < 2:
        print("Usage: python validate.py <sbom_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    # Load and validate
    sbom_data, format_type = load_sbom(file_path)
    validator = SPDXValidator()
    result = validator.validate(sbom_data, file_path)
    
    # Generate report
    generator = ReportGenerator()
    report = generator.generate(result, format_type='terminal')
    print(report)
    
    # Exit with appropriate code
    sys.exit(0 if result.is_valid else 1)

if __name__ == '__main__':
    main()
```

### Example 6: Quality Metrics Dashboard

```python
from sbom_validator.validators.spdx import SPDXValidator
from sbom_validator.utils import load_sbom
import json

def collect_metrics(file_paths):
    """Collect validation metrics from multiple SBOMs."""
    metrics = {
        'total': len(file_paths),
        'passed': 0,
        'failed': 0,
        'average_score': 0,
        'grade_distribution': {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0},
        'common_issues': {}
    }
    
    scores = []
    validator = SPDXValidator()
    
    for file_path in file_paths:
        try:
            sbom_data, _ = load_sbom(file_path)
            result = validator.validate(sbom_data, file_path)
            
            scores.append(result.score)
            metrics['grade_distribution'][result.grade] += 1
            
            if result.is_valid:
                metrics['passed'] += 1
            else:
                metrics['failed'] += 1
            
            # Track common issues
            for error in result.errors:
                issue = error.message[:50]  # First 50 chars
                metrics['common_issues'][issue] = \
                    metrics['common_issues'].get(issue, 0) + 1
        
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
    
    if scores:
        metrics['average_score'] = sum(scores) / len(scores)
    
    return metrics

# Usage
files = ['sbom1.json', 'sbom2.json', 'sbom3.json']
metrics = collect_metrics(files)
print(json.dumps(metrics, indent=2))
```

---

## Type Hints

The library uses type hints throughout:

```python
from typing import Dict, List, Any, Tuple, Optional
from sbom_validator.validators.base import ValidationResult

def validate_sbom(
    file_path: str,
    min_score: int = 60
) -> Tuple[ValidationResult, bool]:
    """
    Validate SBOM file.
    
    Args:
        file_path: Path to SBOM file
        min_score: Minimum passing score (0-100)
    
    Returns:
        Tuple of (ValidationResult, passed)
    """
    # Implementation
    pass
```

---

## Error Handling

```python
from sbom_validator.utils import load_sbom
from sbom_validator.validators.spdx import SPDXValidator

try:
    sbom_data, format_type = load_sbom('sbom.json')
except FileNotFoundError:
    print("SBOM file not found")
except ValueError as e:
    print(f"Invalid SBOM format: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")

try:
    validator = SPDXValidator()
    result = validator.validate(sbom_data, 'sbom.json')
except Exception as e:
    print(f"Validation error: {e}")
```

---

## Testing Your Code

```python
import pytest
from sbom_validator.validators.spdx import SPDXValidator

def test_validation():
    """Test SBOM validation."""
    validator = SPDXValidator()
    
    # Test data
    sbom_data = {
        'spdxVersion': 'SPDX-2.3',
        'dataLicense': 'CC0-1.0',
        'SPDXID': 'SPDXRef-DOCUMENT',
        'name': 'Test',
        'creationInfo': {
            'created': '2025-01-10T12:00:00Z',
            'creators': ['Tool: test']
        },
        'packages': []
    }
    
    result = validator.validate(sbom_data, 'test.json')
    
    assert result is not None
    assert result.format_type == 'spdx'
    assert 0 <= result.score <= 100

# Run with: pytest test_my_code.py
```

---

## Performance Considerations

```python
# For large files, consider streaming or chunking
from sbom_validator.utils import load_sbom
import json

def validate_large_sbom(file_path):
    """Validate large SBOM efficiently."""
    # Load in chunks if possible
    with open(file_path) as f:
        sbom_data = json.load(f)  # Or use ijson for streaming
    
    # Validate
    validator = SPDXValidator()
    result = validator.validate(sbom_data, file_path)
    
    return result
```

---

## Best Practices

1. **Always handle exceptions**
2. **Use type hints**
3. **Validate inputs**
4. **Cache results when appropriate**
5. **Use logging instead of print**
6. **Test your integration code**

---

## Logging

```python
import logging
from sbom_validator.validators.spdx import SPDXValidator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_with_logging(file_path):
    """Validate SBOM with logging."""
    logger.info(f"Validating {file_path}")
    
    try:
        validator = SPDXValidator()
        result = validator.validate(sbom_data, file_path)
        logger.info(f"Validation complete. Score: {result.score}")
        return result
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        raise
```

---

## Support

For questions or issues with the API:

- 📧 Email: contact@renasource.jo
- 🐛 Issues: https://github.com/renasource/sbom-validator/issues
- 📖 Docs: https://docs.renasource.jo

---

**Next Steps:**
- Check out the [examples/](../examples/) directory
- Read the [Usage Guide](usage.md)
- Explore the source code on [GitHub](https://github.com/renasource/sbom-validator)
