#!/usr/bin/env python3
"""
Script to verify that an h5 file was correctly anonymized and can still be loaded.

Usage:
    python verify_h5_anonymization.py <h5_file>
    
Example:
    python verify_h5_anonymization.py S1_1_BM_Immune_GEX_filtered_feature_bc_matrix.h5
"""

import sys
import h5py
import scanpy as sc
from pathlib import Path


def verify_h5_file(filepath):
    """
    Verify that:
    1. The file can be loaded correctly
    2. The library_ids have been changed
    3. The data is intact
    """
    
    filepath = Path(filepath)
    
    if not filepath.exists():
        print(f"Error: File not found: {filepath}")
        return False
    
    print(f"Verifying file: {filepath}")
    print("=" * 80)
    
    all_checks_passed = True
    
    # TEST 1: Check with h5py
    print("\n1. Checking file structure with h5py:")
    print("-" * 80)
    try:
        with h5py.File(filepath, 'r') as f:
            # Check file-level attributes
            print("File-level attributes:")
            for key in ['chemistry_description', 'filetype', 'library_ids', 
                       'software_version', 'version']:
                if key in f.attrs:
                    value = f.attrs[key]
                    if isinstance(value, bytes):
                        value = value.decode('utf-8')
                    elif hasattr(value, '__iter__') and len(value) > 0:
                        if isinstance(value[0], bytes):
                            value = [v.decode('utf-8') for v in value]
                    print(f"  {key}: {value}")
                else:
                    print(f"  {key}: NOT FOUND")
            
            # Verify library_ids format and content
            if 'library_ids' in f.attrs:
                library_ids = f.attrs['library_ids']
                if isinstance(library_ids, bytes):
                    library_ids = [library_ids.decode('utf-8')]
                elif len(library_ids) > 0 and isinstance(library_ids[0], bytes):
                    library_ids = [lid.decode('utf-8') for lid in library_ids]
                
                print(f"\nLibrary IDs verification:")
                print(f"  Found {len(library_ids)} library ID(s)")
                for i, lid in enumerate(library_ids):
                    print(f"  [{i}] {lid}")
                
                # Check if it looks like it was anonymized (should match filename pattern)
                expected_pattern = filepath.stem.replace('_filtered_feature_bc_matrix', '')
                if any(expected_pattern in lid for lid in library_ids):
                    print(f"  ✓ Library ID correctly matches pattern: {expected_pattern}")
                else:
                    print(f"  ✗ ERROR: Library ID does not match expected pattern: {expected_pattern}")
                    print(f"    The file was not anonymized properly.")
                    print(f"    Found: {library_ids}")
                    all_checks_passed = False
            else:
                print("\n  ✗ ERROR: library_ids attribute not found!")
                all_checks_passed = False
            
            # Check matrix structure
            if 'matrix' in f:
                matrix = f['matrix']
                print(f"\nMatrix structure:")
                print(f"  Groups: {list(matrix.keys())}")
                
                if 'barcodes' in matrix:
                    n_cells = len(matrix['barcodes'])
                    print(f"  Number of cells: {n_cells}")
                
                if 'features' in matrix and 'name' in matrix['features']:
                    n_genes = len(matrix['features']['name'])
                    print(f"  Number of genes: {n_genes}")
                
                if 'data' in matrix:
                    n_nonzero = len(matrix['data'])
                    print(f"  Non-zero entries: {n_nonzero}")
            else:
                print("\n  ✗ ERROR: matrix group not found!")
                all_checks_passed = False
        
        print("  ✓ File structure is intact")
        
    except Exception as e:
        print(f"  ✗ ERROR reading with h5py: {e}")
        all_checks_passed = False
        return False
    
    # TEST 2: Load with scanpy
    print("\n2. Loading with scanpy:")
    print("-" * 80)
    try:
        adata = sc.read_10x_h5(filepath)
        
        print(f"  Shape: {adata.shape} (cells x genes)")
        print(f"  Cells: {adata.n_obs}")
        print(f"  Genes: {adata.n_vars}")
        print(f"  Total counts: {adata.X.sum():.0f}")
        
        # Verify data is present
        if adata.X.sum() > 0:
            print("  ✓ Expression data is present")
        else:
            print("  ✗ ERROR: No expression data found!")
            all_checks_passed = False
        
        # Check barcodes
        if len(adata.obs_names) > 0:
            print(f"  Sample barcodes: {adata.obs_names[:3].tolist()}")
            print("  ✓ Cell barcodes are present")
        else:
            print("  ✗ ERROR: No cell barcodes found!")
            all_checks_passed = False
        
        # Check gene names
        if len(adata.var_names) > 0:
            print(f"  Sample genes: {adata.var_names[:3].tolist()}")
            print("  ✓ Gene names are present")
        else:
            print("  ✗ ERROR: No gene names found!")
            all_checks_passed = False
        
    except Exception as e:
        print(f"  ✗ ERROR loading with scanpy: {e}")
        import traceback
        traceback.print_exc()
        all_checks_passed = False
        return False
    
    # FINAL SUMMARY
    print("\n" + "=" * 80)
    if all_checks_passed:
        print("✓✓✓ ALL CHECKS PASSED ✓✓✓")
        print("The file has been successfully anonymized and can be loaded correctly.")
        return True
    else:
        print("✗✗✗ SOME CHECKS FAILED ✗✗✗")
        print("Please review the errors above.")
        return False


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    filepath = sys.argv[1]
    success = verify_h5_file(filepath)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
