import csv
import os
import sys
import platform
import chardet
import re

# Remove CSV field size limit
try:
    csv.field_size_limit(2147483647)  # 2^31-1
except OverflowError:
    csv.field_size_limit(100000000)  # Alternatively, set to a large value


def detect_file_encoding(file_path, sample_size=10240):
    """Automatically detect the file encoding.

Parameters
----------
file_path : str
    Path to the input file.
sample_size : int, default 10240
    Number of bytes to read for detection.

Returns
-------
str
    Best guess encoding (falls back to UTF-8 / cp1254 / latin1 depending on OS and confidence)."""
    try:
        with open(file_path, 'rb') as f:
            raw_data = f.read(sample_size)
            result = chardet.detect(raw_data)
            encoding = result['encoding'] or 'utf-8'
            confidence = result['confidence']

            if confidence < 0.7:
                if platform.system() == 'Windows':
                    return 'cp1254'
                else:
                    return 'latin1'

            # Adjustments
            if encoding.lower() == 'windows-1254':
                return 'cp1254'
            if encoding.lower() in ['iso-8859-1', 'latin1']:
                return 'latin1'

            return encoding
    except Exception as e:
        print(f"⚠️ Encoding error: {str(e)}")
        return 'utf-8'


def clean_value(value):
    """Sanitize a string value and make it SQL-safe.

Rules:
- Treat empty/NULL-like values as SQL NULL.
- Replace double quotes with single quotes.
- Escape single quotes for SQL.
- Escape backslashes.

Returns the cleaned SQL literal (without surrounding quotes) or 'NULL'."""
    # Check null values
    if value is None or value.strip() == '' or value == '\\N':
        return 'NULL'

    # Manage special character
    cleaned = value
    # Change
    cleaned = cleaned.replace('"', "'")
    # Adapted for sql usage
    cleaned = cleaned.replace("'", "''")
    # Manage backslash
    cleaned = cleaned.replace('\\', '\\\\')

    return cleaned


