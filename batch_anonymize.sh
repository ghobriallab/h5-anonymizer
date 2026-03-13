#!/bin/bash
#
# Example script for batch processing multiple h5 files
# This script will anonymize all filtered_feature_bc_matrix.h5 files 
# in the current directory and verify each one
#
# Usage:
#   chmod +x batch_anonymize.sh
#   ./batch_anonymize.sh
#

set -e  # Exit on error

echo "==================================================================="
echo "Batch H5 Library ID Anonymizer"
echo "==================================================================="
echo ""

# Count files to process
file_count=$(find . -maxdepth 1 -name "*_filtered_feature_bc_matrix.h5" -type f | wc -l)

if [ "$file_count" -eq 0 ]; then
    echo "No filtered_feature_bc_matrix.h5 files found in current directory."
    echo "Please run this script from the directory containing your h5 files."
    exit 1
fi

echo "Found $file_count file(s) to process"
echo ""

# Process each file
success_count=0
failed_count=0

for file in *_filtered_feature_bc_matrix.h5; do
    [ -e "$file" ] || continue  # Skip if no matches
    
    echo "==================================================================="
    echo "Processing: $file"
    echo "==================================================================="
    
    # Anonymize the file
    if python anonymize_h5_library_ids.py "$file"; then
        echo ""
        echo "Anonymization completed. Now verifying..."
        echo ""
        
        # Verify the file
        if python verify_h5_anonymization.py "$file"; then
            echo ""
            echo "✓ SUCCESS: $file"
            ((success_count++))
        else
            echo ""
            echo "✗ VERIFICATION FAILED: $file"
            ((failed_count++))
        fi
    else
        echo ""
        echo "✗ ANONYMIZATION FAILED: $file"
        ((failed_count++))
    fi
    
    echo ""
done

# Summary
echo "==================================================================="
echo "Batch Processing Complete"
echo "==================================================================="
echo "Total files processed: $file_count"
echo "Successful: $success_count"
echo "Failed: $failed_count"

if [ "$failed_count" -gt 0 ]; then
    echo ""
    echo "⚠️  Some files failed processing. Please check the logs above."
    exit 1
else
    echo ""
    echo "✓ All files processed successfully!"
    exit 0
fi
