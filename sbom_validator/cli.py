"""Command-line interface for SBOM validator."""
import sys
import click
from pathlib import Path
from typing import Optional
from colorama import Fore, Style

from sbom_validator.utils import load_sbom, detect_format
from sbom_validator.validators.spdx import SPDXValidator
from sbom_validator.validators.cyclonedx import CycloneDXValidator
from sbom_validator.validators.swid import SWIDValidator
from sbom_validator.reports.generator import ReportGenerator


__version__ = "1.0.0"


@click.command()
@click.argument('sbom_file', type=click.Path(exists=True))
@click.option(
    '--format',
    type=click.Choice(['spdx', 'cyclonedx', 'swid', 'auto'], case_sensitive=False),
    default='auto',
    help='SBOM format (auto-detect by default)'
)
@click.option(
    '--report',
    type=click.Choice(['terminal', 'json', 'html', 'pdf'], case_sensitive=False),
    default='terminal',
    help='Report format'
)
@click.option(
    '--output',
    type=click.Path(),
    help='Output file path for report'
)
@click.option(
    '--strict',
    is_flag=True,
    help='Fail on warnings (in addition to errors)'
)
@click.option(
    '--min-score',
    type=int,
    default=60,
    help='Minimum passing score (0-100)'
)
@click.option(
    '--output-format',
    type=click.Choice(['text', 'json'], case_sensitive=False),
    default='text',
    help='Output format for terminal (for CI/CD integration)'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Verbose output'
)
@click.option(
    '--fail-on-error',
    is_flag=True,
    default=True,
    help='Exit with error code if validation fails (default: true)'
)
@click.version_option(version=__version__, prog_name='sbom-validate')
def validate(
    sbom_file: str,
    format: str,
    report: str,
    output: Optional[str],
    strict: bool,
    min_score: int,
    output_format: str,
    verbose: bool,
    fail_on_error: bool
):
    """
    Validate an SBOM file against standards and NTIA requirements.
    
    This tool validates Software Bill of Materials (SBOM) files against:
    - International standards (SPDX, CycloneDX, SWID)
    - Jordan's NTIA minimum elements requirements
    - Additional quality metrics
    
    Examples:
    
        # Validate an SBOM file
        sbom-validate sbom.spdx.json
        
        # Generate HTML report
        sbom-validate sbom.json --report html --output report.html
        
        # Strict validation (fail on warnings)
        sbom-validate sbom.json --strict
        
        # JSON output for CI/CD
        sbom-validate sbom.json --output-format json
    """
    try:
        # Print header
        if verbose:
            click.echo(f"{Fore.CYAN}SBOM Validator v{__version__}{Style.RESET_ALL}")
            click.echo(f"{Fore.CYAN}Jordan SBOM Regulatory Framework{Style.RESET_ALL}")
            click.echo()
        
        # Load SBOM file
        if verbose:
            click.echo(f"Loading SBOM file: {sbom_file}")
        
        try:
            sbom_data, detected_format = load_sbom(sbom_file, format if format != 'auto' else None)
        except Exception as e:
            click.echo(f"{Fore.RED}Error loading SBOM file:{Style.RESET_ALL} {str(e)}", err=True)
            sys.exit(1)
        
        if verbose:
            click.echo(f"Detected format: {detected_format.upper()}")
            click.echo()
        
        # Select appropriate validator
        if detected_format == 'spdx':
            validator = SPDXValidator()
        elif detected_format == 'cyclonedx':
            validator = CycloneDXValidator()
        elif detected_format == 'swid':
            validator = SWIDValidator()
        else:
            click.echo(
                f"{Fore.RED}Error:{Style.RESET_ALL} Unsupported SBOM format: {detected_format}",
                err=True
            )
            sys.exit(1)
        
        # Validate SBOM
        if verbose:
            click.echo("Validating SBOM...")
        
        result = validator.validate(sbom_data, sbom_file)
        
        if verbose:
            click.echo(f"Validation complete. Score: {result.score}/100")
            click.echo()
        
        # Generate report
        report_generator = ReportGenerator()
        
        try:
            report_content = report_generator.generate(
                result=result,
                format_type=report if output_format == 'text' else output_format,
                output_path=output
            )
            
            # Print to terminal if no output file or terminal format
            if not output or report == 'terminal':
                click.echo(report_content)
            
            # Print success message if output file was written
            if output:
                click.echo(f"{Fore.GREEN}Report saved to:{Style.RESET_ALL} {output}")
        
        except Exception as e:
            click.echo(
                f"{Fore.RED}Error generating report:{Style.RESET_ALL} {str(e)}",
                err=True
            )
            sys.exit(1)
        
        # Check validation result
        validation_passed = True
        
        # Check score threshold
        if result.score < min_score:
            validation_passed = False
            if verbose:
                click.echo(
                    f"{Fore.RED}Validation failed:{Style.RESET_ALL} "
                    f"Score {result.score} is below minimum {min_score}",
                    err=True
                )
        
        # Check strict mode
        if strict and result.warnings:
            validation_passed = False
            if verbose:
                click.echo(
                    f"{Fore.RED}Validation failed:{Style.RESET_ALL} "
                    f"Strict mode enabled and {len(result.warnings)} warnings found",
                    err=True
                )
        
        # Check errors
        if result.errors:
            validation_passed = False
        
        # Exit with appropriate code
        if not validation_passed and fail_on_error:
            sys.exit(1)
        else:
            sys.exit(0)
    
    except KeyboardInterrupt:
        click.echo(f"\n{Fore.YELLOW}Validation cancelled by user{Style.RESET_ALL}", err=True)
        sys.exit(130)
    
    except Exception as e:
        click.echo(f"{Fore.RED}Unexpected error:{Style.RESET_ALL} {str(e)}", err=True)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@click.command()
def version():
    """Show version information."""
    click.echo(f"SBOM Validator v{__version__}")
    click.echo("Jordan SBOM Regulatory Framework")
    click.echo("Copyright © 2025 Renasource")


# CLI group for multiple commands
@click.group()
def cli():
    """SBOM Validator - Jordan Regulatory Framework."""
    pass


# Add commands to group
cli.add_command(validate)
cli.add_command(version)


if __name__ == '__main__':
    validate()
