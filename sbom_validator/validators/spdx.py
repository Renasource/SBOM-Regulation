"""SPDX format validator."""
import json
from pathlib import Path
from typing import Dict, List, Any, Tuple
import jsonschema
from sbom_validator.validators.base import ValidationResult, BaseValidator
from sbom_validator.validators.ntia import NTIAValidator
from sbom_validator.utils import get_nested_value


class SPDXValidator(BaseValidator):
    """
    Validator for SPDX format SBOMs.
    
    Supports:
    - SPDX 2.2, 2.3 (JSON, YAML formats)
    - Schema validation
    - NTIA minimum elements check
    """
    
    def __init__(self):
        """Initialize SPDX validator."""
        super().__init__()
        self.ntia_validator = NTIAValidator()
    
    def validate(self, sbom_data: Dict[str, Any], file_path: str) -> ValidationResult:
        """
        Validate SPDX SBOM.
        
        Args:
            sbom_data: Parsed SPDX data
            file_path: Path to SBOM file
            
        Returns:
            ValidationResult with complete validation details
        """
        # Initialize result
        version = sbom_data.get('spdxVersion', 'Unknown')
        result = ValidationResult(
            file_path=file_path,
            format_type='spdx',
            format_version=version.replace('SPDX-', '') if 'SPDX-' in version else version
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
            ntia_result = self.ntia_validator.validate(sbom_data, file_path, 'spdx')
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
        Validate SPDX data against schema.
        
        Args:
            sbom_data: Parsed SPDX data
            
        Returns:
            Tuple of (is_valid, list_of_error_messages)
        """
        errors = []
        
        # Basic structure validation
        if not isinstance(sbom_data, dict):
            return False, ["SBOM data must be a dictionary/object"]
        
        # Check required fields
        required_fields = ['spdxVersion', 'dataLicense', 'SPDXID', 'name', 'creationInfo']
        
        for field in required_fields:
            if field not in sbom_data:
                errors.append(
                    f"Missing required field '{field}'. "
                    f"SPDX documents must include this field."
                )
        
        # Validate spdxVersion
        version = sbom_data.get('spdxVersion', '')
        if version and not version.startswith('SPDX-'):
            errors.append(
                f"Invalid spdxVersion '{version}'. "
                f"Must start with 'SPDX-' (e.g., 'SPDX-2.3')"
            )
        
        # Validate dataLicense
        data_license = sbom_data.get('dataLicense', '')
        if data_license and data_license != 'CC0-1.0':
            errors.append(
                f"Invalid dataLicense '{data_license}'. "
                f"SPDX documents must use 'CC0-1.0'"
            )
        
        # Validate SPDXID format
        spdx_id = sbom_data.get('SPDXID', '')
        if spdx_id and not spdx_id.startswith('SPDXRef-'):
            errors.append(
                f"Invalid SPDXID '{spdx_id}'. "
                f"Must start with 'SPDXRef-' (e.g., 'SPDXRef-DOCUMENT')"
            )
        
        # Validate creationInfo
        creation_info = sbom_data.get('creationInfo', {})
        if isinstance(creation_info, dict):
            if 'created' not in creation_info:
                errors.append(
                    "Missing 'created' field in creationInfo. "
                    "SBOM must have a creation timestamp."
                )
            
            if 'creators' not in creation_info or not creation_info.get('creators'):
                errors.append(
                    "Missing 'creators' field in creationInfo. "
                    "SBOM must specify at least one creator."
                )
        
        # Validate packages
        packages = sbom_data.get('packages', [])
        if not isinstance(packages, list):
            errors.append("Field 'packages' must be an array/list")
        elif len(packages) == 0:
            errors.append(
                "No packages found in SBOM. "
                "A valid SBOM should describe at least one software component."
            )
        else:
            # Validate individual packages
            for idx, pkg in enumerate(packages):
                if not isinstance(pkg, dict):
                    errors.append(f"Package at index {idx} is not a valid object")
                    continue
                
                # Check required package fields
                if 'SPDXID' not in pkg:
                    errors.append(
                        f"Package at index {idx} missing 'SPDXID'. "
                        f"Fix: Add 'SPDXID' field (e.g., 'SPDXRef-Package-{idx}')"
                    )
                
                if 'name' not in pkg:
                    errors.append(
                        f"Package at index {idx} missing 'name'. "
                        f"NTIA requires all components to have a name."
                    )
                
                if 'downloadLocation' not in pkg:
                    errors.append(
                        f"Package at index {idx} missing 'downloadLocation'. "
                        f"Fix: Add download location or use 'NOASSERTION'"
                    )
        
        # Try JSON schema validation if available
        try:
            schema = self._load_spdx_schema(version)
            if schema:
                try:
                    jsonschema.validate(instance=sbom_data, schema=schema)
                except jsonschema.ValidationError as e:
                    # Add schema validation error
                    error_path = '.'.join(str(p) for p in e.path) if e.path else 'root'
                    errors.append(
                        f"Schema validation error at '{error_path}': {e.message}"
                    )
                except jsonschema.SchemaError:
                    pass  # Invalid schema, skip
        except Exception:
            pass  # Schema not available or error loading
        
        return len(errors) == 0, errors
    
    def _load_spdx_schema(self, version: str) -> Dict[str, Any]:
        """Load SPDX JSON schema (simplified for now)."""
        # In a production system, this would load the actual SPDX schema
        # For now, return None to skip schema validation
        return None
    
    def extract_components(self, sbom_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract components/packages from SPDX SBOM.
        
        Args:
            sbom_data: Parsed SPDX data
            
        Returns:
            List of package dictionaries
        """
        return sbom_data.get('packages', [])
    
    def extract_metadata(self, sbom_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from SPDX SBOM.
        
        Args:
            sbom_data: Parsed SPDX data
            
        Returns:
            Metadata dictionary
        """
        creation_info = sbom_data.get('creationInfo', {})
        
        metadata = {
            'document_name': sbom_data.get('name'),
            'document_namespace': sbom_data.get('documentNamespace'),
            'spdx_version': sbom_data.get('spdxVersion'),
            'data_license': sbom_data.get('dataLicense'),
            'spdx_id': sbom_data.get('SPDXID'),
            'created': creation_info.get('created'),
            'creators': creation_info.get('creators', []),
            'license_list_version': creation_info.get('licenseListVersion'),
            'comment': sbom_data.get('comment'),
            'package_count': len(sbom_data.get('packages', [])),
            'relationship_count': len(sbom_data.get('relationships', [])),
        }
        
        return metadata
