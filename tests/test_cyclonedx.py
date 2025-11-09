"""Tests for CycloneDX validator."""
import json
import pytest
from pathlib import Path
from sbom_validator.validators.cyclonedx import CycloneDXValidator


@pytest.fixture
def valid_cyclonedx_data():
    """Load valid CycloneDX example."""
    example_path = Path(__file__).parent.parent / 'examples' / 'valid_cyclonedx.json'
    with open(example_path) as f:
        return json.load(f)


def test_cyclonedx_validator_initialization():
    """Test CycloneDX validator can be initialized."""
    validator = CycloneDXValidator()
    assert validator is not None


def test_validate_valid_cyclonedx(valid_cyclonedx_data):
    """Test validation of valid CycloneDX SBOM."""
    validator = CycloneDXValidator()
    result = validator.validate(valid_cyclonedx_data, 'test.json')
    
    assert result is not None
    assert result.format_type == 'cyclonedx'
    assert result.score >= 90, f"Expected score >= 90, got {result.score}"
    assert result.grade in ['A', 'B']
    assert result.is_valid is True


def test_schema_validation(valid_cyclonedx_data):
    """Test schema validation."""
    validator = CycloneDXValidator()
    is_valid, errors = validator.validate_schema(valid_cyclonedx_data)
    
    assert len(errors) < 5


def test_extract_components(valid_cyclonedx_data):
    """Test component extraction."""
    validator = CycloneDXValidator()
    components = validator.extract_components(valid_cyclonedx_data)
    
    assert isinstance(components, list)
    assert len(components) == 3


def test_extract_metadata(valid_cyclonedx_data):
    """Test metadata extraction."""
    validator = CycloneDXValidator()
    metadata = validator.extract_metadata(valid_cyclonedx_data)
    
    assert isinstance(metadata, dict)
    assert 'bom_format' in metadata
    assert 'spec_version' in metadata
    assert metadata['component_count'] == 3


def test_missing_required_fields():
    """Test validation with missing required fields."""
    validator = CycloneDXValidator()
    incomplete_data = {
        "components": []
        # Missing all other required fields
    }
    
    is_valid, errors = validator.validate_schema(incomplete_data)
    assert is_valid is False
    assert len(errors) > 0
    assert any('bomFormat' in error for error in errors)
