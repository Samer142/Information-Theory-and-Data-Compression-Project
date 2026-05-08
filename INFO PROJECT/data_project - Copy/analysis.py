import time
import os
import json
import heapq
import struct
import math
from collections import Counter

print("=" * 80)
print("COMPRESSION ALGORITHMS COMPARATIVE ANALYSIS")
print("=" * 80)

# ==================== ENTROPY CALCULATION ====================
def calculate_entropy(data):
    if not data:
        return 0.0
    
    freq = Counter(data)
    total = len(data)
    entropy = 0.0
    
    for count in freq.values():
        p = count / total
        entropy -= p * math.log2(p)
    
    return entropy

# ==================== HUFFMAN IMPLEMENTATION ====================
class HuffmanNode:
    def __init__(self, byte_val, frequency):
        self.byte_val = byte_val
        self.frequency = frequency
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.frequency < other.frequency

def huffman_compress(file_data):
    frequencies = {}
    for byte in file_data:
        frequencies[byte] = frequencies.get(byte, 0) + 1
    
    heap = []
    for byte_val, freq in frequencies.items():
        heapq.heappush(heap, HuffmanNode(byte_val, freq))
    
    if len(heap) == 1:
        node = heapq.heappop(heap)
        root = HuffmanNode(None, node.frequency)
        root.left = node
        heapq.heappush(heap, root)
    
    while len(heap) > 1:
        node1 = heapq.heappop(heap)
        node2 = heapq.heappop(heap)
        merged = HuffmanNode(None, node1.frequency + node2.frequency)
        merged.left = node1
        merged.right = node2
        heapq.heappush(heap, merged)
    
    root = heapq.heappop(heap)
    
    codes_mapping = {}
    def generate_codes(node, code):
        if node is None:
            return
        if node.byte_val is not None:
            codes_mapping[node.byte_val] = code if code else "0"
            return
        generate_codes(node.left, code + "0")
        generate_codes(node.right, code + "1")
    
    generate_codes(root, "")
    
    encoded_text = ""
    for byte in file_data:
        encoded_text += codes_mapping[byte]
    
    extra_padding = 8 - len(encoded_text) % 8
    encoded_text += "0" * extra_padding
    padded_info = "{0:08b}".format(extra_padding)
    encoded_text = padded_info + encoded_text
    
    byte_array = bytearray()
    for i in range(0, len(encoded_text), 8):
        byte_array.append(int(encoded_text[i:i+8], 2))
    
    header_dict = {str(k): v for k, v in frequencies.items()}
    header_json = json.dumps(header_dict).encode('utf-8')
    header_length = len(header_json).to_bytes(4, byteorder='big')
    
    return header_length + header_json + bytes(byte_array)

# ==================== LZW IMPLEMENTATION ====================
def lzw_compress(data):
    dictionary = {bytes([i]): i for i in range(256)}
    current = b""
    result = []
    code = 256
    
    for byte in data:
        byte = bytes([byte])
        combined = current + byte
        if combined in dictionary:
            current = combined
        else:
            result.append(dictionary[current])
            if code < 65535:
                dictionary[combined] = code
                code += 1
            current = byte
    
    if current:
        result.append(dictionary[current])
    
    compressed_bytes = b''.join(struct.pack('>H', idx) for idx in result)
    return compressed_bytes

# ==================== READ TEST FILES ====================
files_to_analyze = []

print("\n📂 FILE SELECTION FOR ANALYSIS")
print("-" * 80)

# Check for marker file that tracks last compressed file
if os.path.exists('.last_compressed'):
    with open('.last_compressed', 'r') as marker:
        original_path = marker.read().strip()
    
    if os.path.exists(original_path):
        with open(original_path, 'rb') as f:
            file_data = f.read()
        files_to_analyze.append((os.path.basename(original_path), file_data))
        print(f"Using last compressed file: {original_path}")
        print(f"  ✓ Loaded: {os.path.basename(original_path)} ({len(file_data)} bytes)")
    else:
        print(f"  ✗ Original file not found: {original_path}")
        print("\nUsing default files...")
