"""CycloneDX format validator."""
from typing import Dict, List, Any, Tuple
import jsonschema
from sbom_validator.validators.base import ValidationResult, BaseValidator
from sbom_validator.validators.ntia import NTIAValidator
from sbom_validator.utils import get_nested_value


class CycloneDXValidator(BaseValidator):
    """
    Validator for CycloneDX format SBOMs.
    
    Supports:
    - CycloneDX 1.3, 1.4, 1.5 (JSON, XML formats)
    - Schema validation
    - NTIA minimum elements check
    """
    
    def __init__(self):
        """Initialize CycloneDX validator."""
        super().__init__()
        self.ntia_validator = NTIAValidator()
    
    def validate(self, sbom_data: Dict[str, Any], file_path: str) -> ValidationResult:
        """
        Validate CycloneDX SBOM.
        
        Args:
            sbom_data: Parsed CycloneDX data
            file_path: Path to SBOM file
            
        Returns:
            ValidationResult with complete validation details
        """
        # Initialize result
        version = sbom_data.get('specVersion', 'Unknown')
        result = ValidationResult(
            file_path=file_path,
            format_type='cyclonedx',
            format_version=version
        )
        
        # Extract metadata
        result.metadata = self.extract_metadata(sbom_data)
        
        # Validate schema
        schema_valid, schema_errors = self.validate_schema(sbom_data)
        result.schema_valid = schema_valid
        
        for error in schema_errors:
            result.add_error(error)
        
        # If schema is valid, check NTIA elements
        if schema_valid or len(schema_errors) < 5:  # Continue if only minor errors
            ntia_result = self.ntia_validator.validate(sbom_data, file_path, 'cyclonedx')
            result.ntia_elements = ntia_result.ntia_elements
            result.quality_checks = ntia_result.quality_checks
            result.score = ntia_result.score
            result.grade = ntia_result.grade
            result.recommendations = ntia_result.recommendations
        else:
            result.add_error("Too many schema errors to perform NTIA validation")
            result.score = 0
            result.grade = 'F'
        
        # Overall validation status
        result.is_valid = schema_valid and result.score >= 60
        
        return result
    
    def validate_schema(self, sbom_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate CycloneDX data against schema.
        
        Args:
            sbom_data: Parsed CycloneDX data
            
        Returns:
            Tuple of (is_valid, list_of_error_messages)
        """
        errors = []
        
        # Basic structure validation
        if not isinstance(sbom_data, dict):
            return False, ["SBOM data must be a dictionary/object"]
        
        # Check required fields
        if 'bomFormat' not in sbom_data:
            errors.append(
                "Missing required field 'bomFormat'. "
                "CycloneDX documents must specify 'bomFormat': 'CycloneDX'"
            )
        elif sbom_data.get('bomFormat') != 'CycloneDX':
            errors.append(
                f"Invalid bomFormat '{sbom_data.get('bomFormat')}'. "
                f"Must be 'CycloneDX'"
            )
        
        if 'specVersion' not in sbom_data:
            errors.append(
                "Missing required field 'specVersion'. "
                "CycloneDX documents must specify the specification version (e.g., '1.4')"
            )
        
        if 'version' not in sbom_data:
            errors.append(
                "Missing required field 'version'. "
                "CycloneDX documents must have a version number (e.g., 1)"
            )
        
        # Validate metadata
        metadata = sbom_data.get('metadata', {})
        if not isinstance(metadata, dict):
            errors.append("Field 'metadata' must be an object")
        else:
            if 'timestamp' not in metadata:
                errors.append(
                    "Missing 'timestamp' in metadata. "
                    "NTIA requires SBOM creation timestamp."
                )
        
        # Validate components
        components = sbom_data.get('components', [])
        if not isinstance(components, list):
            errors.append("Field 'components' must be an array/list")
        elif len(components) == 0:
            errors.append(
                "No components found in SBOM. "
                "A valid SBOM should describe at least one software component."
            )
        else:
            # Validate individual components
            for idx, comp in enumerate(components):
                if not isinstance(comp, dict):
                    errors.append(f"Component at index {idx} is not a valid object")
                    continue
                
                # Check required component fields
                if 'type' not in comp:
                    errors.append(
                        f"Component at index {idx} missing 'type'. "
                        f"Fix: Add 'type' field (e.g., 'library', 'application')"
                    )
                
                if 'name' not in comp:
                    errors.append(
                        f"Component at index {idx} missing 'name'. "
                        f"NTIA requires all components to have a name."
                    )
                
                if 'bom-ref' not in comp:
                    errors.append(
                        f"Component at index {idx} missing 'bom-ref'. "
                        f"Fix: Add unique 'bom-ref' identifier"
                    )
        
        # Validate dependencies (if present)
        dependencies = sbom_data.get('dependencies')
        if dependencies is not None:
            if not isinstance(dependencies, list):
                errors.append("Field 'dependencies' must be an array/list")
            else:
                for idx, dep in enumerate(dependencies):
                    if not isinstance(dep, dict):
                        errors.append(f"Dependency at index {idx} is not a valid object")
                        continue
                    
                    if 'ref' not in dep:
                        errors.append(
                            f"Dependency at index {idx} missing 'ref'. "
                            f"Each dependency must reference a component."
                        )
        
        return len(errors) == 0, errors
    
    def extract_components(self, sbom_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract components from CycloneDX SBOM.
        
        Args:
            sbom_data: Parsed CycloneDX data
            
        Returns:
            List of component dictionaries
        """
        return sbom_data.get('components', [])
    
    def extract_metadata(self, sbom_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from CycloneDX SBOM.
        
        Args:
            sbom_data: Parsed CycloneDX data
            
        Returns:
            Metadata dictionary
        """
        metadata_section = sbom_data.get('metadata', {})
        
        metadata = {
            'bom_format': sbom_data.get('bomFormat'),
            'spec_version': sbom_data.get('specVersion'),
            'serial_number': sbom_data.get('serialNumber'),
            'version': sbom_data.get('version'),
            'timestamp': metadata_section.get('timestamp'),
            'tools': metadata_section.get('tools', []),
            'authors': metadata_section.get('authors', []),
            'component': metadata_section.get('component'),
            'manufacture': metadata_section.get('manufacture'),
            'supplier': metadata_section.get('supplier'),
            'component_count': len(sbom_data.get('components', [])),
            'dependency_count': len(sbom_data.get('dependencies', [])),
        }
        
        return metadata
