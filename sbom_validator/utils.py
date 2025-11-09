"""Utility functions for SBOM validation."""
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
from xml.etree import ElementTree as ET


def read_file(file_path: str) -> str:
    """
    Read file content as string.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File content as string
        
    Raises:
        FileNotFoundError: If file doesn't exist
        IOError: If file cannot be read
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    try:
        return path.read_text(encoding='utf-8')
    except Exception as e:
        raise IOError(f"Error reading file {file_path}: {str(e)}")


def load_json(file_path: str) -> Dict[str, Any]:
    """
    Load JSON file.
    
    Args:
        file_path: Path to JSON file
        
    Returns:
        Parsed JSON as dictionary
        
    Raises:
        ValueError: If JSON is invalid
    """
    try:
        content = read_file(file_path)
        return json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in {file_path}: {str(e)}")


def load_yaml(file_path: str) -> Dict[str, Any]:
    """
    Load YAML file.
    
    Args:
        file_path: Path to YAML file
        
    Returns:
        Parsed YAML as dictionary
        
    Raises:
        ValueError: If YAML is invalid
    """
    try:
        content = read_file(file_path)
        return yaml.safe_load(content)
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in {file_path}: {str(e)}")


def load_xml(file_path: str) -> ET.Element:
    """
    Load XML file.
    
    Args:
        file_path: Path to XML file
        
    Returns:
        Parsed XML root element
        
    Raises:
        ValueError: If XML is invalid
    """
    try:
        content = read_file(file_path)
        return ET.fromstring(content)
    except ET.ParseError as e:
        raise ValueError(f"Invalid XML in {file_path}: {str(e)}")


def detect_format(file_path: str) -> str:
    """
    Auto-detect SBOM format by examining file content.
    
    Args:
        file_path: Path to SBOM file
        
    Returns:
        Format string: 'spdx', 'cyclonedx', or 'swid'
        
    Raises:
        ValueError: If format cannot be determined
    """
    try:
        content = read_file(file_path)
        
        # Try to detect by file extension first
        path = Path(file_path)
        ext = path.suffix.lower()
        
        # Check for JSON format
        if ext in ['.json', '.spdx.json', '.cdx.json']:
            try:
                data = json.loads(content)
                
                # Check for SPDX indicators
                if 'spdxVersion' in data or 'SPDXID' in data:
                    return 'spdx'
                
                # Check for CycloneDX indicators
                if 'bomFormat' in data and data.get('bomFormat') == 'CycloneDX':
                    return 'cyclonedx'
                if 'specVersion' in data and 'components' in data:
                    return 'cyclonedx'
                    
            except json.JSONDecodeError:
                pass
        
        # Check for YAML format
        if ext in ['.yaml', '.yml', '.spdx.yaml', '.spdx.yml']:
            try:
                data = yaml.safe_load(content)
                
                # Check for SPDX indicators
                if 'spdxVersion' in data or 'SPDXID' in data:
                    return 'spdx'
                
                # Check for CycloneDX indicators
                if 'bomFormat' in data and data.get('bomFormat') == 'CycloneDX':
                    return 'cyclonedx'
                    
            except yaml.YAMLError:
                pass
        
        # Check for XML format (CycloneDX or SWID)
        if ext in ['.xml', '.cdx.xml', '.swid']:
            try:
                root = ET.fromstring(content)
                
                # Check for CycloneDX namespace
                if 'cyclonedx' in root.tag.lower():
                    return 'cyclonedx'
                
                # Check for SWID namespace
                if 'softwareidentity' in root.tag.lower():
                    return 'swid'
                    
            except ET.ParseError:
                pass
        
        # Check for SPDX tag-value format
        if 'SPDXVersion:' in content or 'SPDXID:' in content:
            return 'spdx'
        
        raise ValueError(
            f"Unable to determine SBOM format for {file_path}. "
            "Supported formats: SPDX (JSON/YAML/Tag-Value), CycloneDX (JSON/XML), SWID (XML)"
        )
        
    except Exception as e:
        if isinstance(e, ValueError):
            raise
        raise ValueError(f"Error detecting format: {str(e)}")


def load_sbom(file_path: str, format_hint: Optional[str] = None) -> Tuple[Dict[str, Any], str]:
    """
    Load SBOM file and return data with detected format.
    
    Args:
        file_path: Path to SBOM file
        format_hint: Optional format hint ('spdx', 'cyclonedx', 'swid', or 'auto')
        
    Returns:
        Tuple of (sbom_data, format_type)
        
    Raises:
        ValueError: If file cannot be loaded or format is unsupported
    """
    # Detect format if not provided
    if not format_hint or format_hint == 'auto':
        detected_format = detect_format(file_path)
    else:
        detected_format = format_hint.lower()
    
    # Load based on file extension
    path = Path(file_path)
    ext = path.suffix.lower()
    
    try:
        if ext in ['.json', '.spdx.json', '.cdx.json']:
            data = load_json(file_path)
        elif ext in ['.yaml', '.yml', '.spdx.yaml', '.spdx.yml']:
            data = load_yaml(file_path)
        elif ext in ['.xml', '.cdx.xml', '.swid']:
            # For XML, return as ElementTree for now
            root = load_xml(file_path)
            data = {'_xml_root': root, '_format': detected_format}
        else:
            # Try JSON first, then YAML
            try:
                data = load_json(file_path)
            except:
                try:
                    data = load_yaml(file_path)
                except:
                    raise ValueError(f"Unsupported file format: {ext}")
        
        return data, detected_format
        
    except Exception as e:
        if isinstance(e, ValueError):
            raise
        raise ValueError(f"Error loading SBOM file: {str(e)}")


def get_nested_value(data: Dict[str, Any], path: str, default: Any = None) -> Any:
    """
    Get nested value from dictionary using dot notation.
    
    Args:
        data: Dictionary to search
        path: Dot-separated path (e.g., 'packages.0.name')
        default: Default value if path not found
        
    Returns:
        Value at path or default
        
    Example:
        >>> data = {'a': {'b': {'c': 123}}}
        >>> get_nested_value(data, 'a.b.c')
        123
    """
    keys = path.split('.')
    value = data
    
    for key in keys:
        if isinstance(value, dict):
            value = value.get(key, default)
        elif isinstance(value, list):
            try:
                idx = int(key)
                value = value[idx] if idx < len(value) else default
            except (ValueError, IndexError):
                return default
        else:
            return default
        
        if value == default:
            return default
    
    return value


def format_timestamp(timestamp: str) -> str:
    """
    Format timestamp to human-readable string.
    
    Args:
        timestamp: ISO 8601 timestamp
        
    Returns:
        Formatted timestamp string
    """
    from dateutil import parser
    try:
        dt = parser.parse(timestamp)
        return dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    except:
        return timestamp


def calculate_grade(score: int) -> str:
    """
    Convert score to letter grade.
    
    Args:
        score: Score value (0-100)
        
    Returns:
        Letter grade (A, B, C, D, F)
    """
    if score >= 90:
        return 'A'
    elif score >= 80:
        return 'B'
    elif score >= 70:
        return 'C'
    elif score >= 60:
        return 'D'
    else:
        return 'F'


def get_color_for_score(score: int) -> str:
    """
    Get color code for score (for terminal output).
    
    Args:
        score: Score value (0-100)
        
    Returns:
        Color name for colorama
    """
    if score >= 90:
        return 'GREEN'
    elif score >= 70:
        return 'YELLOW'
    else:
        return 'RED'