else:
    print("No recently compressed file found. Using default files...")

# Fallback to defaults if no marker or original not found
if not files_to_analyze:
    file1_path = os.path.join("comp", "test.txt")
    if os.path.exists(file1_path):
        with open(file1_path, 'rb') as f:
            files_to_analyze.append(("comp/test.txt", f.read()))
    file2_path = "test.txt"
    if os.path.exists(file2_path):
        with open(file2_path, 'rb') as f:
            files_to_analyze.append(("test.txt", f.read()))

if not files_to_analyze:
    print("❌ No test files found!")
    exit()

# ==================== ENTROPY ANALYSIS ====================
print("\n1. ENTROPY ANALYSIS H(X) = -∑ p(x) log₂ p(x)")
print("-" * 80)

file_data = {}
for filename, data in files_to_analyze:
    entropy = calculate_entropy(data)
    file_data[filename] = data
    theoretical_min = len(data) * entropy / 8
    
    print(f"\n{filename}:")
    print(f"  Original size: {len(data)} bytes")
    print(f"  Unique bytes: {len(set(data))}")
    print(f"  Entropy H(X): {entropy:.4f} bits/byte")
    print(f"  Theoretical min size: {theoretical_min:.2f} bytes")

# ==================== HUFFMAN COMPRESSION ====================
print("\n\n2. HUFFMAN vs LZW COMPRESSION COMPARISON")
print("-" * 80)

results = []

for filename, data in files_to_analyze:
    print(f"\n{'='*80}")
    print(f"FILE: {filename} ({len(data)} bytes)")
    print(f"{'='*80}")
    
    # Test Huffman on this file
    print(f"\n📊 HUFFMAN CODING:")
    start = time.perf_counter()
    huffman_compressed = huffman_compress(data)
    huffman_time = time.perf_counter() - start
    
    huffman_ratio = len(data) / len(huffman_compressed) if len(huffman_compressed) > 0 else 0
    huffman_reduction = ((len(data) - len(huffman_compressed)) / len(data)) * 100
    
    print(f"  Original size:      {len(data):>10} bytes")
    print(f"  Compressed size:    {len(huffman_compressed):>10} bytes")
    print(f"  Compression ratio:  {huffman_ratio:>10.2f}x")
    print(f"  Space change:       {huffman_reduction:>10.1f}% {'🔴 expansion' if huffman_reduction < 0 else '🟢 reduction'}")
    print(f"  Compression time:   {huffman_time:>10.6f} seconds")
    
    # Test LZW on the SAME file
    print(f"\n📊 LZW CODING:")
    start = time.perf_counter()
    lzw_compressed = lzw_compress(data)
    lzw_time = time.perf_counter() - start
    
    lzw_ratio = len(data) / len(lzw_compressed) if len(lzw_compressed) > 0 else 0
    lzw_reduction = ((len(data) - len(lzw_compressed)) / len(data)) * 100
    
    print(f"  Original size:      {len(data):>10} bytes")
    print(f"  Compressed size:    {len(lzw_compressed):>10} bytes")
    print(f"  Compression ratio:  {lzw_ratio:>10.2f}x")
    print(f"  Space change:       {lzw_reduction:>10.1f}% {'🔴 expansion' if lzw_reduction < 0 else '🟢 reduction'}")
    print(f"  Compression time:   {lzw_time:>10.6f} seconds")
    
    # Comparison
    print(f"\n🏆 WINNER FOR THIS FILE:")
    if huffman_ratio > lzw_ratio:
        print(f"  ✅ HUFFMAN wins - {((huffman_ratio/lzw_ratio - 1) * 100):.1f}% better compression")
    elif lzw_ratio > huffman_ratio:
        print(f"  ✅ LZW wins - {((lzw_ratio/huffman_ratio - 1) * 100):.1f}% better compression")
    else:
        print(f"  🤝 TIE - both achieve same compression")
    
    # Store results for summary
    results.append({
        'file': filename,
        'size': len(data),
        'huffman_compressed': len(huffman_compressed),
        'huffman_ratio': huffman_ratio,
        'huffman_reduction': huffman_reduction,
        'huffman_time': huffman_time,
        'lzw_compressed': len(lzw_compressed),
        'lzw_ratio': lzw_ratio,
        'lzw_reduction': lzw_reduction,
        'lzw_time': lzw_time,
    })

