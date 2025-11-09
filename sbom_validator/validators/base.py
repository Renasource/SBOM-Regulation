"""Base validator class and data structures."""
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from enum import Enum


class ValidationStatus(Enum):
    """Validation status enum."""
    PASS = "pass"
    FAIL = "fail"
    WARNING = "warning"


@dataclass
class ValidationIssue:
    """Represents a single validation issue."""
    level: ValidationStatus
    message: str
    field: Optional[str] = None
    line_number: Optional[int] = None
    suggestion: Optional[str] = None


@dataclass
class ElementCheck:
    """Represents the check result for a single NTIA element."""
    present: bool
    value: Optional[Any] = None
    score: int = 0
    max_score: int = 0
    issues: List[ValidationIssue] = field(default_factory=list)


@dataclass
class ValidationResult:
    """
    Comprehensive validation result.
    
    Attributes:
        file_path: Path to validated file
        format_type: Detected SBOM format (spdx, cyclonedx, swid)
        format_version: Format version (e.g., "2.3", "1.4")
        is_valid: Overall validation status
        schema_valid: Schema validation result
        score: Overall compliance score (0-100)
        grade: Letter grade (A-F)
        ntia_elements: NTIA minimum elements check results
        quality_checks: Additional quality check results
        errors: List of errors
        warnings: List of warnings
        recommendations: List of recommendations
        metadata: Additional metadata
    """
    file_path: str
    format_type: str
    format_version: Optional[str] = None
    is_valid: bool = False
    schema_valid: bool = False
    score: int = 0
    grade: str = "F"
    ntia_elements: Dict[str, ElementCheck] = field(default_factory=dict)
    quality_checks: Dict[str, ElementCheck] = field(default_factory=dict)
    errors: List[ValidationIssue] = field(default_factory=list)
    warnings: List[ValidationIssue] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_error(self, message: str, field: Optional[str] = None, 
                  line: Optional[int] = None, suggestion: Optional[str] = None) -> None:
        """Add an error to the result."""
        self.errors.append(ValidationIssue(
            level=ValidationStatus.FAIL,
            message=message,
            field=field,
            line_number=line,
            suggestion=suggestion
        ))
    
    def add_warning(self, message: str, field: Optional[str] = None,
                    line: Optional[int] = None, suggestion: Optional[str] = None) -> None:
        """Add a warning to the result."""
        self.warnings.append(ValidationIssue(
            level=ValidationStatus.WARNING,
            message=message,
            field=field,
            line_number=line,
            suggestion=suggestion
        ))
    
    def add_recommendation(self, message: str) -> None:
        """Add a recommendation to the result."""
        self.recommendations.append(message)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of validation results."""
        return {
            'file': self.file_path,
            'format': f"{self.format_type.upper()} {self.format_version or ''}".strip(),
            'valid': self.is_valid,
            'schema_valid': self.schema_valid,
            'score': self.score,
            'grade': self.grade,
            'errors': len(self.errors),
            'warnings': len(self.warnings),
            'recommendations': len(self.recommendations),
        }


class BaseValidator:
    """Base class for all SBOM validators."""
    
    def __init__(self):
        """Initialize the validator."""
        self.result: Optional[ValidationResult] = None
    
    def validate(self, sbom_data: Dict[str, Any], file_path: str) -> ValidationResult:
        """
        Validate SBOM data.
        
        Args:
            sbom_data: Parsed SBOM data
            file_path: Path to SBOM file
            
        Returns:
            ValidationResult object
        """
        raise NotImplementedError("Subclasses must implement validate method")
    
    def validate_schema(self, sbom_data: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Validate SBOM against schema.
        
        Args:
            sbom_data: Parsed SBOM data
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        raise NotImplementedError("Subclasses must implement validate_schema method")
    
    def extract_components(self, sbom_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract components/packages from SBOM.
        
        Args:
            sbom_data: Parsed SBOM data
            
        Returns:
            List of component dictionaries
        """
        raise NotImplementedError("Subclasses must implement extract_components method")
    
    def extract_metadata(self, sbom_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from SBOM.
        
        Args:
            sbom_data: Parsed SBOM data
            
        Returns:
            Metadata dictionary
        """
        return {}
