import os
import struct

# =========================
# � Setup Directories
# =========================
COMPRESS_DIR = "comp"
if not os.path.exists(COMPRESS_DIR):
    os.makedirs(COMPRESS_DIR)

# =========================
# �🔹 LZW Pro Functions
# =========================

def lzw_compress(data):
    # نستخدم Dictionary يبدأ بـ 256 قيمة (بايتات)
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
            # إضافة للقادم (بحد أقصى معين عشان الميموري)
            if code < 65535: # استخدام 2 بايت (16-bit) للقيم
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

# =========================
# 🔥 Main Interface
# =========================

def compress_file_operation(filename):
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return
    with open(filename, 'rb') as f:
        data = f.read()
    
    compressed_indices = lzw_compress(data)
    base_name = os.path.basename(filename)
    output_path = os.path.join(COMPRESS_DIR, base_name + ".lzw")
    with open(output_path, 'wb') as f:
        for index in compressed_indices:
            f.write(struct.pack('>H', index))
    
    with open('.last_compressed', 'w') as marker:
        marker.write(filename)
    return output_path

def decompress_file_operation(filename):
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return
    compressed = []
    with open(filename, 'rb') as f:
        while True:
            chunk = f.read(2)
            if not chunk: break
            compressed.append(struct.unpack('>H', chunk)[0])
    
    result = lzw_decompress(compressed)
    output_name = "restored_" + os.path.basename(filename).replace(".lzw", "")
    output_path = os.path.join(COMPRESS_DIR, output_name)
    with open(output_path, 'wb') as f:
        f.write(result)
    return output_path

def main():
    while True:
        print("\n--- LZW Compression Tool ---")
        print("1- Compress File")
        print("2- Decompress File")
        print("3- View Comparative Analysis (Huffman vs LZW)")
        print("4- Exit")
        choice = input("Choose: ")

        if choice == "1":
            print("\nCompress a file")
            filename = input("File path: ").strip().strip('"')
            if filename:
                compress_file_operation(filename)

        elif choice == "2":
            print("\nDecompress a file")
            filename = input("File path: ").strip().strip('"')
            if filename:
                decompress_file_operation(filename)

        elif choice == "3":
            print("\n📊 Launching Comparative Analysis...")
            import subprocess
            import sys
            subprocess.run([sys.executable, "analysis.py"])

        elif choice == "4":
            print("Bye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()