"""
WHY COMPRESSION MAKES FILES BIGGER
===================================

There are several reasons why compressed files can be LARGER than originals:
"""

import os

print("=" * 80)
print("WHY COMPRESSION CAN MAKE FILES BIGGER")
print("=" * 80)

print("\n1️⃣  HEADER/METADATA OVERHEAD")
print("-" * 80)
print("""
Every compression algorithm stores information needed for decompression:

📍 HUFFMAN stores:
   - Frequency table (JSON format): {byte: frequency, ...}
   - 4-byte header length indicator
   - Padding information (1 byte)
   
   Example: 28-byte file → 91-byte compressed
   - Original data: 28 bytes
   - Frequency header: ~50 bytes
   - Result: 28 + 50+ = 91 bytes (EXPANSION!)

📍 LZW stores:
   - No frequency table
   - Just 2-byte codes for each symbol
   - Less overhead than Huffman
""")

print("\n2️⃣  SMALL FILES")
print("-" * 80)
print("""
For small files, overhead is proportionally large:

File Size    | Overhead  | % Overhead
-------------|-----------|----------
100 bytes    | 50 bytes  | 50%  ❌ Compression hurts
1 KB         | 50 bytes  | 5%   ⚠️  Borderline
10 KB        | 50 bytes  | 0.5% ✅ Overhead negligible
1 MB         | 50 bytes  | 0%   ✅ Overhead invisible

For your 28-byte file: 50-byte overhead = 178% increase in size!
""")

print("\n3️⃣  ALREADY COMPRESSED FILES")
print("-" * 80)
print("""
Some file formats are ALREADY compressed:

File Type    | Compression State | Recompress Result
-------------|-------------------|------------------
PNG/JPG      | Already compressed| ❌ Gets BIGGER (adding headers to compressed data)
ZIP/RAR      | Already compressed| ❌ Gets BIGGER
MP3/MP4      | Already compressed| ❌ Gets BIGGER
EXE/DLL      | Not optimized     | ⚠️  May expand (code has low redundancy)

Your screenshot.png:
- Original: 4.2 MB (already PNG compressed)
- After Huffman: Would be ~4.2+ MB (just adds headers, no gain)
""")

print("\n4️⃣  HIGH-ENTROPY DATA (Random/No Patterns)")
print("-" * 80)
print("""
Data with no patterns can't be compressed:

Data Type          | Entropy   | Pattern  | Compress?
-------------------|-----------|----------|----------
Text (lots of 'e')  | 4-5 bits  | High     | ✅ YES
Code                | 5-6 bits  | Medium   | ✅ Maybe
Binary/Random       | 7-8 bits  | None     | ❌ NO
Already compressed  | 7.99 bits | Max      | ❌ NO

Your test.txt: 363 bytes, Entropy 3.11 bits = High redundancy = ✅ Compresses well
Your screenshot: 4.2MB, Entropy 7.99 bits = Max randomness = ❌ Won't compress
""")

print("\n5️⃣  ALGORITHM-SPECIFIC REASONS")
print("-" * 80)
print("""
HUFFMAN:
  - Creates frequency table as JSON (text format - inefficient!)
  - Adds 4-byte length header
  - Problem: Overhead is FIXED, doesn't scale with file size
  - Best for: Large files with HIGH redundancy
  - Worst for: Small files

LZW:
  - Builds dictionary on-the-fly
  - No header needed
  - Problem: 2-byte codes add overhead for small alphabet
  - Best for: Files with repeating patterns (text, code)
  - Worst for: Random/binary data
""")

print("\n" + "=" * 80)
print("VISUAL COMPARISON: Your Test Results")
print("=" * 80)

# Show the actual results
files = [
    ("comp/test.txt", 28, 91, -225),  # Huffman
    ("test.txt", 363, 305, 16),        # LZW 
    ("screenshot.png", 4235331, 4235331, 0),  # Would not compress
]

print(f"\n{'File':<25} {'Original':<12} {'Compressed':<12} {'Result':<15}")
print("-" * 80)

for filename, original, compressed, reduction in files:
    if reduction < 0:
        result = f"🔴 {abs(reduction):.0f}% BIGGER"
    elif reduction == 0:
        result = "➖ No change"
    else:
        result = f"🟢 {reduction:.0f}% smaller"
    
    print(f"{filename:<25} {original:<12,} {compressed:<12,} {result:<15}")

print("\n" + "=" * 80)
print("KEY TAKEAWAY")
print("=" * 80)
print("""
✅ Compression helps when:
   - File is LARGE (>1 KB minimum)
   - Data has PATTERNS/REDUNDANCY
   - Data is NOT already compressed

❌ Compression hurts when:
   - File is SMALL (overhead > savings)
   - File is ALREADY compressed (PNG, ZIP, MP3)
   - Data is HIGH-ENTROPY (random, binary)
   - Data has NO patterns

💡 RULE OF THUMB:
   - Overhead is typically 50-100+ bytes per algorithm
   - Compression is only worthwhile if file saves more than overhead
   - For files < 1 KB: Usually NOT worth it
   - For files > 100 KB with patterns: Definitely worth it
""")

print("=" * 80)
