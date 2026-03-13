# H5 Library ID Anonymizer

A Python toolkit for anonymizing library IDs in 10X Genomics filtered_feature_bc_matrix.h5 files while preserving all expression data and metadata integrity.

## Overview

This repository contains tools to help anonymize single-cell RNA-seq data from 10X Genomics by replacing potentially identifying library IDs with filename-based identifiers. This is useful when sharing data publicly or complying with data protection requirements.

### What it does

- **Anonymizes** library IDs in h5 files by replacing them with the filename (without extension)
- **Preserves** all expression data, cell barcodes, gene names, and file metadata
- **Verifies** that anonymized files can still be loaded correctly by scanpy and other tools
- **Creates backups** automatically when modifying files in place

## Features

✅ Safe in-place modification with automatic backup  
✅ Support for custom output file names  
✅ Comprehensive verification of anonymized files  
✅ Compatible with scanpy and standard 10X workflows  
✅ Clear error reporting and file integrity checks  

## Requirements

- Python 3.7+
- h5py
- scanpy

## Installation

1. Clone this repository:
```bash
git clone https://github.com/ghobriallab/h5-anonymizer.git
cd h5-anonymizer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

Or using conda:
```bash
conda install -c conda-forge h5py scanpy
```

## Usage

### Anonymizing Files

#### Basic usage (in-place modification with backup):
```bash
python anonymize_h5_library_ids.py S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5
```

This will:
- Create a backup: `S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5.backup`
- Replace library IDs with: `S1_1_BM_Immune_GEX`
- Modify the original file

#### Specify output file:
```bash
python anonymize_h5_library_ids.py input.h5 output_anonymized.h5
```

### Verifying Anonymization

After anonymizing, verify the file was processed correctly:

```bash
python verify_h5_anonymization.py S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5
```

This verification script checks:
- ✓ File structure integrity with h5py
- ✓ Library IDs were correctly updated
- ✓ File can be loaded with scanpy
- ✓ Expression data is intact
- ✓ Cell barcodes and gene names are present

### Batch Processing

To anonymize multiple files:

```bash
#!/bin/bash
for file in *_filtered_feature_bc_matrix.h5; do
    echo "Processing: $file"
    python anonymize_h5_library_ids.py "$file"
    python verify_h5_anonymization.py "$file"
    echo "---"
done
```

## File Structure

```
.
├── anonymize_h5_library_ids.py    # Main anonymization script
├── verify_h5_anonymization.py     # Verification script
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## How It Works

### Anonymization Process

1. **Input**: A 10X Genomics filtered_feature_bc_matrix.h5 file
2. **Identification**: Extracts the base filename (e.g., `S1_1_BM_Immune_GEX`)
3. **Replacement**: Overwrites the `library_ids` attribute with the base filename
4. **Preservation**: All other attributes and data remain unchanged
5. **Backup**: Original file is backed up (for in-place modification)

### What Gets Changed

**Before:**
```python
library_ids: ['ProjectX_Patient123_Sample_GEX_v3']
```

**After:**
```python
library_ids: ['S1_1_BM_Immune_GEX']
```

### What Stays the Same

- All expression data (genes × cells matrix)
- Cell barcodes
- Gene names and IDs
- Feature metadata
- File format and structure
- Chemistry description
- Software version information

## Compatibility

This tool works with:
- 10X Genomics filtered_feature_bc_matrix.h5 files
- scanpy (tested with scanpy.read_10x_h5)
- Seurat (R) via Read10X_h5
- Cell Ranger outputs (v2, v3, v4+)

## Safety Features

- ✅ **Automatic backups** when modifying in place
- ✅ **Verification checks** for file integrity
- ✅ **Non-destructive** option with separate output files
- ✅ **Clear error messages** if something goes wrong
- ✅ **Validation** of critical file attributes

## Example Output

### Anonymization:
```
Processing: S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5
New library_id will be: S1_1_BM_Immune_GEX
Old library_ids: ['Original_Library_ID_12345']
New library_ids: ['S1_1_BM_Immune_GEX']

Verifying file integrity:
  chemistry_description: Single Cell 3' v3
  filetype: matrix
  software_version: 6.1.0
  version: 2
  Matrix: 36601 genes x 4532 cells

✓ Successfully anonymized library_ids in: S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5
  Original backed up to: S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5.backup
```

### Verification:
```
Verifying file: S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5
================================================================================

1. Checking file structure with h5py:
--------------------------------------------------------------------------------
File-level attributes:
  chemistry_description: Single Cell 3' v3
  filetype: matrix
  library_ids: ['S1_1_BM_Immune_GEX']
  software_version: 6.1.0
  version: 2

Library IDs verification:
  Found 1 library ID(s)
  [0] S1_1_BM_Immune_GEX
  ✓ Library ID correctly matches pattern: S1_1_BM_Immune_GEX

Matrix structure:
  Groups: ['barcodes', 'data', 'features', 'indices', 'indptr', 'shape']
  Number of cells: 4532
  Number of genes: 36601
  Non-zero entries: 15234567
  ✓ File structure is intact

2. Loading with scanpy:
--------------------------------------------------------------------------------
  Shape: (4532, 36601) (cells x genes)
  Cells: 4532
  Genes: 36601
  Total counts: 45678912
  ✓ Expression data is present
  Sample barcodes: ['AAACCCAAGAAACCAT-1', 'AAACCCAAGAAACCGC-1', 'AAACCCAAGAAACCTA-1']
  ✓ Cell barcodes are present
  Sample genes: ['MIR1302-2HG', 'FAM138A', 'OR4F5']
  ✓ Gene names are present

================================================================================
✓✓✓ ALL CHECKS PASSED ✓✓✓
The file has been successfully anonymized and can be loaded correctly.
```

## Troubleshooting

### Error: "No library_ids attribute found in file"
- The input file might not be a valid 10X h5 file
- Check that it's a filtered_feature_bc_matrix.h5 file from Cell Ranger

### Error: "No matrix group found!"
- The file structure is corrupted or not a valid 10X format
- Try using the original file from the backup

### Scanpy loading fails
- Make sure scanpy is installed: `pip install scanpy`
- Verify the file wasn't corrupted during anonymization
- Check the backup file to confirm the original was valid

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - feel free to use this tool for your research and data sharing needs.

## Citation

If you use this tool in your research, please cite:

```
H5 Library ID Anonymizer
https://github.com/ghobriallab/h5-anonymizer
```

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Note**: This tool modifies HDF5 files. While it includes safety features like automatic backups, always ensure you have separate copies of your original data before processing.
