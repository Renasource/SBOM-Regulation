"""Setup configuration for SBOM Validator."""
from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name='sbom-validator-jordan',
    version='1.0.0',
    description='Official SBOM validator for Jordan regulatory framework',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Renasource',
    author_email='contact@renasource.jo',
    url='https://github.com/renasource/sbom-validator',
    packages=find_packages(exclude=['tests', 'tests.*']),
    include_package_data=True,
    package_data={
        'sbom_validator': [
            'schemas/*.json',
            'reports/templates/*.html',
        ],
    },
    install_requires=[
        'jsonschema>=4.17.0',
        'pyyaml>=6.0',
        'lxml>=4.9.0',
        'click>=8.1.0',
        'requests>=2.31.0',
        'colorama>=0.4.6',
        'jinja2>=3.1.0',
        'python-dateutil>=2.8.0',
        'packaging>=23.0',
    ],
    extras_require={
        'pdf': ['weasyprint>=59.0'],
        'dev': [
            'pytest>=7.4.0',
            'pytest-cov>=4.1.0',
            'pytest-mock>=3.11.0',
            'black>=23.0.0',
            'flake8>=6.0.0',
            'mypy>=1.4.0',
            'isort>=5.12.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'sbom-validate=sbom_validator.cli:validate',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Intended Audience :: System Administrators',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Topic :: Security',
        'Topic :: Software Development :: Quality Assurance',
        'Topic :: System :: Software Distribution',
    ],
    python_requires='>=3.9',
    keywords='sbom spdx cyclonedx validation security supply-chain jordan ntia',
)
