"""Tests for SPDX validator."""
import json
import pytest
from pathlib import Path
from sbom_validator.validators.spdx import SPDXValidator


@pytest.fixture
def valid_spdx_data():
    """Load valid SPDX example."""
    example_path = Path(__file__).parent.parent / 'examples' / 'valid_spdx.json'
    with open(example_path) as f:
        return json.load(f)


@pytest.fixture
def invalid_spdx_data():
    """Load invalid SPDX example."""
    example_path = Path(__file__).parent.parent / 'examples' / 'invalid_spdx.json'
    with open(example_path) as f:
        return json.load(f)


def test_spdx_validator_initialization():
    """Test SPDX validator can be initialized."""
    validator = SPDXValidator()
    assert validator is not None


def test_validate_valid_spdx(valid_spdx_data):
    """Test validation of valid SPDX SBOM."""
    validator = SPDXValidator()
    result = validator.validate(valid_spdx_data, 'test.json')
    
    assert result is not None
    assert result.format_type == 'spdx'
    assert result.score >= 90, f"Expected score >= 90, got {result.score}"
    assert result.grade in ['A', 'B']
    assert result.is_valid is True


def test_validate_invalid_spdx(invalid_spdx_data):
    """Test validation of invalid SPDX SBOM."""
    validator = SPDXValidator()
    result = validator.validate(invalid_spdx_data, 'test.json')
    
    assert result is not None
    assert result.format_type == 'spdx'
    assert result.score < 60, f"Expected score < 60, got {result.score}"
    assert result.grade in ['D', 'F']


def test_schema_validation(valid_spdx_data):
    """Test schema validation."""
    validator = SPDXValidator()
    is_valid, errors = validator.validate_schema(valid_spdx_data)
    
    # Should have no errors or only minor warnings
    assert len(errors) < 5


def test_extract_components(valid_spdx_data):
    """Test component extraction."""
    validator = SPDXValidator()
    components = validator.extract_components(valid_spdx_data)
    
    assert isinstance(components, list)
    assert len(components) == 4


def test_extract_metadata(valid_spdx_data):
    """Test metadata extraction."""
    validator = SPDXValidator()
    metadata = validator.extract_metadata(valid_spdx_data)
    
    assert isinstance(metadata, dict)
    assert 'document_name' in metadata
    assert 'spdx_version' in metadata
    assert metadata['package_count'] == 4


def test_missing_required_fields():
    """Test validation with missing required fields."""
    validator = SPDXValidator()
    incomplete_data = {
        "name": "test"
        # Missing all other required fields
    }
    
    is_valid, errors = validator.validate_schema(incomplete_data)
    assert is_valid is False
    assert len(errors) > 0
    assert any('spdxVersion' in error for error in errors)