def convert_to_sql_batches(input_file, table_name, columns, output_prefix='output',
                           output_dir='.', batch_size=1000000, rows_per_insert=1000,
                           delimiter='\t', has_header=True, encoding='auto'):
    """Convert a CSV/TSV into batched SQL INSERT statements (Bulk INSERT style).

Parameters
----------
input_file : str
    Input file path.
table_name : str
    Target table name.
columns : list[str]
    Column names in order.
output_prefix : str, default 'output'
    Prefix for generated .sql files.
output_dir : str, default '.'
    Directory where .sql files are written.
batch_size : int, default 1000000
    Total number of rows per output .sql file.
rows_per_insert : int, default 1000
    Number of rows per single INSERT statement.
delimiter : str, default '	'
    Field delimiter (',' for CSV, '	' for TSV).
has_header : bool, default True
    Whether the first row is a header and should be skipped.
encoding : str, default 'auto'
    'auto' to auto-detect or any explicit encoding (e.g. 'utf-8', 'cp1254').

Returns
-------
bool
    True on success, False on error."""
    try:
        current_os = platform.system()
        print(f"Operating System: {current_os}")
        print(f"Python Version: {sys.version[:50]}...")

        output_dir = os.path.abspath(output_dir)
        os.makedirs(output_dir, exist_ok=True)
        print(f"Output directory: {output_dir}")

        if encoding == 'auto':
            print("Detecting file encoding automatically...")
            detected_encoding = detect_file_encoding(input_file)
            print(f"📖 Detected encoding: {detected_encoding}")
            file_encoding = detected_encoding
        else:
            file_encoding = encoding
            print(f"Using specified encoding: {file_encoding}")

        if current_os == 'Windows' and len(output_dir) > 200:
            print("\nℹ️ WARNING: Windows path length limit (260 characters) may be exceeded!")

        file_counter = 1
        total_rows = 0
        sql_file = None
        current_batch_rows = 0
        insert_buffer = []

        if not os.path.exists(input_file):
            raise FileNotFoundError(f"File not found: {input_file}")
        if not os.access(input_file, os.R_OK):
            raise PermissionError(f"File read permission denied: {input_file}")

        # Open the file and read
        with open(input_file, 'r', encoding=file_encoding, errors='replace') as f:
            # Read row by row and process
            for line_idx, line in enumerate(f):
                # Header skip
                if has_header and line_idx == 0:
                    print(f"Header row skipped: {line[:100]}...")
                    continue

                # Use delimeter and split the line
                row = line.strip().split(delimiter)

                # Check columns length
                if len(row) != len(columns):
                    if len(row) < len(columns):
                        row += [''] * (len(columns) - len(row))
                    else:
                        row = row[:len(columns)]

                # Create new batch file
                if total_rows % batch_size == 0:
                    if sql_file:
                        if insert_buffer:
                            write_insert_statement(sql_file, table_name, columns, insert_buffer)
                            insert_buffer = []
                        sql_file.close()

                    sql_filename = f"{output_prefix}_{file_counter}.sql"
                    output_path = os.path.join(output_dir, sql_filename)

                    if current_os == 'Windows' and len(output_path) > 240:
                        output_path = "\\\\?\\" + os.path.abspath(output_path)

                    sql_file = open(output_path, 'w', encoding='utf-8')
                    sql_file.write(f"/* {table_name} for table batch {file_counter} - {batch_size} record */\n\n")
                    file_counter += 1
                    print(f"📂 Created file: {os.path.basename(output_path)} (Satır: {line_idx})")

                # Clean and format values
                formatted_values = []
                for col_idx, value in enumerate(row):
                    cleaned_value = clean_value(value)
                    if cleaned_value == 'NULL':
                        formatted_values.append('NULL')
                    else:
                        formatted_values.append(f"'{cleaned_value}'")

                insert_buffer.append(formatted_values)
                current_batch_rows += 1
                total_rows += 1

                # Write INSERT when buffer is full
                if current_batch_rows >= rows_per_insert:
                    write_insert_statement(sql_file, table_name, columns, insert_buffer)
                    insert_buffer = []
                    current_batch_rows = 0

        # Write remaining data
        if sql_file and insert_buffer:
            write_insert_statement(sql_file, table_name, columns, insert_buffer)

        if sql_file:
            sql_file.close()

        print(f"\n✅ Completed successfully!")
        print(f"Total {total_rows} satır, {file_counter - 1} files generated")
        print(f"Output directory: {output_dir}")
        return True

    except Exception as e:
        print(f"\n⛔ ERROR: {str(e)}")
        print("\n🔧 Debug Information:")
        print(f"- Error Type: {type(e).__name__}")
        print(f"- Operating System: {platform.system()}")
        print(f"- Python Version: {sys.version.split()[0]}")
        print(f"- File Path: {input_file}")
        print(f"- Delimiter: '{delimiter}'")

        if 'file_encoding' in locals():
            print(f"- Used Encoding: {file_encoding}")

        if 'line_idx' in locals():
            print(f"- Line where error occurred: ~{line_idx}")

        print("\n🔧 Common Solutions:")
        print("1. Change the coding parameter: encoding='cp1254'")
        print("2. Check the field delimiter character (delimiter)")
        print("3. If the file has a header, set has_header=True")
        print("4. Inspect the faulty row and fix it")
        return False


def write_insert_statement(file, table_name, columns, buffer):
    """Write a single SQL INSERT statement to an open file handle using the buffered values."""
    column_names = ', '.join(columns)
    values_lines = []

    for values in buffer:
        values_lines.append(f"({', '.join(values)})")

    values_block = ',\n'.join(values_lines)
    file.write(f"INSERT INTO {table_name} ({column_names})\nVALUES\n{values_block};\n\n")


if __name__ == "__main__":
    try:
         # SETTINGS (UPDATE THESE VALUES)
        INPUT_FILE = './inputs/words.txt'  # CSV/TSV(TXT) file path
        TABLE_NAME = 'words'
        COLUMNS = ['w_id', 'word', 'freq']  # Column names
        OUTPUT_DIR = './outputs'  # Output directory
        OUTPUT_PREFIX = 'words_txt_batch'
        HAS_HEADER = False
        BATCH_SIZE = 1000000
        ROWS_PER_INSERT = 100000
        DELIMITER = '\t' # for CSV : ',', for TSV(TXT): '\t'

        success = convert_to_sql_batches(
            input_file=INPUT_FILE,
            table_name=TABLE_NAME,
            columns=COLUMNS,
            output_prefix=OUTPUT_PREFIX,
            output_dir=OUTPUT_DIR,
            batch_size=BATCH_SIZE,
            rows_per_insert=ROWS_PER_INSERT,
            delimiter=DELIMITER, # for CSV : ',', for TSV(TXT): '\t'
            has_header=HAS_HEADER,  # Has header row?
            encoding='auto'  # Auto-detect
        )

        if not success:
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n❌ Operation canceled by user")
        sys.exit(2)