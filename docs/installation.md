# Installation Guide

This guide covers various methods to install the SBOM Validator.

---

## Prerequisites

- **Python:** 3.9 or higher
- **pip:** Latest version recommended
- **OS:** Windows, macOS, or Linux

Check your Python version:
```bash
python --version  # or python3 --version
```

---

## Installation Methods

### Method 1: Install via pip (Recommended)

The easiest way to install:

```bash
pip install sbom-validator-jordan
```

Verify installation:
```bash
sbom-validate --version
```

### Method 2: Install from Source

For development or latest features:

```bash
# Clone the repository
git clone https://github.com/renasource/sbom-validator.git
cd sbom-validator

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .
```

### Method 3: Using Docker

No Python installation required:

```bash
# Pull the image
docker pull renasource/sbom-validator:latest

# Run validation
docker run -v $(pwd):/sboms renasource/sbom-validator:latest sbom.json
```

### Method 4: Using pipx (Isolated Installation)

Install without affecting global Python environment:

```bash
# Install pipx if not already installed
pip install pipx

# Install sbom-validator
pipx install sbom-validator-jordan

# Verify
sbom-validate --version
```

---

## Optional Dependencies

### PDF Report Generation

To enable PDF report generation, install weasyprint:

```bash
pip install sbom-validator-jordan[pdf]
```

Or separately:
```bash
pip install weasyprint
```

**Note:** Weasyprint requires system libraries:

**Ubuntu/Debian:**
```bash
sudo apt-get install libpango-1.0-0 libpangoft2-1.0-0
```

**macOS:**
```bash
brew install pango
```

**Windows:**  
Weasyprint should work out of the box with pip installation.

---

## Development Installation

For contributing to the project:

```bash
# Clone repository
git clone https://github.com/renasource/sbom-validator.git
cd sbom-validator

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install with dev dependencies
pip install -r requirements-dev.txt
pip install -e .

# Run tests to verify
pytest
```

---

## Upgrading

### pip Installation
```bash
pip install --upgrade sbom-validator-jordan
```

### Source Installation
```bash
cd sbom-validator
git pull
pip install -e .
```

### Docker
```bash
docker pull renasource/sbom-validator:latest
```

---

## Uninstalling

### pip Installation
```bash
pip uninstall sbom-validator-jordan
```

### pipx Installation
```bash
pipx uninstall sbom-validator-jordan
```

### Docker
```bash
docker rmi renasource/sbom-validator:latest
```

---

## Troubleshooting

### "Command not found: sbom-validate"

**Solution 1:** Ensure pip's binary directory is in PATH
```bash
# Find the path
python -m site --user-base

# Add to PATH (Linux/Mac - add to ~/.bashrc or ~/.zshrc)
export PATH="$PATH:$HOME/.local/bin"

# Windows - add to system PATH via Environment Variables
```

**Solution 2:** Run using Python module
```bash
python -m sbom_validator.cli sbom.json
```

### Import Errors

Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Permission Errors (Linux/Mac)

Use `--user` flag:
```bash
pip install --user sbom-validator-jordan
```

Or use virtual environment (recommended).

### Windows Long Path Issues

Enable long paths in Windows:
1. Run as Administrator: `regedit`
2. Navigate to: `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem`
3. Set `LongPathsEnabled` to `1`

---

## Verifying Installation

After installation, verify everything works:

```bash
# Check version
sbom-validate --version

# Run help
sbom-validate --help

# Test with example
sbom-validate examples/valid_spdx.json
```

---

## Next Steps

- Read the [Usage Guide](usage.md)
- Try the [Examples](../examples/)
- Check the [API Documentation](api.md)

---

## Getting Help

If you encounter issues:

1. Check this troubleshooting section
2. Search [GitHub Issues](https://github.com/renasource/sbom-validator/issues)
3. Open a new issue with:
   - Python version
   - OS and version
   - Full error message
   - Steps to reproduce

---

**Need help?** Contact us at contact@renasource.jo
