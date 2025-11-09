"""NTIA Minimum Elements validator."""
from typing import Dict, List, Any, Optional
from sbom_validator.validators.base import ValidationResult, ElementCheck, BaseValidator
from sbom_validator.utils import get_nested_value, calculate_grade


# NTIA Minimum Elements weights (total: 100 points)
NTIA_WEIGHTS = {
    'supplier_name': 15,
    'component_name': 15,
    'version': 15,
    'unique_identifier': 10,
    'dependencies': 20,
    'author': 10,
    'timestamp': 15,
}

# Additional quality checks
QUALITY_WEIGHTS = {
    'has_licenses': 5,
    'has_hashes': 5,
    'has_urls': 3,
    'dependency_depth': 7,
}


class NTIAValidator(BaseValidator):
    """
    Validator for NTIA Minimum Elements.
    
    This validator checks for the seven required elements defined by NTIA:
    1. Supplier Name
    2. Component Name
    3. Version of Component
    4. Other Unique Identifiers
    5. Dependency Relationship
    6. Author of SBOM Data
    7. Timestamp
    """
    
    def __init__(self):
        """Initialize NTIA validator."""
        super().__init__()
    
    def validate(self, sbom_data: Dict[str, Any], file_path: str,
                 format_type: str = 'spdx') -> ValidationResult:
        """
        Validate SBOM for NTIA minimum elements.
        
        Args:
            sbom_data: Parsed SBOM data
            file_path: Path to SBOM file
            format_type: SBOM format ('spdx' or 'cyclonedx')
            
        Returns:
            ValidationResult with NTIA compliance details
        """
        result = ValidationResult(
            file_path=file_path,
            format_type=format_type,
        )
        
        # Check each NTIA element
        if format_type == 'spdx':
            result.ntia_elements = self._check_spdx_elements(sbom_data)
            result.quality_checks = self._check_spdx_quality(sbom_data)
        elif format_type == 'cyclonedx':
            result.ntia_elements = self._check_cyclonedx_elements(sbom_data)
            result.quality_checks = self._check_cyclonedx_quality(sbom_data)
        else:
            result.add_error(f"Unsupported format for NTIA validation: {format_type}")
            return result
        
        # Calculate total score
        result.score = self._calculate_score(result.ntia_elements, result.quality_checks)
        result.grade = calculate_grade(result.score)
        result.is_valid = result.score >= 60  # Minimum passing score
        
        # Add recommendations
        self._add_recommendations(result)
        
        return result
    
    def _check_spdx_elements(self, sbom_data: Dict[str, Any]) -> Dict[str, ElementCheck]:
        """Check NTIA elements in SPDX format."""
        elements = {}
        
        # 1. Supplier Name (from packages or creator)
        elements['supplier_name'] = self._check_spdx_supplier(sbom_data)
        
        # 2. Component Name (from packages)
        elements['component_name'] = self._check_spdx_component_name(sbom_data)
        
        # 3. Version (from packages)
        elements['version'] = self._check_spdx_version(sbom_data)
        
        # 4. Unique Identifier (SPDXID or externalRefs)
        elements['unique_identifier'] = self._check_spdx_identifier(sbom_data)
        
        # 5. Dependencies (relationships)
        elements['dependencies'] = self._check_spdx_dependencies(sbom_data)
        
        # 6. Author (creationInfo.creators)
        elements['author'] = self._check_spdx_author(sbom_data)
        
        # 7. Timestamp (creationInfo.created)
        elements['timestamp'] = self._check_spdx_timestamp(sbom_data)
        
        return elements
    
    def _check_spdx_supplier(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check supplier name in SPDX."""
        packages = sbom_data.get('packages', [])
        
        if not packages:
            return ElementCheck(
                present=False,
                value=None,
                score=0,
                max_score=NTIA_WEIGHTS['supplier_name']
            )
        
        # Check if at least one package has supplier
        suppliers = []
        for pkg in packages:
            supplier = pkg.get('supplier')
            if supplier and supplier != 'NOASSERTION':
                suppliers.append(supplier)
        
        if suppliers:
            return ElementCheck(
                present=True,
                value=suppliers[0] if len(suppliers) == 1 else f"{len(suppliers)} suppliers",
                score=NTIA_WEIGHTS['supplier_name'],
                max_score=NTIA_WEIGHTS['supplier_name']
            )
        
        return ElementCheck(
            present=False,
            value=None,
            score=0,
            max_score=NTIA_WEIGHTS['supplier_name']
        )
    
    def _check_spdx_component_name(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check component names in SPDX."""
        packages = sbom_data.get('packages', [])
        
        if not packages:
            return ElementCheck(
                present=False,
                value=None,
                score=0,
                max_score=NTIA_WEIGHTS['component_name']
            )
        
        # Check if all packages have names
        unnamed_count = sum(1 for pkg in packages if not pkg.get('name'))
        
        if unnamed_count == 0:
            return ElementCheck(
                present=True,
                value=f"{len(packages)} components",
                score=NTIA_WEIGHTS['component_name'],
                max_score=NTIA_WEIGHTS['component_name']
            )
        
        # Partial score if some have names
        score = int(NTIA_WEIGHTS['component_name'] * 
                   (len(packages) - unnamed_count) / len(packages))
        
        return ElementCheck(
            present=unnamed_count < len(packages),
            value=f"{len(packages) - unnamed_count}/{len(packages)} named",
            score=score,
            max_score=NTIA_WEIGHTS['component_name']
        )
    
    def _check_spdx_version(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check versions in SPDX."""
        packages = sbom_data.get('packages', [])
        
        if not packages:
            return ElementCheck(
                present=False,
                value=None,
                score=0,
                max_score=NTIA_WEIGHTS['version']
            )
        
        # Check if packages have versions
        unversioned_count = sum(
            1 for pkg in packages 
            if not pkg.get('versionInfo') or pkg.get('versionInfo') == 'NOASSERTION'
        )
        
        if unversioned_count == 0:
            return ElementCheck(
                present=True,
                value=f"All {len(packages)} components versioned",
                score=NTIA_WEIGHTS['version'],
                max_score=NTIA_WEIGHTS['version']
            )
        
        # Partial score
        score = int(NTIA_WEIGHTS['version'] * 
                   (len(packages) - unversioned_count) / len(packages))
        
        return ElementCheck(
            present=unversioned_count < len(packages),
            value=f"{len(packages) - unversioned_count}/{len(packages)} versioned",
            score=score,
            max_score=NTIA_WEIGHTS['version']
        )
    
    def _check_spdx_identifier(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check unique identifiers in SPDX."""
        packages = sbom_data.get('packages', [])
        
        if not packages:
            return ElementCheck(
                present=False,
                value=None,
                score=0,
                max_score=NTIA_WEIGHTS['unique_identifier']
            )
        
        # Check for SPDXID (always present) and externalRefs (PURL, CPE, etc.)
        with_external_refs = sum(
            1 for pkg in packages if pkg.get('externalRefs')
        )
        
        if with_external_refs > 0:
            return ElementCheck(
                present=True,
                value=f"{with_external_refs} with external refs (PURL/CPE)",
                score=NTIA_WEIGHTS['unique_identifier'],
                max_score=NTIA_WEIGHTS['unique_identifier']
            )
        
        # All SPDX packages have SPDXID, so partial score
        return ElementCheck(
            present=True,
            value="SPDXID only (no PURL/CPE)",
            score=NTIA_WEIGHTS['unique_identifier'] // 2,
            max_score=NTIA_WEIGHTS['unique_identifier']
        )
    
    def _check_spdx_dependencies(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check dependencies in SPDX."""
        relationships = sbom_data.get('relationships', [])
        
        if not relationships:
            return ElementCheck(
                present=False,
                value=None,
                score=0,
                max_score=NTIA_WEIGHTS['dependencies']
            )
        
        # Count dependency relationships
        dep_relationships = [
            rel for rel in relationships
            if rel.get('relationshipType') in [
                'DEPENDS_ON', 'DEPENDENCY_OF', 'CONTAINS', 'CONTAINED_BY'
            ]
        ]
        
        if not dep_relationships:
            return ElementCheck(
                present=False,
                value="No dependency relationships",
                score=0,
                max_score=NTIA_WEIGHTS['dependencies']
            )
        
        # Calculate dependency depth
        depth = self._calculate_dependency_depth(relationships)
        
        return ElementCheck(
            present=True,
            value=f"{len(dep_relationships)} relationships ({depth} levels)",
            score=NTIA_WEIGHTS['dependencies'],
            max_score=NTIA_WEIGHTS['dependencies']
        )
    
    def _check_spdx_author(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check SBOM author in SPDX."""
        creators = get_nested_value(sbom_data, 'creationInfo.creators', [])
        
        if not creators:
            return ElementCheck(
                present=False,
                value=None,
                score=0,
                max_score=NTIA_WEIGHTS['author']
            )
        
        # Filter out Tool entries, look for Person or Organization
        authors = [
            c for c in creators
            if isinstance(c, str) and (c.startswith('Person:') or c.startswith('Organization:'))
        ]
        
        if authors:
            return ElementCheck(
                present=True,
                value=authors[0].split(':', 1)[1].strip() if ':' in authors[0] else authors[0],
                score=NTIA_WEIGHTS['author'],
                max_score=NTIA_WEIGHTS['author']
            )
        
        return ElementCheck(
            present=False,
            value=None,
            score=0,
            max_score=NTIA_WEIGHTS['author']
        )
    
    def _check_spdx_timestamp(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check timestamp in SPDX."""
        created = get_nested_value(sbom_data, 'creationInfo.created')
        
        if created:
            return ElementCheck(
                present=True,
                value=created,
                score=NTIA_WEIGHTS['timestamp'],
                max_score=NTIA_WEIGHTS['timestamp']
            )
        
        return ElementCheck(
            present=False,
            value=None,
            score=0,
            max_score=NTIA_WEIGHTS['timestamp']
        )
    
    def _check_cyclonedx_elements(self, sbom_data: Dict[str, Any]) -> Dict[str, ElementCheck]:
        """Check NTIA elements in CycloneDX format."""
        elements = {}
        
        # 1. Supplier Name
        elements['supplier_name'] = self._check_cdx_supplier(sbom_data)
        
        # 2. Component Name
        elements['component_name'] = self._check_cdx_component_name(sbom_data)
        
        # 3. Version
        elements['version'] = self._check_cdx_version(sbom_data)
        
        # 4. Unique Identifier (bom-ref, purl, cpe)
        elements['unique_identifier'] = self._check_cdx_identifier(sbom_data)
        
        # 5. Dependencies
        elements['dependencies'] = self._check_cdx_dependencies(sbom_data)
        
        # 6. Author
        elements['author'] = self._check_cdx_author(sbom_data)
        
        # 7. Timestamp
        elements['timestamp'] = self._check_cdx_timestamp(sbom_data)
        
        return elements
    
    def _check_cdx_supplier(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check supplier in CycloneDX."""
        components = sbom_data.get('components', [])
        
        if not components:
            return ElementCheck(present=False, score=0, 
                              max_score=NTIA_WEIGHTS['supplier_name'])
        
        suppliers = [c.get('supplier', {}).get('name') for c in components 
                    if c.get('supplier', {}).get('name')]
        
        if suppliers:
            return ElementCheck(
                present=True,
                value=suppliers[0] if len(suppliers) == 1 else f"{len(suppliers)} suppliers",
                score=NTIA_WEIGHTS['supplier_name'],
                max_score=NTIA_WEIGHTS['supplier_name']
            )
        
        return ElementCheck(present=False, score=0, 
                          max_score=NTIA_WEIGHTS['supplier_name'])
    
    def _check_cdx_component_name(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check component names in CycloneDX."""
        components = sbom_data.get('components', [])
        
        if not components:
            return ElementCheck(present=False, score=0, 
                              max_score=NTIA_WEIGHTS['component_name'])
        
        unnamed = sum(1 for c in components if not c.get('name'))
        
        if unnamed == 0:
            return ElementCheck(
                present=True,
                value=f"{len(components)} components",
                score=NTIA_WEIGHTS['component_name'],
                max_score=NTIA_WEIGHTS['component_name']
            )
        
        score = int(NTIA_WEIGHTS['component_name'] * 
                   (len(components) - unnamed) / len(components))
        
        return ElementCheck(
            present=unnamed < len(components),
            value=f"{len(components) - unnamed}/{len(components)} named",
            score=score,
            max_score=NTIA_WEIGHTS['component_name']
        )
    
    def _check_cdx_version(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check versions in CycloneDX."""
        components = sbom_data.get('components', [])
        
        if not components:
            return ElementCheck(present=False, score=0, 
                              max_score=NTIA_WEIGHTS['version'])
        
        unversioned = sum(1 for c in components if not c.get('version'))
        
        if unversioned == 0:
            return ElementCheck(
                present=True,
                value=f"All {len(components)} versioned",
                score=NTIA_WEIGHTS['version'],
                max_score=NTIA_WEIGHTS['version']
            )
        
        score = int(NTIA_WEIGHTS['version'] * 
                   (len(components) - unversioned) / len(components))
        
        return ElementCheck(
            present=unversioned < len(components),
            value=f"{len(components) - unversioned}/{len(components)} versioned",
            score=score,
            max_score=NTIA_WEIGHTS['version']
        )
    
    def _check_cdx_identifier(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check identifiers in CycloneDX."""
        components = sbom_data.get('components', [])
        
        if not components:
            return ElementCheck(present=False, score=0, 
                              max_score=NTIA_WEIGHTS['unique_identifier'])
        
        with_purl = sum(1 for c in components if c.get('purl'))
        with_cpe = sum(1 for c in components if c.get('cpe'))
        
        if with_purl > 0 or with_cpe > 0:
            return ElementCheck(
                present=True,
                value=f"{with_purl} PURL, {with_cpe} CPE",
                score=NTIA_WEIGHTS['unique_identifier'],
                max_score=NTIA_WEIGHTS['unique_identifier']
            )
        
        return ElementCheck(
            present=True,
            value="bom-ref only",
            score=NTIA_WEIGHTS['unique_identifier'] // 2,
            max_score=NTIA_WEIGHTS['unique_identifier']
        )
    
    def _check_cdx_dependencies(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check dependencies in CycloneDX."""
        dependencies = sbom_data.get('dependencies', [])
        
        if not dependencies:
            return ElementCheck(present=False, score=0, 
                              max_score=NTIA_WEIGHTS['dependencies'])
        
        total_deps = sum(len(d.get('dependsOn', [])) for d in dependencies)
        
        return ElementCheck(
            present=True,
            value=f"{total_deps} dependency relationships",
            score=NTIA_WEIGHTS['dependencies'],
            max_score=NTIA_WEIGHTS['dependencies']
        )
    
    def _check_cdx_author(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check author in CycloneDX."""
        metadata = sbom_data.get('metadata', {})
        authors = metadata.get('authors', [])
        
        if authors and len(authors) > 0:
            author_name = authors[0].get('name', 'Unknown')
            return ElementCheck(
                present=True,
                value=author_name,
                score=NTIA_WEIGHTS['author'],
                max_score=NTIA_WEIGHTS['author']
            )
        
        return ElementCheck(present=False, score=0, 
                          max_score=NTIA_WEIGHTS['author'])
    
    def _check_cdx_timestamp(self, sbom_data: Dict[str, Any]) -> ElementCheck:
        """Check timestamp in CycloneDX."""
        timestamp = get_nested_value(sbom_data, 'metadata.timestamp')
        
        if timestamp:
            return ElementCheck(
                present=True,
                value=timestamp,
                score=NTIA_WEIGHTS['timestamp'],
                max_score=NTIA_WEIGHTS['timestamp']
            )
        
        return ElementCheck(present=False, score=0, 
                          max_score=NTIA_WEIGHTS['timestamp'])
    
    def _check_spdx_quality(self, sbom_data: Dict[str, Any]) -> Dict[str, ElementCheck]:
        """Check additional quality metrics for SPDX."""
        quality = {}
        packages = sbom_data.get('packages', [])
        
        # License information
        with_licenses = sum(
            1 for pkg in packages 
            if pkg.get('licenseConcluded') or pkg.get('licenseDeclared')
        )
        license_percent = (with_licenses / len(packages) * 100) if packages else 0
        
        quality['has_licenses'] = ElementCheck(
            present=license_percent > 0,
            value=f"{license_percent:.0f}% with licenses",
            score=int(QUALITY_WEIGHTS['has_licenses'] * license_percent / 100),
            max_score=QUALITY_WEIGHTS['has_licenses']
        )
        
        # File hashes
        with_checksums = sum(1 for pkg in packages if pkg.get('checksums'))
        hash_percent = (with_checksums / len(packages) * 100) if packages else 0
        
        quality['has_hashes'] = ElementCheck(
            present=hash_percent > 0,
            value=f"{hash_percent:.0f}% with checksums",
            score=int(QUALITY_WEIGHTS['has_hashes'] * hash_percent / 100),
            max_score=QUALITY_WEIGHTS['has_hashes']
        )
        
        # Download URLs
        with_urls = sum(1 for pkg in packages if pkg.get('downloadLocation'))
        url_percent = (with_urls / len(packages) * 100) if packages else 0
        
        quality['has_urls'] = ElementCheck(
            present=url_percent > 0,
            value=f"{url_percent:.0f}% with URLs",
            score=int(QUALITY_WEIGHTS['has_urls'] * url_percent / 100),
            max_score=QUALITY_WEIGHTS['has_urls']
        )
        
        # Dependency depth
        relationships = sbom_data.get('relationships', [])
        depth = self._calculate_dependency_depth(relationships)
        depth_score = min(depth * 2, QUALITY_WEIGHTS['dependency_depth'])
        
        quality['dependency_depth'] = ElementCheck(
            present=depth > 0,
            value=f"{depth} levels",
            score=depth_score,
            max_score=QUALITY_WEIGHTS['dependency_depth']
        )
        
        return quality
    
    def _check_cyclonedx_quality(self, sbom_data: Dict[str, Any]) -> Dict[str, ElementCheck]:
        """Check additional quality metrics for CycloneDX."""
        quality = {}
        components = sbom_data.get('components', [])
        
        # License information
        with_licenses = sum(1 for c in components if c.get('licenses'))
        license_percent = (with_licenses / len(components) * 100) if components else 0
        
        quality['has_licenses'] = ElementCheck(
            present=license_percent > 0,
            value=f"{license_percent:.0f}% with licenses",
            score=int(QUALITY_WEIGHTS['has_licenses'] * license_percent / 100),
            max_score=QUALITY_WEIGHTS['has_licenses']
        )
        
        # Hashes
        with_hashes = sum(1 for c in components if c.get('hashes'))
        hash_percent = (with_hashes / len(components) * 100) if components else 0
        
        quality['has_hashes'] = ElementCheck(
            present=hash_percent > 0,
            value=f"{hash_percent:.0f}% with hashes",
            score=int(QUALITY_WEIGHTS['has_hashes'] * hash_percent / 100),
            max_score=QUALITY_WEIGHTS['has_hashes']
        )
        
        # External references (URLs)
        with_refs = sum(1 for c in components if c.get('externalReferences'))
        ref_percent = (with_refs / len(components) * 100) if components else 0
        
        quality['has_urls'] = ElementCheck(
            present=ref_percent > 0,
            value=f"{ref_percent:.0f}% with external refs",
            score=int(QUALITY_WEIGHTS['has_urls'] * ref_percent / 100),
            max_score=QUALITY_WEIGHTS['has_urls']
        )
        
        # Dependency depth
        dependencies = sbom_data.get('dependencies', [])
        depth = self._calculate_cdx_dependency_depth(dependencies)
        depth_score = min(depth * 2, QUALITY_WEIGHTS['dependency_depth'])
        
        quality['dependency_depth'] = ElementCheck(
            present=depth > 0,
            value=f"{depth} levels",
            score=depth_score,
            max_score=QUALITY_WEIGHTS['dependency_depth']
        )
        
        return quality
    
    def _calculate_dependency_depth(self, relationships: List[Dict[str, Any]]) -> int:
        """Calculate maximum dependency depth for SPDX."""
        if not relationships:
            return 0
        
        # Build dependency graph
        graph = {}
        for rel in relationships:
            if rel.get('relationshipType') == 'DEPENDS_ON':
                source = rel.get('spdxElementId')
                target = rel.get('relatedSpdxElement')
                if source not in graph:
                    graph[source] = []
                graph[source].append(target)
        
        # Find max depth using DFS
        def dfs(node, visited):
            if node not in graph or node in visited:
                return 0
            visited.add(node)
            max_depth = 0
            for child in graph[node]:
                max_depth = max(max_depth, dfs(child, visited.copy()))
            return max_depth + 1
        
        max_depth = 0
        for node in graph:
            max_depth = max(max_depth, dfs(node, set()))
        
        return max_depth
    
    def _calculate_cdx_dependency_depth(self, dependencies: List[Dict[str, Any]]) -> int:
        """Calculate maximum dependency depth for CycloneDX."""
        if not dependencies:
            return 0
        
        # Build dependency graph
        graph = {}
        for dep in dependencies:
            ref = dep.get('ref')
            depends_on = dep.get('dependsOn', [])
            if ref:
                graph[ref] = depends_on
        
        # Find max depth using DFS
        def dfs(node, visited):
            if node not in graph or node in visited:
                return 0
            visited.add(node)
            max_depth = 0
            for child in graph[node]:
                max_depth = max(max_depth, dfs(child, visited.copy()))
            return max_depth + 1
        
        max_depth = 0
        for node in graph:
            max_depth = max(max_depth, dfs(node, set()))
        
        return max_depth
    
    def _calculate_score(self, ntia_elements: Dict[str, ElementCheck],
                        quality_checks: Dict[str, ElementCheck]) -> int:
        """Calculate overall compliance score."""
        total_score = 0
        
        # Add NTIA element scores
        for element in ntia_elements.values():
            total_score += element.score
        
        # Add quality check scores
        for check in quality_checks.values():
            total_score += check.score
        
        return min(total_score, 100)
    
    def _add_recommendations(self, result: ValidationResult) -> None:
        """Add recommendations based on validation results."""
        # Check missing NTIA elements
        for name, element in result.ntia_elements.items():
            if not element.present:
                result.add_recommendation(
                    f"Add {name.replace('_', ' ')} to meet NTIA requirements"
                )
            elif element.score < element.max_score:
                result.add_recommendation(
                    f"Improve {name.replace('_', ' ')} coverage for better compliance"
                )
        
        # Check quality
        for name, check in result.quality_checks.items():
            if check.score < check.max_score * 0.8:
                result.add_recommendation(
                    f"Consider adding {name.replace('_', ' ')} for improved SBOM quality"
                )
        
        # Overall assessment
        if result.score >= 90:
            result.add_recommendation(
                "Excellent SBOM quality! Meets all requirements for Jordan government procurement"
            )
        elif result.score >= 70:
            result.add_recommendation(
                "Good SBOM compliance. Consider addressing recommendations for optimal quality"
            )
        elif result.score >= 60:
            result.add_recommendation(
                "Minimum requirements met. Additional improvements recommended"
            )
        else:
            result.add_recommendation(
                "SBOM does not meet minimum requirements. Please address missing elements"
            )
