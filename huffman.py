import os
import sys
import heapq
class Node:
    def __init__(self, byte=None, frequency=0, left=None, right=None):
        self.byte = byte
        self.frequency = frequency
        self.left = left
        self.right = right
        self.min_byte = byte if byte is not None else min(left.min_byte, right.min_byte)
def build_tree(frequencies):
    heap = []
    serial = 0
    for byte in range(256):
        if frequencies[byte] > 0:
            node = Node(byte, frequencies[byte])
            heapq.heappush(heap, (node.frequency, node.min_byte, serial, node))
            serial += 1
    if not heap:
        return None
    while len(heap) > 1:
        first = heapq.heappop(heap)[3]
        second = heapq.heappop(heap)[3]
        parent = Node(frequency=first.frequency + second.frequency, left=first, right=second)
        heapq.heappush(heap, (parent.frequency, parent.min_byte, serial, parent))
        serial += 1
    return heap[0][3]
def generate_codes(root):
    codes = {}
    def traverse(node, path):
        if node.byte is not None:
            codes[node.byte] = path
            return
        traverse(node.left, path + "0")
        traverse(node.right, path + "1")
    if root is not None and root.byte is not None:
        codes[root.byte] = ""
    elif root is not None:
        traverse(root, "")
    return codes
def pack_bits(data, codes):
    bits = ""
    for byte in data:
        bits += codes[byte]
    payload = bytearray()
    for i in range(0, len(bits), 8):
        chunk = bits[i:i + 8]
        if len(chunk) < 8:
            chunk += "0" * (8 - len(chunk))
        payload.append(int(chunk, 2))
    return bytes(payload)
def compress(input_file, output_file):
    with open(input_file, "rb") as file:
        data = file.read()
    frequencies = [0] * 256
    for byte in data:
        frequencies[byte] += 1
    root = build_tree(frequencies)
    codes = generate_codes(root)
    k = sum(1 for frequency in frequencies if frequency > 0)
    header = "HUF1\n"
    header += str(k) + "\n"
    for byte in range(256):
        if frequencies[byte] > 0:
            header += str(byte) + " " + str(frequencies[byte]) + "\n"
    header = header.encode("ascii")
    payload = pack_bits(data, codes)
    with open(output_file, "wb") as file:
        file.write(header)
        file.write(payload)
    original_size = len(data)
    archive_size = len(header) + len(payload)
    print("Original size:", original_size, "bytes")
    print("Archive size:", archive_size, "bytes")
    if original_size == 0:
        print("Percentage saved: N/A")
    else:
        saved = 100 * (1 - archive_size / original_size)
        print("Percentage saved: {:.2f}%".format(saved))
def parse_number(text):
    value = int(text)
    if str(value).encode("ascii") != text:
        raise ValueError("Invalid number")
    return value
def read_header(data):
    position = 0
    def read_line():
        nonlocal position
        end = data.find(b"\n", position)
        if end == -1:
            raise ValueError("Incomplete archive header")
        line = data[position:end]
        position = end + 1
        return line
    if read_line() != b"HUF1":
        raise ValueError("Invalid archive signature")
    try:
        k = parse_number(read_line())
    except ValueError:
        raise ValueError("Invalid distinct byte count")
    if k < 0 or k > 256:
        raise ValueError("Distinct byte count must be between 0 and 256")
    frequencies = [0] * 256
    previous_byte = -1
    for _ in range(k):
        line = read_line()
        try:
            parts = line.split(b" ")
            if len(parts) != 2:
                raise ValueError
            byte = parse_number(parts[0])
            frequency = parse_number(parts[1])
        except ValueError:
            raise ValueError("Invalid frequency table entry")
        if byte < 0 or byte > 255:
            raise ValueError("Invalid byte value")
        if byte <= previous_byte:
            raise ValueError("Frequency table is not in ascending order")
        if frequency <= 0:
            raise ValueError("Frequency must be positive")
        frequencies[byte] = frequency
        previous_byte = byte
    return frequencies, data[position:]
def decompress(input_file, output_file):
    with open(input_file, "rb") as file:
        archive = file.read()
    frequencies, payload = read_header(archive)
    total_bytes = sum(frequencies)
    root = build_tree(frequencies)
    codes = generate_codes(root)
    bit_count = sum(frequencies[byte] * len(code) for byte, code in codes.items())
    if len(payload) > (bit_count + 7) // 8:
        raise ValueError("Unexpected data after payload")
    if root is None:
        if payload:
            raise ValueError("Unexpected payload in empty archive")
        restored = bytearray()
    elif root.byte is not None:
        if payload:
            raise ValueError("Unexpected payload for single-byte archive")
        restored = bytearray([root.byte]) * root.frequency
    else:
        restored = bytearray()
        current = root
        for byte in payload:
            for bit_position in range(7, -1, -1):
                bit = (byte >> bit_position) & 1
                if bit == 0:
                    current = current.left
                else:
                    current = current.right
                if current is None:
                    raise ValueError("Invalid Huffman payload")
                if current.byte is not None:
                    restored.append(current.byte)
                    current = root
                    if len(restored) == total_bytes:
                        break
            if len(restored) == total_bytes:
                break
        if len(restored) != total_bytes:
            raise ValueError("Payload ended before all bytes were decoded")
    for byte in range(256):
        if restored.count(byte) != frequencies[byte]:
            raise ValueError("Decoded data does not match frequency table")
    with open(output_file, "wb") as file:
        file.write(restored)
    print("Decompression successful")
    print("Restored size:", len(restored), "bytes")
def main():
    try:
        if len(sys.argv) != 4:
            print("Usage:")
            print("python huffman.py compress input.txt output.huf")
            print("python huffman.py decompress input.huf restored.txt")
            return
        operation = sys.argv[1]
        input_file = sys.argv[2]
        output_file = sys.argv[3]
        if os.path.exists(output_file) and os.path.samefile(input_file, output_file):
            raise ValueError("Input and output must be different files")
        if operation == "compress":
            compress(input_file, output_file)
        elif operation == "decompress":
            decompress(input_file, output_file)
        else:
            print("Error: Unknown operation")
            sys.exit(1)
    except (OSError, ValueError) as error:
        print("Error:", error)
        sys.exit(1)
    except (MemoryError, OverflowError):
        print("Error: Stored frequencies are too large to restore")
        sys.exit(1)
if __name__ == "__main__":
    main()