# ==================== MEMORY EFFICIENCY ====================
print("\n\n3. MEMORY EFFICIENCY & DATA STRUCTURES")
print("-" * 80)

print(f"\nHuffman Coding:")
print(f"  - Algorithm: Static Huffman tree")
print(f"  - Memory: O(unique_bytes) - low and predictable")
print(f"  - Best for: Files with repeating patterns")
print(f"  - Overhead: JSON frequency table in header")
print(f"  - Problem: Large overhead for small files")

print(f"\nLZW Coding:")
print(f"  - Algorithm: Dynamic dictionary (0-65535 entries)")
print(f"  - Memory: O(dictionary_size) - grows dynamically")
print(f"  - Best for: Repetitive data and text")
print(f"  - Overhead: None (2 bytes per code)")
print(f"  - Advantage: No preprocessing needed")

# ==================== SUMMARY TABLE ====================
print("\n\n4. SUMMARY - ALL FILES COMPARED")
print("-" * 80)

if results:
    print(f"\n{'FILE':<30} {'Algorithm':<12} {'Ratio':<10} {'Reduction':<12} {'Time':<12}")
    print("-" * 80)
    
    for r in results:
        print(f"{r['file']:<30} {'Huffman':<12} {r['huffman_ratio']:<10.2f}x {r['huffman_reduction']:<12.1f}% {r['huffman_time']:<12.6f}s")
        print(f"{'':30} {'LZW':<12} {r['lzw_ratio']:<10.2f}x {r['lzw_reduction']:<12.1f}% {r['lzw_time']:<12.6f}s")
        
        # Winner for this file
        if r['huffman_ratio'] > r['lzw_ratio']:
            winner = "✅ HUFFMAN"
        elif r['lzw_ratio'] > r['huffman_ratio']:
            winner = "✅ LZW"
        else:
            winner = "🤝 TIE"
        print(f"{'':30} {winner:<12}\n")

print("\n" + "=" * 80)
print("✅ ANALYSIS COMPLETE")
print("=" * 80)
print("\n📝 KEY INSIGHTS:")
print("  - Test the SAME file with BOTH algorithms")
print("  - See which algorithm gives you better compression")
print("  - Check the time and memory tradeoffs")
print("  - Choose based on your file type and needs")
print("=" * 80)

# Save results to JSON for the web dashboard
try:
    os.makedirs('data', exist_ok=True)
    stats_data = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "files": []
    }
    for r in results:
        # Get entropy which is calculated earlier
        entropy = 0
        if r['file'] in file_data:
            entropy = calculate_entropy(file_data[r['file']])
            
        stats_data["files"].append({
            "name": r['file'],
            "original_size": r['size'],
            "huffman_compressed_size": r['huffman_compressed'],
            "lzw_compressed_size": r['lzw_compressed'],
            "huffman_ratio": r['huffman_ratio'],
            "lzw_ratio": r['lzw_ratio'],
            "huffman_reduction": r['huffman_reduction'],
            "lzw_reduction": r['lzw_reduction'],
            "huffman_time": r['huffman_time'],
            "lzw_time": r['lzw_time'],
            "entropy": entropy
        })
        
    with open('data/stats.json', 'w', encoding='utf-8') as f:
        json.dump(stats_data, f, indent=4)
except Exception as e:
    print(f"Could not save stats.json: {e}")

