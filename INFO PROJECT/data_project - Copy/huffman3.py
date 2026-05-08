import os
import json
import heapq

# [Rank 4] El folders di btet3melo automatically f nafs makan el script.
# COMPRESS_DIR: hena bthet el files eli 3yzha t-compress.
# DECOMPRESS_DIR: hena bthet el .huff files eli 3yzha t-decompress.
# RESULTS_DIR: hena htl2a el output ba3d el 3amaleya.
COMPRESS_DIR = "comp"
DECOMPRESS_DIR = "decomp"
RESULTS_DIR = "results"

for folder in [COMPRESS_DIR, DECOMPRESS_DIR, RESULTS_DIR]:
    if not os.path.exists(folder):
        os.makedirs(folder)


# [Rank 1] Da el class bta3 el Node eli hnbny beh el Huffman Tree.
# Kol node shayla el byte (law leaf/wara2a) w el frequency (tkrar) w el left/right childs.
# El internal nodes (msh leaves) byte_val bta3thom btkoon None — di bs nodes rab6 (connector).
class HuffmanNode:
    def __init__(self, byte_val, frequency):
        self.byte_val = byte_val
        self.frequency = frequency
        self.left = None
        self.right = None

    # [Rank 3] El function di 3shan n-compare el nodes b b3d wa7na bn3ml sort gowa el heap.
    # El heap (priority queue) lazem ye3raf meen asgar — da eli b-y7adad meen byetla3 awel.
    def __lt__(self, other):
        return self.frequency < other.frequency


# [Rank 2] Hna bn3d kol character (byte) etkarar kam mara gowa el file.
# El output bta3ha dictionary: {byte_value: count}
# Di el khata el tania f el Huffman — ba3d ma n3raf el bytes, lazem n3raf frequency kol wa7ed.
def calculate_byte_frequencies(file_data):
    frequencies = {}
    for byte in file_data:
        if byte not in frequencies:
            frequencies[byte] = 0
        frequencies[byte] += 1
    return frequencies


# [Rank 1] Da el core bta3 el algorithm — bybny el shagara (Tree) bta3t Huffman.
# El fikra: bna5od el frequencies, n3ml heap (priority queue), w kol mara nakhod
# asghar 2 nodes w n3ml bihom node kbira (Parent) l7d ma yb2a 3ndna Root wa7ed bs.
# El bytes el aktar tkraran bt3melhom codes asgar (a2ser) — w el na2sa bt5odha codes atwal.
def build_huffman_tree(frequencies):
    heap = []
    for byte_val, freq in frequencies.items():
        new_node = HuffmanNode(byte_val, freq)
        heapq.heappush(heap, new_node)

    # Edge case: law el file fih character wa7ed bs, bn3melo root b-ido 3shan el tree msh tfda
    if len(heap) == 1:
        node = heapq.heappop(heap)
        root = HuffmanNode(None, node.frequency)
        root.left = node
        heapq.heappush(heap, root)

    # El loop da bnkammel feeh l7d ma el heap yb2a feeh node wa7ed bas — da el Root
    while len(heap) > 1:
        node1 = heapq.heappop(heap)  # Asghar node (a2al tkrar)
        node2 = heapq.heappop(heap)  # Tania asghar node
        merged_node = HuffmanNode(None, node1.frequency + node2.frequency)
        merged_node.left = node1
        merged_node.right = node2
        heapq.heappush(heap, merged_node)

    return heapq.heappop(heap)


# [Rank 2] Hna bn-traverse (nmshy) 3la el shagara 3shan ntl3 el codes (0 w 1) l kol character.
# Kol ma roh shemal + "0", kol ma roh yemeen + "1".
# El leaves (el bytes el 7a2i2ya) hya eli bt-akhod el codes — msh el internal nodes.
def generate_huffman_codes(node, current_code, codes_mapping):
    if node is None:
        return

    # Law el node di leaf (feeha byte) — segel el code bta3ha
    if node.byte_val is not None:
        codes_mapping[node.byte_val] = current_code
        return

    generate_huffman_codes(node.left, current_code + "0", codes_mapping)
    generate_huffman_codes(node.right, current_code + "1", codes_mapping)


# [Rank 3] Bnbdl kol byte f el file bl Huffman code bta3o (masalan 'A' → "101").
# El output bta3ha string tawela mn 0s w 1s tmsl el file kolo b3d el compression.
def encode_file_data(file_data, codes_mapping):
    encoded_text = ""
    for byte in file_data:
        encoded_text += codes_mapping[byte]
    return encoded_text


