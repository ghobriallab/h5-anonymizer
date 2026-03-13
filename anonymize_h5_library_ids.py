#!/usr/bin/env python3
"""
Script to anonymize library_ids in filtered_feature_bc_matrix.h5 files.
Replaces the library_ids attribute with the filename (without extension).

Usage:
    python anonymize_h5_library_ids.py <input_h5_file> [output_h5_file]
    
If output_h5_file is not provided, it will create a backup and modify in place.

Example:
    python anonymize_h5_library_ids.py S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5
    python anonymize_h5_library_ids.py input.h5 output_anonymized.h5
"""

import sys
import os
import shutil
import h5py
from pathlib import Path


def anonymize_library_ids(input_file, output_file=None):
    """
    Replace library_ids attribute with filename-based identifier.
    
    Args:
        input_file: Path to input h5 file
        output_file: Path to output h5 file (optional)
    """
    input_path = Path(input_file)
    
    if not input_path.exists():
        print(f"Error: Input file not found: {input_file}")
        return False
    
    # Determine output file
    if output_file is None:
        # Modify in place - create backup first
        backup_file = input_path.with_suffix('.h5.backup')
        print(f"Creating backup: {backup_file}")
        shutil.copy2(input_file, backup_file)
        output_file = input_file
        in_place = True
    else:
        # Copy to new file
        print(f"Copying to: {output_file}")
        shutil.copy2(input_file, output_file)
        in_place = False
    
    # Extract base name without extension for new library ID
    base_name = input_path.stem
    # Remove common suffixes to get cleaner name
    if base_name.endswith('_filtered_feature_bc_matrix'):
        base_name = base_name.replace('_filtered_feature_bc_matrix', '')
    
    new_library_id = base_name
    
    print(f"\nProcessing: {input_file}")
    print(f"New library_id will be: {new_library_id}")
    
    try:
        # Open file in read-write mode
        with h5py.File(output_file, 'r+') as f:
            # Check current library_ids
            if 'library_ids' in f.attrs:
                old_library_ids = f.attrs['library_ids']
                if isinstance(old_library_ids, bytes):
                    old_library_ids = [old_library_ids.decode('utf-8')]
                elif len(old_library_ids) > 0 and isinstance(old_library_ids[0], bytes):
                    old_library_ids = [lid.decode('utf-8') for lid in old_library_ids]
                
                print(f"Old library_ids: {old_library_ids}")
                
                # Delete the old attribute
                del f.attrs['library_ids']
                
                # Create new attribute with same structure (array of bytes)
                new_library_ids = [new_library_id.encode('utf-8')]
                f.attrs['library_ids'] = new_library_ids
                
                print(f"New library_ids: {[new_library_id]}")
            else:
                print("Warning: No library_ids attribute found in file")
                return False
            
            # Verify other important attributes are still present
            print("\nVerifying file integrity:")
            expected_attrs = ['chemistry_description', 'filetype', 'software_version', 'version']
            for attr in expected_attrs:
                if attr in f.attrs:
                    value = f.attrs[attr]
                    if isinstance(value, bytes):
                        value = value.decode('utf-8')
                    print(f"  {attr}: {value}")
            
            # Verify matrix structure
            if 'matrix' in f:
                matrix = f['matrix']
                n_cells = len(matrix['barcodes']) if 'barcodes' in matrix else 0
                n_genes = len(matrix['features']['name']) if 'features' in matrix else 0
                print(f"  Matrix: {n_genes} genes x {n_cells} cells")
            else:
                print("  Warning: No matrix group found!")
                return False
        
        print(f"\n✓ Successfully anonymized library_ids in: {output_file}")
        if in_place:
            print(f"  Original backed up to: {backup_file}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error processing file: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = anonymize_library_ids(input_file, output_file)
    
    if success:
        print("\nAnonymization complete!")
        print("Run verify_h5_anonymization.py to verify the changes.")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
