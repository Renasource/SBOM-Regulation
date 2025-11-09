"""Tests for NTIA validator."""
import json
import pytest
from pathlib import Path
from sbom_validator.validators.ntia import NTIAValidator


@pytest.fixture
def valid_spdx_data():
    """Load valid SPDX example."""
    example_path = Path(__file__).parent.parent / 'examples' / 'valid_spdx.json'
    with open(example_path) as f:
        return json.load(f)


@pytest.fixture
def valid_cyclonedx_data():
    """Load valid CycloneDX example."""
    example_path = Path(__file__).parent.parent / 'examples' / 'valid_cyclonedx.json'
    with open(example_path) as f:
        return json.load(f)


def test_ntia_validator_initialization():
    """Test NTIA validator can be initialized."""
    validator = NTIAValidator()
    assert validator is not None


def test_validate_spdx_ntia_elements(valid_spdx_data):
    """Test NTIA elements validation for SPDX."""
    validator = NTIAValidator()
    result = validator.validate(valid_spdx_data, 'test.json', 'spdx')
    
    assert result is not None
    assert len(result.ntia_elements) == 7
    
    # Check all NTIA elements are present
    assert 'supplier_name' in result.ntia_elements
    assert 'component_name' in result.ntia_elements
    assert 'version' in result.ntia_elements
    assert 'unique_identifier' in result.ntia_elements
    assert 'dependencies' in result.ntia_elements
    assert 'author' in result.ntia_elements
    assert 'timestamp' in result.ntia_elements


def test_validate_cyclonedx_ntia_elements(valid_cyclonedx_data):
    """Test NTIA elements validation for CycloneDX."""
    validator = NTIAValidator()
    result = validator.validate(valid_cyclonedx_data, 'test.json', 'cyclonedx')
    
    assert result is not None
    assert len(result.ntia_elements) == 7


def test_scoring_system(valid_spdx_data):
    """Test scoring calculation."""
    validator = NTIAValidator()
    result = validator.validate(valid_spdx_data, 'test.json', 'spdx')
    
    assert result.score >= 0
    assert result.score <= 100
    assert result.grade in ['A', 'B', 'C', 'D', 'F']


def test_quality_checks(valid_spdx_data):
    """Test additional quality checks."""
    validator = NTIAValidator()
    result = validator.validate(valid_spdx_data, 'test.json', 'spdx')
    
    assert len(result.quality_checks) > 0
    assert 'has_licenses' in result.quality_checks
    assert 'has_hashes' in result.quality_checks


def test_recommendations(valid_spdx_data):
    """Test that recommendations are generated."""
    validator = NTIAValidator()
    result = validator.validate(valid_spdx_data, 'test.json', 'spdx')
    
    assert isinstance(result.recommendations, list)
    assert len(result.recommendations) > 0
