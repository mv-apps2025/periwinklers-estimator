#!/usr/bin/env python3
"""
Moon 2.0 PDF Parser - Proof of Concept
Periwinklers Millwork Estimator (PME)

Purpose: Extract the "Finish Specification Schedule" table from Page 20 (Sheet ID1.0)
         of the Moon 2.0 Permit Set PDF.

Target Columns (as defined in extraction-logic-moon-2.0.md):
    - Tag: Material reference code (e.g., WD-1, PL-1, PT-1)
    - Item: Material type/category (e.g., WOOD PANELING, PLASTIC LAMINATE)
    - Manufacturer: Brand/supplier name (e.g., SHERWIN WILLIAMS, WILSONART)
    - Product Name: Specific product identifier

Output: Clean CSV file with mapped headers and empty rows removed.
"""

import pdfplumber
import csv
import re
import sys
from pathlib import Path


# Configuration
PDF_PATH = "/home/ubuntu/upload/251222-Moon2.0-90%PermitSet.pdf"
TARGET_PAGE = 19  # 0-indexed, so page 20 is index 19
OUTPUT_CSV = "/home/ubuntu/manus-memory/scripts/moon_finish_schedule.csv"

# Column mapping based on extraction-logic-moon-2.0.md
# The Finish Specification Schedule has these columns (0-indexed):
# 0: TAG | 1: ITEM | 2: MANUFACTURER | 3: PRODUCT NAME | 4: DESCRIPTION | 5: NOTES | 6: DISTRIBUT OR/REP.
COLUMN_MAPPING = {
    'TAG': 0,
    'ITEM': 1,
    'MANUFACTURER': 2,
    'PRODUCT NAME': 3
}

TARGET_COLUMNS = ["TAG", "ITEM", "MANUFACTURER", "PRODUCT NAME"]


def clean_cell(value):
    """Clean and normalize cell values."""
    if value is None:
        return ""
    # Remove excessive whitespace and normalize newlines
    cleaned = re.sub(r'\s+', ' ', str(value).strip())
    # Remove placeholder characters
    cleaned = cleaned.replace('_', '').replace('-', '') if cleaned in ['_', '-'] else cleaned
    return cleaned


def is_valid_tag(tag):
    """
    Check if a tag is valid based on architectural material tag patterns.
    Valid tags follow patterns like: ACT-1, CAB-1, WD-1, PL-1, PT-1, etc.
    """
    if not tag:
        return False
    
    tag = tag.strip().upper()
    
    # Skip header rows
    if tag in ["TAG", "FINISH TAG", "FINISH SPECIFICATION SCHEDULE"]:
        return False
    
    # Valid tag patterns:
    # - Letters followed by hyphen and number: ACT-1, CAB-2, WD-1
    # - Letters followed by number: EPOXY1, PAVER1
    tag_pattern = r'^[A-Z]{1,6}-?\d+$'
    return bool(re.match(tag_pattern, tag))


def extract_finish_schedule(pdf_path, page_num):
    """
    Extract the Finish Specification Schedule table from the specified page.
    Returns a list of dictionaries with the target columns.
    """
    extracted_data = []
    
    with pdfplumber.open(pdf_path) as pdf:
        if page_num >= len(pdf.pages):
            raise ValueError(f"Page {page_num + 1} does not exist. PDF has {len(pdf.pages)} pages.")
        
        page = pdf.pages[page_num]
        
        # Extract tables from the page
        tables = page.extract_tables()
        
        print(f"Found {len(tables)} tables on page {page_num + 1}")
        
        # Table 2 (index 1) is the Finish Specification Schedule based on analysis
        if len(tables) < 2:
            raise ValueError("Expected at least 2 tables on page 20, but found fewer.")
        
        finish_schedule_table = tables[1]  # 0-indexed, Table 2 is index 1
        
        print(f"Finish Schedule table has {len(finish_schedule_table)} rows")
        print(f"Using column mapping: {COLUMN_MAPPING}")
        
        # Skip the header row (row 0) and process data rows
        for row_idx, row in enumerate(finish_schedule_table):
            if row_idx == 0:
                # Skip header row
                continue
            
            if not row or len(row) < 4:
                continue
            
            tag = clean_cell(row[COLUMN_MAPPING['TAG']])
            
            if not is_valid_tag(tag):
                continue
            
            record = {
                'TAG': tag,
                'ITEM': clean_cell(row[COLUMN_MAPPING['ITEM']]),
                'MANUFACTURER': clean_cell(row[COLUMN_MAPPING['MANUFACTURER']]),
                'PRODUCT NAME': clean_cell(row[COLUMN_MAPPING['PRODUCT NAME']])
            }
            
            # Only add if we have at least a tag and item
            if record['TAG'] and record['ITEM']:
                extracted_data.append(record)
    
    return extracted_data


def export_to_csv(data, output_path):
    """Export extracted data to CSV file."""
    if not data:
        print("No data to export.")
        return False
    
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=TARGET_COLUMNS)
        writer.writeheader()
        writer.writerows(data)
    
    print(f"Exported {len(data)} records to {output_path}")
    return True


def main():
    """Main execution function."""
    print("=" * 70)
    print("Moon 2.0 PDF Parser - Proof of Concept")
    print("Periwinklers Millwork Estimator (PME)")
    print("=" * 70)
    print(f"\nTarget: Page {TARGET_PAGE + 1} (Sheet ID1.0)")
    print(f"PDF: {PDF_PATH}")
    print(f"Output: {OUTPUT_CSV}")
    print("-" * 70)
    
    try:
        # Extract the Finish Schedule
        data = extract_finish_schedule(PDF_PATH, TARGET_PAGE)
        
        print(f"\nExtracted {len(data)} valid records")
        
        # Display sample data
        if data:
            print("\n" + "=" * 70)
            print("EXTRACTED DATA (First 10 records)")
            print("=" * 70)
            for i, record in enumerate(data[:10]):
                print(f"\n{i+1}. TAG: {record['TAG']}")
                print(f"   ITEM: {record['ITEM']}")
                print(f"   MANUFACTURER: {record['MANUFACTURER']}")
                print(f"   PRODUCT NAME: {record['PRODUCT NAME']}")
        
        # Export to CSV
        print("\n" + "-" * 70)
        success = export_to_csv(data, OUTPUT_CSV)
        
        if success:
            print("\n" + "=" * 70)
            print("SUCCESS: Finish Schedule extracted and exported!")
            print("=" * 70)
            
            # Print summary statistics
            print("\n--- SUMMARY ---")
            print(f"Total records: {len(data)}")
            
            # Count by category prefix
            categories = {}
            for record in data:
                prefix = record['TAG'].split('-')[0] if '-' in record['TAG'] else record['TAG'][:2]
                categories[prefix] = categories.get(prefix, 0) + 1
            
            print("\nRecords by category:")
            for cat, count in sorted(categories.items()):
                print(f"  {cat}: {count}")
            
            return 0
        else:
            print("ERROR: Failed to export data.")
            return 1
            
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
