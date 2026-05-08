import os
import random

# --- HAMMING LOGIC ---
def get_parity(bits, indices):
    parity = 0
    for idx in indices:
        parity ^= bits[idx - 1]
    return parity

def encode_nibble(data_4bits):
    res = [0] * 7
    # Data bits at 3, 5, 6, 7
    res[2], res[4], res[5], res[6] = data_4bits[0], data_4bits[1], data_4bits[2], data_4bits[3]
    res[0] = get_parity(res, [3, 5, 7])  # P1
    res[1] = get_parity(res, [3, 6, 7])  # P2
    res[3] = get_parity(res, [5, 6, 7])  # P4
    return res

def decode_and_repair_block(block_7bits):
    """
    Actually performs the bit-flip correction logic on the 7-bit block.
    """
    s1 = get_parity(block_7bits, [1, 3, 5, 7])
    s2 = get_parity(block_7bits, [2, 3, 6, 7])
    s4 = get_parity(block_7bits, [4, 5, 6, 7])
    
    syndrome = (s4 << 2) | (s2 << 1) | s1
    
    corrected_block = list(block_7bits)
    if syndrome != 0:
        # The 'Syndrome' tells us the EXACT bit position (1-7) that is wrong
        # We flip it back to its original state.
        corrected_block[syndrome - 1] ^= 1
    
    # Return the repaired 4 data bits
    return [corrected_block[2], corrected_block[4], corrected_block[5], corrected_block[6]]

def bits_to_bytes(bit_list):
    byte_list = bytearray()
    for i in range(0, len(bit_list), 8):
        byte_chunk = bit_list[i:i+8]
        if len(byte_chunk) < 8:
            byte_chunk += [0] * (8 - len(byte_chunk))
        byte_val = int("".join(map(str, byte_chunk)), 2)
        byte_list.append(byte_val)
    return byte_list

# --- THE THREE-FILE PIPELINE ---
def process_file_operation(path):
    if not os.path.exists(path): 
        print(f"❌ File not found: {path}")
        return None
    base = os.path.basename(path)

    # 1. Read original file bits
    source_bits = []
    with open(path, 'rb') as f:
        for byte in f.read():
            source_bits.extend([int(x) for x in bin(byte)[2:].zfill(8)])

    # 2. ENCODE: 4 bits -> 7 bits
    encoded_blocks = []
    for i in range(0, len(source_bits), 4):
        chunk = source_bits[i:i+4]
        if len(chunk) < 4: chunk += [0] * (4-len(chunk))
        encoded_blocks.append(encode_nibble(chunk))

    # 3. CORRUPT: Flip exactly one bit in every 7-bit block
    print("\n--- Injecting Errors (1 per block) ---")
    corrupted_stream_7bit = []
    for block in encoded_blocks:
        corrupted_block = list(block)
        err_pos = random.randint(0, 6)
        corrupted_block[err_pos] ^= 1
        corrupted_stream_7bit.append(corrupted_block)

    # Save the 'Corrupted' version (showing the damage)
    # We take the raw data bits from the damaged blocks
    damaged_data_bits = []
    for b in corrupted_stream_7bit:
        damaged_data_bits.extend([b[2], b[4], b[5], b[6]])
    
    corrupted_path = os.path.join("results", f"corrupted_{base}")
    with open(corrupted_path, 'wb') as f:
        f.write(bits_to_bytes(damaged_data_bits))

    # 4. REPAIR: Use the 7-bit blocks to find and fix the errors
    print("--- Repairing Corrupted Bits ---")
    restored_bits = []
    errors_fixed = 0
    for block in corrupted_stream_7bit:
        # This function identifies the flipped bit and flips it back
        repaired_nibble = decode_and_repair_block(block)
        restored_bits.extend(repaired_nibble)
        errors_fixed += 1

    # 5. Save the repaired data
    # (Trimming logic to ensure file size matches original if necessary)
    final_output = bits_to_bytes(restored_bits)[:os.path.getsize(path)]
    
    corrected_path = os.path.join("results", f"corrected_{base}")
    with open(corrected_path, 'wb') as f:
        f.write(final_output)

    print(f"✅ Result: '{corrected_path}'.")
    return {"corrupted": corrupted_path, "corrected": corrected_path, "errors": errors_fixed}

def run_project():
    path = input("Enter file path: ").strip().strip('"')
    process_file_operation(path)

if __name__ == "__main__":
    run_project()