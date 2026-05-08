import os
import huffman3

try:
    print("Trying to decompress: results/test_huff.txt.huff")
    huffman3.decompress_file_operation("results/test_huff.txt.huff")
    print("Decompress OK")
except Exception as e:
    print("ERROR:", e)
