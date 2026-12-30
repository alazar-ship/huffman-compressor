# Huffman File Compressor
Compresses a single file with Huffman coding and restores it byte for byte.
## Requirements
Python 3.7 or later. No extra packages and no build step.
On some systems the command is `python3` instead of `python`.
## Usage
Compress:
```
python huffman.py compress notes.txt notes.huf
```
Decompress:
```
python huffman.py decompress notes.huf restored.txt
```
Compression prints the original size, the archive size and the percentage saved (`N/A` for an empty file). The input and output must be different files. An existing output file is overwritten.
## Tests
```
python test_huffman.py
```
The script generates its own test files in a temporary folder. It covers an empty file, one repeated byte, BANANA, equal frequencies, all 256 byte values, repetitive text and three damaged archives.
## Archive format
1. `HUF1` and a line feed.
2. The number of distinct bytes (0 to 256) and a line feed.
3. One line per byte, in ascending order: byte value, space, frequency.
4. The packed codes, most significant bit first, with the last byte padded with zeros.
## Files
- `huffman.py`: compressor and decompressor
- `test_huffman.py`: tests