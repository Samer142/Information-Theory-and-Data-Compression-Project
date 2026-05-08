import time
import os
import json
import heapq
import struct

# Import Huffman functions
def calculate_byte_frequencies(file_data):
    frequencies = {}
    for byte in file_data:
        if byte not in frequencies:
            frequencies[byte] = 0
        frequencies[byte] += 1
    return frequencies

class HuffmanNode:
    def __init__(self, byte_val, frequency):
        self.byte_val = byte_val
        self.frequency = frequency
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.frequency < other.frequency

def build_huffman_tree(frequencies):
    heap = []
    for byte_val, freq in frequencies.items():
        new_node = HuffmanNode(byte_val, freq)
        heapq.heappush(heap, new_node)

    if len(heap) == 1:
        node = heapq.heappop(heap)
        root = HuffmanNode(None, node.frequency)
        root.left = node
        heapq.heappush(heap, root)

    while len(heap) > 1:
        node1 = heapq.heappop(heap)
        node2 = heapq.heappop(heap)
        merged_node = HuffmanNode(None, node1.frequency + node2.frequency)
        merged_node.left = node1
        merged_node.right = node2
        heapq.heappush(heap, merged_node)

    return heapq.heappop(heap)

def generate_huffman_codes(node, current_code, codes_mapping):
    if node is None:
        return
    if node.byte_val is not None:
        codes_mapping[node.byte_val] = current_code
        return
    generate_huffman_codes(node.left, current_code + "0", codes_mapping)
    generate_huffman_codes(node.right, current_code + "1", codes_mapping)

def encode_file_data(file_data, codes_mapping):
    encoded_text = ""
    for byte in file_data:
        encoded_text += codes_mapping[byte]
    return encoded_text

def pad_encoded_data(encoded_text):
    extra_padding = 8 - len(encoded_text) % 8
    for _ in range(extra_padding):
        encoded_text += "0"
    padded_info = "{0:08b}".format(extra_padding)
    encoded_text = padded_info + encoded_text
    return encoded_text

def convert_bits_to_bytes(padded_encoded_text):
    byte_array = bytearray()
    for i in range(0, len(padded_encoded_text), 8):
        byte = padded_encoded_text[i:i + 8]
        byte_array.append(int(byte, 2))
    return byte_array

def huffman_compress(data):
    frequencies = calculate_byte_frequencies(data)
    huffman_tree_root = build_huffman_tree(frequencies)
    codes_mapping = {}
    generate_huffman_codes(huffman_tree_root, "", codes_mapping)
    encoded_text = encode_file_data(data, codes_mapping)
    padded_encoded_text = pad_encoded_data(encoded_text)
    compressed_bytes = convert_bits_to_bytes(padded_encoded_text)

    header_dict = {str(k): v for k, v in frequencies.items()}
    header_json = json.dumps(header_dict).encode('utf-8')
    header_length = len(header_json).to_bytes(4, byteorder='big')

    return header_length + header_json + compressed_bytes

def remove_padding_from_bits(encoded_text):
    padded_info = encoded_text[:8]
    extra_padding = int(padded_info, 2)
    encoded_text = encoded_text[8:]
    encoded_text = encoded_text[:-extra_padding]
    return encoded_text

def decode_bits_to_bytes(encoded_text, root_node):
    current_node = root_node
    decoded_bytes = bytearray()
    for bit in encoded_text:
        if bit == '0':
            current_node = current_node.left
        else:
            current_node = current_node.right
        if current_node.left is None and current_node.right is None:
            decoded_bytes.append(current_node.byte_val)
            current_node = root_node
    return decoded_bytes

def huffman_decompress(compressed_data):
    header_length = int.from_bytes(compressed_data[:4], byteorder='big')
    header_json = compressed_data[4:4+header_length].decode('utf-8')
    header_dict = json.loads(header_json)
    frequencies = {int(k): v for k, v in header_dict.items()}
    huffman_tree_root = build_huffman_tree(frequencies)
    compressed_bytes = compressed_data[4+header_length:]

    bit_string = ""
    for byte in compressed_bytes:
        bits = bin(byte)[2:].rjust(8, '0')
        bit_string += bits

    encoded_text = remove_padding_from_bits(bit_string)
    decompressed_bytes = decode_bits_to_bytes(encoded_text, huffman_tree_root)

    return decompressed_bytes

# LZW functions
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
    return result

def lzw_decompress(compressed):
    dictionary = {i: bytes([i]) for i in range(256)}
    code = 256

    if not compressed: return b""

    current = dictionary[compressed[0]]
    result = bytearray(current)

    for i in range(1, len(compressed)):
        k = compressed[i]
        if k in dictionary:
            entry = dictionary[k]
        elif k == code:
            entry = current + current[:1]
        else:
            raise ValueError("Bad compressed k: %s" % k)

        result.extend(entry)
        if code < 65535:
            dictionary[code] = current + entry[:1]
            code += 1
        current = entry

    return result

# Test files
file1_path = r"d:\INFO PROJECT\data_project - Copy\comp\test.txt"
file2_path = r"d:\INFO PROJECT\data_project - Copy\test.txt"

with open(file1_path, 'rb') as f:
    data1 = f.read()

with open(file2_path, 'rb') as f:
    data2 = f.read()

print("Testing Huffman on comp/test.txt")
start = time.time()
compressed1 = huffman_compress(data1)
compress_time1 = time.time() - start

start = time.time()
decompressed1 = huffman_decompress(compressed1)
decompress_time1 = time.time() - start

print(f"Original size: {len(data1)} bytes")
print(f"Compressed size: {len(compressed1)} bytes")
print(f"Compression ratio: {len(data1)/len(compressed1):.2f}")
print(f"Compression time: {compress_time1:.6f} seconds")
print(f"Decompression time: {decompress_time1:.6f} seconds")
print(f"Data integrity: {data1 == decompressed1}")

print("\nTesting LZW on test.txt")
start = time.time()
compressed2 = lzw_compress(data2)
compress_time2 = time.time() - start

# Convert to bytes for size
compressed2_bytes = b''.join(struct.pack('>H', code) for code in compressed2)

start = time.time()
decompressed2 = lzw_decompress(compressed2)
decompress_time2 = time.time() - start

print(f"Original size: {len(data2)} bytes")
print(f"Compressed size: {len(compressed2_bytes)} bytes")
print(f"Compression ratio: {len(data2)/len(compressed2_bytes):.2f}")
print(f"Compression time: {compress_time2:.6f} seconds")
print(f"Decompression time: {decompress_time2:.6f} seconds")
print(f"Data integrity: {data2 == decompressed2}")

print("\nMemory analysis:")
print("Huffman: Uses frequency dictionary + heap for tree building + codes dictionary")
print("LZW: Uses growing dictionary (up to 65535 entries)")