# Mussah4 Project Overview

This project is a specialized Python-based utility designed to format Arabic text files (specifically Quranic pages) into a fixed, balanced 15-line layout. This is a common requirement for specific styles of Mus-haf (Quran) prints.

## Project Structure

- `genlin.py`: The main Python script responsible for the text processing and formatting logic.
- `output/`: Directory containing the source `.txt` files to be processed.
- `output_15lines_fixed/`: Directory where the reformatted files are saved.

## Core Logic: 15-Line Formatting

The formatting process in `genlin.py` follows these rules:
1. **Visible Length Calculation**: It calculates the "visible" length of text by counting Arabic letters, spaces, and the bullet separator (`•`), while explicitly ignoring Arabic diacritics (Tashkeel/harakat) using regular expressions. This ensures visual consistency regardless of the density of diacritics.
2. **Line Balancing**: It calculates an ideal target length per line based on the total visible characters and distributes words to match this target as closely as possible.
3. **Word Integrity**: It never splits a word across two lines.
4. **Line Constraint**: It ensures exactly 15 lines per file. If the content is short, it pads with empty lines. If it's slightly long, it merges the trailing content into the 15th line.
5. **Existing Breaks**: It respects existing line breaks found in the source files.

## Usage

### Prerequisites
- Python 3.x

### Running the Formatter
To process the files, run the following command from the root directory:

```bash
python3 genlin.py
```

The script will iterate through all `.txt` files in the `output/` directory, apply the formatting logic, and save the results in `output_15lines_fixed/`.

## Development Conventions
- **Encoding**: All files are handled using UTF-8 encoding to support Arabic characters.
- **Dependencies**: The script uses only standard Python libraries (`os`, `re`, `math`).
- **File Naming**: Source files in `output/` are expected to be named numerically (e.g., `001.txt`, `002.txt`) and are processed in sorted order.
