"""Required tests for huffman.py. Run: python test_huffman.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

PROGRAM = Path(__file__).resolve().parent / "huffman.py"

CASES = {
    "empty": b"",
    "one_byte": b"A" * 1000,
    "banana": b"BANANA",
    "equal": b"ABCD",
    "binary": bytes(range(256)),
    "repetitive": b"BANANA" * 1000,
}


def run(*args):
    result = subprocess.run([sys.executable, str(PROGRAM), *map(str, args)],
                            capture_output=True, text=True)
    return result.stdout + result.stderr


def main():
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        archives = {}
        for name, data in CASES.items():
            source, packed, restored = (folder / f"{name}.{ext}" for ext in ("in", "huf", "out"))
            source.write_bytes(data)
            run("compress", source, packed)
            run("decompress", packed, restored)
            archives[name] = packed.read_bytes()
            assert restored.read_bytes() == data, name
            assert source.read_bytes() == data, name
            size = len(archives[name])
            saved = f"{100 * (1 - size / len(data)):.2f}%" if data else "N/A"
            print(f"PASS {name}: {len(data)} -> {size} bytes, saved {saved}")

        assert archives["empty"] == b"HUF1\n0\n"
        assert archives["one_byte"] == b"HUF1\n1\n65 1000\n"
        assert archives["banana"] == b"HUF1\n3\n65 3\n66 1\n78 2\n\x9b\x00"
        assert archives["equal"].endswith(b"68 1\n\x1b")
        assert len(archives["repetitive"]) < 6000

        good = archives["banana"]
        damaged = {
            "bad signature": b"HUF2" + good[4:],
            "missing table line": good.replace(b"66 1\n", b""),
            "truncated payload": good[:-1],
        }
        for name, data in damaged.items():
            packed, restored = folder / "bad.huf", folder / "bad.out"
            packed.write_bytes(data)
            output = run("decompress", packed, restored)
            assert output.startswith("Error:") and not restored.exists(), name
            print(f"PASS {name}: {output.strip()}")


if __name__ == "__main__":
    main()
