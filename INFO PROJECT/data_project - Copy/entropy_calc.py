import math
import os

def calculate_entropy(file_path):
    with open(file_path, 'rb') as f:
        data = f.read()

    if not data:
        return 0.0

    # Calculate frequencies
    freq = {}
    for byte in data:
        freq[byte] = freq.get(byte, 0) + 1

    total = len(data)
    entropy = 0.0

    for count in freq.values():
        p = count / total
        entropy -= p * math.log2(p)

    return entropy

# Calculate for both files
file1 = os.path.join("comp", "test.txt")
file2 = "test.txt"

if os.path.exists(file1):
    print("Entropy of comp/test.txt:", calculate_entropy(file1))
if os.path.exists(file2):
    print("Entropy of test.txt:", calculate_entropy(file2))

# Also print sizes
print("Size of comp/test.txt:", os.path.getsize(file1), "bytes")
print("Size of test.txt:", os.path.getsize(file2), "bytes")