# [Rank 3] 3shan el bits tb2a mn mod3afat el 8 (1 byte = 8 bits), bn-pad b asfar f el akher.
# Bnkhazzen kam zero 7atena f awel byte 3shan n3raf nshelhom sa7 wa7na bn-decompress.
def pad_encoded_data(encoded_text):
    extra_padding = 8 - len(encoded_text) % 8
    for _ in range(extra_padding):
        encoded_text += "0"
    padded_info = "{0:08b}".format(extra_padding)
    encoded_text = padded_info + encoded_text
    return encoded_text


# [Rank 3] Bn7awel el string (0s w 1s) l actual bytes 3shan nktbha f el file.
# El binary string msh bytktebeesh directly — lazem t-it7awel l bytes (8 bits kol mara).
def convert_bits_to_bytes(padded_encoded_text):
    byte_array = bytearray()
    for i in range(0, len(padded_encoded_text), 8):
        byte = padded_encoded_text[i:i + 8]
        byte_array.append(int(byte, 2))
    return byte_array


# [Rank 1] Di el function el kbera bta3t el COMPRESSION.
# Btabl el file mn ay path (full path aw esm bs), bt3melo compress,
# w bt-save el frequencies dictionary f el header gowa el .huff file
# 3shan el decompression yb2a mnfsl (independent) — msh mohtag el original file.
def compress_file_operation(file_name):
    # Bensheel el quotes law el user 7athom 7awl el path
    file_name = file_name.strip().strip('"')

    # [Rank 4] Bndawar 3la el file: awel f el path el kamela, w law msh laye2 ngarab f comp folder
    if os.path.exists(file_name):
        input_path = file_name
    elif ':' not in file_name and os.path.exists(os.path.join(COMPRESS_DIR, file_name)):
        input_path = os.path.join(COMPRESS_DIR, file_name)
    else:
        input_path = file_name

    if not os.path.exists(input_path):
        print(f"❌ Error: File not found!")
        print(f"   Tried: {file_name}")
        if ':' not in file_name:
            print(f"   Tried: {os.path.join(COMPRESS_DIR, file_name)}")
        return

    base_name = os.path.basename(input_path)
    output_path = os.path.join(RESULTS_DIR, base_name + ".huff")

    with open(input_path, 'rb') as file:
        file_data = file.read()

    if not file_data:
        print("Empty file!")
        return

    # El steps el asasya bta3t el Huffman compression:
    frequencies = calculate_byte_frequencies(file_data)      # Step 1: E7sab el frequencies
    huffman_tree_root = build_huffman_tree(frequencies)       # Step 2: Bna el tree
    codes_mapping = {}
    generate_huffman_codes(huffman_tree_root, "", codes_mapping)  # Step 3: Tl3 el codes
    encoded_text = encode_file_data(file_data, codes_mapping)     # Step 4: Encode el data
    padded_encoded_text = pad_encoded_data(encoded_text)           # Step 5: Padding
    compressed_bytes = convert_bits_to_bytes(padded_encoded_text)  # Step 6: Convert l bytes

    # [Rank 2] Bn-save el frequencies f el header gowa el file nafsoh
    # 3shan el decompression yb2a independent — msh mohtag ay file tany barra
    header_dict = {str(k): v for k, v in frequencies.items()}
    header_json = json.dumps(header_dict).encode('utf-8')
    header_length = len(header_json).to_bytes(4, byteorder='big')

    with open(output_path, 'wb') as output_file:
        output_file.write(header_length)    # Awel 4 bytes = 7agm el header
        output_file.write(header_json)      # El header nafso (el frequencies dictionary)
        output_file.write(compressed_bytes) # El data el mad2oota

    # [Rank 4] Marker 3shan analysis.py ye3raf anhy file etcompressed akher 7aga
    with open('.last_compressed', 'w') as marker:
        marker.write(input_path)

    print(f"✅ Compressed successfully! File saved in: {output_path}")
    return output_path


# [Rank 3] Bn-remove el padding eli 7ateno f el compression 3shan nrg3 ll data el as7a.
# Awel byte byollena el padding size — benshilo howa w el zeros eli 7athom.
def remove_padding_from_bits(encoded_text):
    padded_info = encoded_text[:8]
    extra_padding = int(padded_info, 2)
    encoded_text = encoded_text[8:]
    encoded_text = encoded_text[:-extra_padding]
    return encoded_text


