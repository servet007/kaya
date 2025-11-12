#!/usr/bin/env python3
"""Validate repetitions_CH19_01.csv against strict schema."""

import csv
import re
import sys

def validate_csv(filepath):
    """Validate CSV file against schema requirements."""
    errors = []

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            # Check header
            first_line = f.readline().strip()
            expected_header = "type,text,other,score,line_no"
            if first_line != expected_header:
                errors.append(f"Header mismatch. Expected: '{expected_header}', Got: '{first_line}'")
                return errors, 0

            # Read CSV content
            f.seek(0)
            reader = csv.DictReader(f)

            # Validate rows
            valid_types = {'repetition', 'duplicate', 'pleonasm', 'long'}
            line_no_pattern = re.compile(r'^\d+(-\d+)?$')
            row_count = 0

            for idx, row in enumerate(reader, start=2):  # Start at 2 (after header)
                row_count += 1

                # Check column count
                if len(row) != 5:
                    errors.append(f"Row {idx}: Expected 5 columns, got {len(row)}")
                    continue

                # Validate type
                if row['type'] not in valid_types:
                    errors.append(f"Row {idx}: Invalid type '{row['type']}'. Must be one of {valid_types}")

                # Validate text (≤ 8 words)
                text_words = len(row['text'].split())
                if text_words > 8:
                    errors.append(f"Row {idx}: text has {text_words} words, max is 8")

                # Validate other (≤ 140 chars)
                if len(row['other']) > 140:
                    errors.append(f"Row {idx}: other has {len(row['other'])} chars, max is 140")

                # Validate score (integer 0-100)
                try:
                    score = int(row['score'])
                    if not (0 <= score <= 100):
                        errors.append(f"Row {idx}: score {score} out of range 0-100")
                except ValueError:
                    errors.append(f"Row {idx}: score '{row['score']}' is not a valid integer")

                # Validate line_no (N or N-N with ASCII hyphen)
                if not line_no_pattern.match(row['line_no']):
                    errors.append(f"Row {idx}: line_no '{row['line_no']}' invalid format (must be N or N-N)")

            # Check row count (16-24)
            if not (16 <= row_count <= 24):
                errors.append(f"Row count {row_count} out of range 16-24")

            return errors, row_count

    except FileNotFoundError:
        return [f"File not found: {filepath}"], 0
    except Exception as e:
        return [f"Error reading file: {str(e)}"], 0

if __name__ == "__main__":
    filepath = "repetitions_CH19_01.csv"
    errors, row_count = validate_csv(filepath)

    if errors:
        print(f"✗ CH19 CSV: FAILED")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)
    else:
        print(f"✓ CH19 CSV: OK ({row_count} data rows)")
        sys.exit(0)
