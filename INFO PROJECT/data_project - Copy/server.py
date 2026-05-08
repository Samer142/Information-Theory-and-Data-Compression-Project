import os
import sys
import io
import subprocess
import json
from flask import Flask, render_template, request, jsonify, send_file
import huffman3
import lzw_alg
import hamming

# Force stdout/stderr to utf-8 to handle emojis in print statements
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import random
from hamming import encode_nibble, decode_and_repair_block, bits_to_bytes

def process_noisy_hamming(path, noise_prob):
    if not os.path.exists(path): return None
    base = os.path.basename(path)
    source_bits = []
    with open(path, 'rb') as f:
        original_data = f.read()
        for byte in original_data:
            source_bits.extend([int(x) for x in bin(byte)[2:].zfill(8)])

    encoded_blocks = []
    for i in range(0, len(source_bits), 4):
        chunk = source_bits[i:i+4]
        if len(chunk) < 4: chunk += [0] * (4-len(chunk))
        encoded_blocks.append(encode_nibble(chunk))

    corrupted_stream_7bit = []
    total_injected = 0
    blocks_with_multiple_errors = 0
    for block in encoded_blocks:
        corrupted_block = list(block)
        errors_in_this_block = 0
        for i in range(7):
            if random.random() < noise_prob:
                corrupted_block[i] ^= 1
                errors_in_this_block += 1
                total_injected += 1
        if errors_in_this_block > 1: blocks_with_multiple_errors += 1
        corrupted_stream_7bit.append(corrupted_block)

    damaged_data_bits = []
    for b in corrupted_stream_7bit: damaged_data_bits.extend([b[2], b[4], b[5], b[6]])
    corrupted_path = os.path.join("results", f"corrupted_{base}")
    with open(corrupted_path, 'wb') as f: f.write(bits_to_bytes(damaged_data_bits))

    restored_bits = []
    for block in corrupted_stream_7bit:
        restored_bits.extend(decode_and_repair_block(block))

    final_output = bits_to_bytes(restored_bits)[:len(original_data)]
    corrected_path = os.path.join("results", f"corrected_{base}")
    with open(corrected_path, 'wb') as f: f.write(final_output)

    matches = sum(1 for a, b in zip(original_data, final_output) if a == b)
    integrity = (matches / len(original_data)) * 100 if len(original_data) > 0 else 100

    return {
        "corrupted": corrupted_path,
        "corrected": corrected_path,
        "errors": total_injected,
        "integrity": integrity,
        "multiple": blocks_with_multiple_errors
    }

app = Flask(__name__)

# Ensure directories exist
for folder in ["comp", "decomp", "results", "data"]:
    os.makedirs(folder, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/huffman/compress', methods=['POST'])
def huffman_compress_api():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    filename = file.filename
    if filename == '':
        return jsonify({"error": "No selected file"}), 400

    input_path = os.path.join("comp", filename)
    file.save(input_path)

    try:
        # Call original function
        output_path = huffman3.compress_file_operation(input_path)
        
        if output_path and os.path.exists(output_path):
            return send_file(output_path, as_attachment=True)
        else:
            return jsonify({"error": "Compression failed or file not found"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/huffman/decompress', methods=['POST'])
def huffman_decompress_api():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    filename = file.filename
    if filename == '':
        return jsonify({"error": "No selected file"}), 400

    input_path = os.path.join("decomp", filename)
    file.save(input_path)

    try:
        # Call original function
        output_path = huffman3.decompress_file_operation(input_path)
        
        if output_path and os.path.exists(output_path):
            return send_file(output_path, as_attachment=True)
        else:
            return jsonify({"error": "Decompression failed or file not found"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/lzw/compress', methods=['POST'])
def lzw_compress_api():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    filename = file.filename
    if filename == '':
        return jsonify({"error": "No selected file"}), 400

    input_path = os.path.join("comp", filename)
    file.save(input_path)

    try:
        # Call extracted function
        output_path = lzw_alg.compress_file_operation(input_path)
        
        if output_path and os.path.exists(output_path):
            return send_file(output_path, as_attachment=True)
        else:
            return jsonify({"error": "Compression failed or file not found"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/lzw/decompress', methods=['POST'])
def lzw_decompress_api():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    filename = file.filename
    if filename == '':
        return jsonify({"error": "No selected file"}), 400

    input_path = os.path.join("decomp", filename)
    file.save(input_path)

    try:
        # Call extracted function
        output_path = lzw_alg.decompress_file_operation(input_path)
        
        if output_path and os.path.exists(output_path):
            return send_file(output_path, as_attachment=True)
        else:
            return jsonify({"error": "Decompression failed or file not found"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/hamming/process', methods=['POST'])
def hamming_process_api():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    filename = file.filename
    if filename == '':
        return jsonify({"error": "No selected file"}), 400

    error_mode = request.form.get('error_mode', 'single')
    noise_prob = float(request.form.get('noise_prob', 1.0)) / 100.0

    input_path = os.path.join("comp", filename)
    file.save(input_path)

    try:
        if error_mode == 'single':
            res = hamming.process_file_operation(input_path)
            integrity = 100.0
            multiple = 0
        else:
            res = process_noisy_hamming(input_path, noise_prob)
            integrity = res.get("integrity", 100.0)
            multiple = res.get("multiple", 0)

        if res and os.path.exists(res["corrected"]):
            return jsonify({
                "message": "Hamming applied successfully",
                "corrupted_path": res["corrupted"],
                "corrected_path": res["corrected"],
                "errors_fixed": res["errors"],
                "integrity": integrity,
                "multiple_errors": multiple
            })
        else:
            return jsonify({"error": "Hamming process failed"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze', methods=['GET'])
def analyze_api():
    try:
        # Run analysis.py with UTF-8 encoding to prevent emoji crashes
        my_env = os.environ.copy()
        my_env["PYTHONIOENCODING"] = "utf-8"
        subprocess.run(["python", "analysis.py"], capture_output=True, text=True, encoding="utf-8", env=my_env)
        
        # Read the generated stats.json
        with open('data/stats.json', 'r', encoding='utf-8') as f:
            stats = json.load(f)
            
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/download/<folder>/<filename>', methods=['GET'])
def download_generated_file(folder, filename):
    if folder not in ["comp", "decomp", "results"]:
        return jsonify({"error": "Unauthorized folder"}), 403
    
    path = os.path.join(folder, filename)
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    else:
        return jsonify({"error": "File not found"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