# [Rank 2] Hna bn-decode el bits b enena nmshy 3la el shagara:
# Law bit = 0 → roh shemal, law bit = 1 → roh yemeen.
# Law wslna l leaf (node 3ndeha byte_val) → segel el byte w erb3 ll root tany.
def decode_bits_to_bytes(encoded_text, root_node):
    current_node = root_node
    decoded_bytes = bytearray()

    for bit in encoded_text:
        if bit == '0':
            current_node = current_node.left
        else:
            current_node = current_node.right

        # Wslna l leaf → tl3na el byte w nerga3 ll root
        if current_node.left is None and current_node.right is None:
            decoded_bytes.append(current_node.byte_val)
            current_node = root_node

    return decoded_bytes


# [Rank 1] Di el function el kbera bta3t el DECOMPRESSION.
# Bta2ra el header awel 7aga 3shan tbn el Huffman tree tany (independent),
# w b3den tfok el daght wترجع el original file kama kan.
def decompress_file_operation(file_name):
    # Bensheel el quotes law el user 7athom 7awl el path
    file_name = file_name.strip().strip('"')

    # [Rank 4] Bndawar 3la el .huff file: awel f el path el kamela, w law msh laye2 ngarab f decomp folder
    if os.path.exists(file_name):
        input_path = file_name
    elif ':' not in file_name and os.path.exists(os.path.join(DECOMPRESS_DIR, file_name)):
        input_path = os.path.join(DECOMPRESS_DIR, file_name)
    else:
        input_path = file_name

    if not os.path.exists(input_path):
        print(f"❌ Error: File not found!")
        print(f"   Tried: {file_name}")
        if ':' not in file_name:
            print(f"   Tried: {os.path.join(DECOMPRESS_DIR, file_name)}")
        return

    base_name = os.path.basename(input_path)
    original_name = base_name.replace(".huff", "")
    output_path = os.path.join(RESULTS_DIR, "decompressed_" + original_name)

    with open(input_path, 'rb') as file:
        # [Rank 2] Bn2ra el header awel 7aga — feh el frequencies eli 7atenaha wa7na compress
        header_length_bytes = file.read(4)
        if not header_length_bytes:
            print("Empty or corrupted file!")
            return

        header_length = int.from_bytes(header_length_bytes, byteorder='big')
        header_json = file.read(header_length).decode('utf-8')

        # Bnrag3 el dict bta3 el frequencies mn el header w bnbn el tree tany
        # Da el sabab eli el decompression independent — el tree msh mkhzena, el frequencies hya eli mkhzena
        header_dict = json.loads(header_json)
        frequencies = {int(k): v for k, v in header_dict.items()}
        huffman_tree_root = build_huffman_tree(frequencies)

        # Bn2ra b2et el file (el compressed data nafsaha)
        compressed_bytes = file.read()

    # Bn7awel el bytes l bits 3shan nfokha 3la el tree
    bit_string = ""
    for byte in compressed_bytes:
        bits = bin(byte)[2:].rjust(8, '0')
        bit_string += bits

    encoded_text = remove_padding_from_bits(bit_string)
    decompressed_bytes = decode_bits_to_bytes(encoded_text, huffman_tree_root)

    with open(output_path, 'wb') as output_file:
        output_file.write(decompressed_bytes)

    print(f"✅ Decompressed successfully! File saved in: {output_path}")
    return output_path


# [Rank 4] El Main menu — da el user interface el byseer feeh kol 7aga.
# Bywareek el options w bynaddy el functions el s7 7asab el ikhtiyar.
def main():
    while True:
        print("\n--- Huffman Compression Tool ---")
        print("1. Compress a file")
        print("2. Decompress a file")
        print("3. View Comparative Analysis (Huffman vs LZW)")
        print("4. Exit")
        choice = input("Enter your choice (1/2/3/4): ")

        if choice == '1':
            print(f"\nCompress a file")
            print(f"Enter file path (full path or filename):")
            print(f"  - Full path: C:\\Users\\YourName\\file.txt")
            print(f"  - Or just filename (from '{COMPRESS_DIR}' folder): test.txt")
            file_name = input("File path: ").strip()
            if file_name:
                compress_file_operation(file_name)

        elif choice == '2':
            print(f"\nDecompress a file")
            print(f"Enter .huff file path (full path or filename):")
            print(f"  - Full path: C:\\Users\\YourName\\file.txt.huff")
            print(f"  - Or just filename (from '{DECOMPRESS_DIR}' folder): test.txt.huff")
            file_name = input("File path: ").strip()
            if file_name:
                decompress_file_operation(file_name)

        elif choice == '3':
            print("\n📊 Launching Comparative Analysis...")
            import subprocess
            subprocess.run([r"python", "analysis.py"])

        elif choice == '4':
            print("Bye!")
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()