"""Report generator for SBOM validation results."""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from colorama import Fore, Style, init as colorama_init
from jinja2 import Template
from sbom_validator.validators.base import ValidationResult
from sbom_validator.utils import calculate_grade, get_color_for_score, format_timestamp


# Initialize colorama for Windows support
colorama_init(autoreset=True)


class ReportGenerator:
    """Generate validation reports in various formats."""
    
    def __init__(self):
        """Initialize report generator."""
        self.template_dir = Path(__file__).parent / 'templates'
    
    def generate(self, result: ValidationResult, format_type: str = 'terminal',
                 output_path: Optional[str] = None) -> str:
        """
        Generate validation report.
        
        Args:
            result: ValidationResult to generate report for
            format_type: Report format ('terminal', 'json', 'html', 'pdf')
            output_path: Optional output file path
            
        Returns:
            Report content as string
        """
        if format_type == 'terminal':
            report = self.generate_terminal_report(result)
        elif format_type == 'json':
            report = self.generate_json_report(result)
        elif format_type == 'html':
            report = self.generate_html_report(result)
        elif format_type == 'pdf':
            report = self.generate_pdf_report(result)
        else:
            raise ValueError(f"Unsupported report format: {format_type}")
        
        # Write to file if output path provided
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(report)
        
        return report
    
    def generate_terminal_report(self, result: ValidationResult) -> str:
        """Generate colored terminal report."""
        lines = []
        
        # Header
        lines.append(self._box_top())
        lines.append(self._box_line("SBOM Validation Report"))
        lines.append(self._box_bottom())
        lines.append("")
        
        # File info
        lines.append(f"File: {Fore.CYAN}{result.file_path}{Style.RESET_ALL}")
        lines.append(f"Format: {Fore.CYAN}{result.format_type.upper()} {result.format_version or ''}{Style.RESET_ALL}".strip())
        lines.append(f"Date: {Fore.CYAN}{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Style.RESET_ALL}")
        lines.append("")
        lines.append(self._separator())
        lines.append("")
        
        # Schema validation
        if result.schema_valid:
            lines.append(f"Schema Validation: {Fore.GREEN}✓ PASS{Style.RESET_ALL}")
        else:
            lines.append(f"Schema Validation: {Fore.RED}✗ FAIL{Style.RESET_ALL}")
            if result.errors:
                lines.append(f"\n{Fore.RED}Errors:{Style.RESET_ALL}")
                for error in result.errors[:5]:  # Show first 5 errors
                    lines.append(f"  • {error.message}")
                if len(result.errors) > 5:
                    lines.append(f"  ... and {len(result.errors) - 5} more errors")
        
        lines.append("")
        lines.append(self._separator())
        lines.append("")
        
        # NTIA Minimum Elements
        lines.append(f"{Fore.YELLOW}NTIA Minimum Elements:{Style.RESET_ALL}")
        lines.append("")
        
        for name, element in result.ntia_elements.items():
            status = f"{Fore.GREEN}✓{Style.RESET_ALL}" if element.present else f"{Fore.RED}✗{Style.RESET_ALL}"
            score_color = Fore.GREEN if element.score == element.max_score else Fore.YELLOW if element.score > 0 else Fore.RED
            label = name.replace('_', ' ').title()
            score_str = f"{score_color}[{element.score}/{element.max_score}]{Style.RESET_ALL}"
            
            value_str = ""
            if element.value:
                value_str = f" {Fore.CYAN}{element.value}{Style.RESET_ALL}"
            
            lines.append(f"  {status} {label:<20} {score_str}{value_str}")
        
        lines.append("")
        lines.append(self._separator("-"))
        lines.append("")
        
        # Additional Quality Checks
        if result.quality_checks:
            lines.append(f"{Fore.YELLOW}Additional Quality Checks:{Style.RESET_ALL}")
            lines.append("")
            
            for name, check in result.quality_checks.items():
                status = f"{Fore.GREEN}✓{Style.RESET_ALL}" if check.present else f"{Fore.RED}✗{Style.RESET_ALL}"
                score_color = Fore.GREEN if check.score == check.max_score else Fore.YELLOW if check.score > 0 else Fore.RED
                label = name.replace('_', ' ').title()
                score_str = f"{score_color}[{check.score}/{check.max_score}]{Style.RESET_ALL}"
                
                value_str = ""
                if check.value:
                    value_str = f" {check.value}"
                
                lines.append(f"  {status} {label:<20} {score_str} {value_str}")
            
            lines.append("")
            lines.append(self._separator())
            lines.append("")
        
        # Overall Score
        score_color = self._get_score_color(result.score)
        grade_color = self._get_grade_color(result.grade)
        
        lines.append(f"{Fore.YELLOW}Overall Score:{Style.RESET_ALL} {score_color}{result.score}/100{Style.RESET_ALL} (Grade: {grade_color}{result.grade}{Style.RESET_ALL})")
        
        # Status
        if result.is_valid:
            lines.append(f"Status: {Fore.GREEN}✓ PASS{Style.RESET_ALL} - {self._get_status_message(result.score)}")
        else:
            lines.append(f"Status: {Fore.RED}✗ FAIL{Style.RESET_ALL} - {self._get_status_message(result.score)}")
        
        lines.append("")
        lines.append(self._separator())
        lines.append("")
        
        # Recommendations
        if result.recommendations:
            lines.append(f"{Fore.YELLOW}Recommendations:{Style.RESET_ALL}")
            for rec in result.recommendations[:5]:  # Show first 5
                lines.append(f"  • {rec}")
            if len(result.recommendations) > 5:
                lines.append(f"  ... and {len(result.recommendations) - 5} more recommendations")
            lines.append("")
            lines.append(self._separator())
        
        return "\n".join(lines)
    
    def generate_json_report(self, result: ValidationResult) -> str:
        """Generate JSON report."""
        report_data = {
            'validation_date': datetime.now().isoformat(),
            'file': result.file_path,
            'format': {
                'type': result.format_type,
                'version': result.format_version,
            },
            'schema_valid': result.schema_valid,
            'overall': {
                'valid': result.is_valid,
                'score': result.score,
                'grade': result.grade,
            },
            'ntia_elements': {
                name: {
                    'present': elem.present,
                    'value': elem.value,
                    'score': elem.score,
                    'max_score': elem.max_score,
                }
                for name, elem in result.ntia_elements.items()
            },
            'quality_checks': {
                name: {
                    'present': check.present,
                    'value': check.value,
                    'score': check.score,
                    'max_score': check.max_score,
                }
                for name, check in result.quality_checks.items()
            },
            'errors': [
                {
                    'message': error.message,
                    'field': error.field,
                    'line': error.line_number,
                    'suggestion': error.suggestion,
                }
                for error in result.errors
            ],
            'warnings': [
                {
                    'message': warning.message,
                    'field': warning.field,
                    'line': warning.line_number,
                    'suggestion': warning.suggestion,
                }
                for warning in result.warnings
            ],
            'recommendations': result.recommendations,
            'metadata': result.metadata,
        }
        
        return json.dumps(report_data, indent=2, ensure_ascii=False)
    
    def generate_html_report(self, result: ValidationResult) -> str:
        """Generate HTML report."""
        template_str = self._get_html_template()
        template = Template(template_str)
        
        return template.render(
            result=result,
            validation_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            get_status_class=self._get_status_class,
            get_grade_class=self._get_grade_class,
        )
    
    def generate_pdf_report(self, result: ValidationResult) -> str:
        """Generate PDF report."""
        # Generate HTML first
        html_content = self.generate_html_report(result)
        
        # Try to convert to PDF using weasyprint
        try:
            from weasyprint import HTML
            from io import BytesIO
            
            pdf_bytes = BytesIO()
            HTML(string=html_content).write_pdf(pdf_bytes)
            return pdf_bytes.getvalue().decode('latin-1')
        except ImportError:
            return "PDF generation requires weasyprint. Install with: pip install weasyprint"
        except Exception as e:
            return f"Error generating PDF: {str(e)}"
    
    def _box_top(self) -> str:
        """Draw box top."""
        return "╔" + "═" * 62 + "╗"
    
    def _box_bottom(self) -> str:
        """Draw box bottom."""
        return "╚" + "═" * 62 + "╝"
    
    def _box_line(self, text: str) -> str:
        """Draw box line with centered text."""
        padding = (62 - len(text)) // 2
        return f"║{' ' * padding}{text}{' ' * (62 - len(text) - padding)}║"
    
    def _separator(self, char: str = "═") -> str:
        """Draw separator line."""
        return char * 63
    
    def _get_score_color(self, score: int) -> str:
        """Get color for score."""
        if score >= 90:
            return Fore.GREEN
        elif score >= 70:
            return Fore.YELLOW
        else:
            return Fore.RED
    
    def _get_grade_color(self, grade: str) -> str:
        """Get color for grade."""
        if grade == 'A':
            return Fore.GREEN
        elif grade in ['B', 'C']:
            return Fore.YELLOW
        else:
            return Fore.RED
    
    def _get_status_message(self, score: int) -> str:
        """Get status message based on score."""
        if score >= 90:
            return "Excellent SBOM quality!"
        elif score >= 80:
            return "Good SBOM compliance"
        elif score >= 70:
            return "Acceptable SBOM quality"
        elif score >= 60:
            return "Minimum requirements met"
        else:
            return "Does not meet minimum requirements"
    
    def _get_status_class(self, present: bool) -> str:
        """Get CSS class for status."""
        return "pass" if present else "fail"
    
    def _get_grade_class(self, grade: str) -> str:
        """Get CSS class for grade."""
        if grade == 'A':
            return "grade-a"
        elif grade == 'B':
            return "grade-b"
        elif grade == 'C':
            return "grade-c"
        elif grade == 'D':
            return "grade-d"
        else:
            return "grade-f"
    
    def _get_html_template(self) -> str:
        """Get HTML report template."""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SBOM Validation Report</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 { font-size: 28px; margin-bottom: 10px; }
        .header p { opacity: 0.9; }
        .content { padding: 30px; }
        .section {
            margin-bottom: 30px;
            padding-bottom: 20px;
            border-bottom: 1px solid #e0e0e0;
        }
        .section:last-child { border-bottom: none; }
        .section h2 {
            font-size: 20px;
            margin-bottom: 15px;
            color: #667eea;
        }
        .info-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .info-item {
            background: #f9f9f9;
            padding: 15px;
            border-radius: 6px;
        }
        .info-item label {
            display: block;
            font-size: 12px;
            text-transform: uppercase;
            color: #999;
            margin-bottom: 5px;
            font-weight: 600;
        }
        .info-item value {
            display: block;
            font-size: 16px;
            color: #333;
            font-weight: 500;
        }
        .score-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 8px;
            text-align: center;
            margin: 20px 0;
        }
        .score-value {
            font-size: 64px;
            font-weight: 700;
            margin: 10px 0;
        }
        .score-label { font-size: 18px; opacity: 0.9; }
        .grade {
            display: inline-block;
            width: 60px;
            height: 60px;
            line-height: 60px;
            border-radius: 50%;
            font-size: 32px;
            font-weight: 700;
            margin: 10px;
            color: white;
        }
        .grade-a { background: #4caf50; }
        .grade-b { background: #8bc34a; }
        .grade-c { background: #ffc107; }
        .grade-d { background: #ff9800; }
        .grade-f { background: #f44336; }
        .elements-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        .elements-table th {
            background: #f5f5f5;
            padding: 12px;
            text-align: left;
            font-weight: 600;
            border-bottom: 2px solid #ddd;
        }
        .elements-table td {
            padding: 12px;
            border-bottom: 1px solid #eee;
        }
        .elements-table tr:hover { background: #f9f9f9; }
        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }
        .status-badge.pass {
            background: #e8f5e9;
            color: #4caf50;
        }
        .status-badge.fail {
            background: #ffebee;
            color: #f44336;
        }
        .progress-bar {
            width: 100%;
            height: 8px;
            background: #e0e0e0;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 5px;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            transition: width 0.3s ease;
        }
        .recommendations {
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px;
            border-radius: 4px;
        }
        .recommendations li {
            margin-left: 20px;
            margin-bottom: 8px;
        }
        .errors {
            background: #ffebee;
            border-left: 4px solid #f44336;
            padding: 15px;
            border-radius: 4px;
        }
        .errors li {
            margin-left: 20px;
            margin-bottom: 8px;
            color: #c62828;
        }
        .footer {
            text-align: center;
            padding: 20px;
            color: #999;
            font-size: 14px;
            background: #f9f9f9;
        }
        @media print {
            body { background: white; }
            .container { box-shadow: none; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🇯🇴 SBOM Validation Report</h1>
            <p>Jordan Regulatory Framework Compliance Check</p>
        </div>
        
        <div class="content">
            <!-- File Information -->
            <div class="section">
                <h2>File Information</h2>
                <div class="info-grid">
                    <div class="info-item">
                        <label>File Path</label>
                        <value>{{ result.file_path }}</value>
                    </div>
                    <div class="info-item">
                        <label>Format</label>
                        <value>{{ result.format_type.upper() }} {{ result.format_version or '' }}</value>
                    </div>
                    <div class="info-item">
                        <label>Validation Date</label>
                        <value>{{ validation_date }}</value>
                    </div>
                    <div class="info-item">
                        <label>Schema Valid</label>
                        <value>
                            <span class="status-badge {{ 'pass' if result.schema_valid else 'fail' }}">
                                {{ 'PASS' if result.schema_valid else 'FAIL' }}
                            </span>
                        </value>
                    </div>
                </div>
            </div>
            
            <!-- Overall Score -->
            <div class="section">
                <div class="score-card">
                    <div class="score-label">Overall Compliance Score</div>
                    <div class="score-value">{{ result.score }}/100</div>
                    <div class="grade {{ get_grade_class(result.grade) }}">{{ result.grade }}</div>
                    <div class="score-label">
                        {% if result.is_valid %}✓ PASS{% else %}✗ FAIL{% endif %}
                    </div>
                </div>
            </div>
            
            <!-- NTIA Minimum Elements -->
            <div class="section">
                <h2>NTIA Minimum Elements</h2>
                <table class="elements-table">
                    <thead>
                        <tr>
                            <th>Element</th>
                            <th>Status</th>
                            <th>Value</th>
                            <th>Score</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for name, element in result.ntia_elements.items() %}
                        <tr>
                            <td><strong>{{ name.replace('_', ' ').title() }}</strong></td>
                            <td>
                                <span class="status-badge {{ get_status_class(element.present) }}">
                                    {{ 'Present' if element.present else 'Missing' }}
                                </span>
                            </td>
                            <td>{{ element.value or '-' }}</td>
                            <td>
                                {{ element.score }}/{{ element.max_score }}
                                <div class="progress-bar">
                                    <div class="progress-fill" style="width: {{ (element.score / element.max_score * 100) if element.max_score > 0 else 0 }}%"></div>
                                </div>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            
            <!-- Quality Checks -->
            {% if result.quality_checks %}
            <div class="section">
                <h2>Additional Quality Checks</h2>
                <table class="elements-table">
                    <thead>
                        <tr>
                            <th>Check</th>
                            <th>Status</th>
                            <th>Value</th>
                            <th>Score</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for name, check in result.quality_checks.items() %}
                        <tr>
                            <td><strong>{{ name.replace('_', ' ').title() }}</strong></td>
                            <td>
                                <span class="status-badge {{ get_status_class(check.present) }}">
                                    {{ 'Present' if check.present else 'Missing' }}
                                </span>
                            </td>
                            <td>{{ check.value or '-' }}</td>
                            <td>
                                {{ check.score }}/{{ check.max_score }}
                                <div class="progress-bar">
                                    <div class="progress-fill" style="width: {{ (check.score / check.max_score * 100) if check.max_score > 0 else 0 }}%"></div>
                                </div>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            {% endif %}
            
            <!-- Errors -->
            {% if result.errors %}
            <div class="section">
                <h2>Errors</h2>
                <div class="errors">
                    <ul>
                        {% for error in result.errors %}
                        <li>{{ error.message }}</li>
                        {% endfor %}
                    </ul>
                </div>
            </div>
            {% endif %}
            
            <!-- Recommendations -->
            {% if result.recommendations %}
            <div class="section">
                <h2>Recommendations</h2>
                <div class="recommendations">
                    <ul>
                        {% for rec in result.recommendations %}
                        <li>{{ rec }}</li>
                        {% endfor %}
                    </ul>
                </div>
            </div>
            {% endif %}
        </div>
        
        <div class="footer">
            <p>Generated by SBOM Validator v1.0.0 - Jordan SBOM Regulatory Framework</p>
            <p>Renasource © 2025</p>
        </div>
    </div>
</body>
</html>
"""
