"""Verify the original pure decoder functions without starting CAN or ROS."""
import ast
from pathlib import Path


CASES = {
    "parse_imu_data_8": ("00fa ff06 0064 ff9c", (2.5, -2.5, 1.0, -100)),
    "parse_imu_data_7": ("fff6 000a 0003e8", (-10, 10, 1000)),
    "parse_imu_data_6": ("fffc18 0003e8", (-1000, 1000)),
    "parse_emg_data": ("0001 0064 0100 ffff", (1, 100, 256, 65535)),
    "parse_insole_data": ("0100 6400 0001 ffff", (1, 100, 256, 65535)),
    "parse_loadcell": ("0100 0001", (1, 256)),
}


def main():
    root = Path(__file__).resolve().parents[1]
    source = root / "scripts" / "logger.py"
    original = ast.parse(source.read_text(encoding="utf-8"))
    functions = [
        node for node in original.body
        if isinstance(node, ast.FunctionDef) and node.name in CASES
    ]
    namespace = {}
    pure_decoders = ast.Module(body=functions, type_ignores=[])
    exec(compile(pure_decoders, source, "exec"), namespace)
    assert len(functions) == len(CASES)
    for name, (payload, expected) in CASES.items():
        decoded = namespace[name](bytes.fromhex(payload))
        assert decoded == expected, (name, decoded, expected)
        print(f"{name}: {decoded}")
    print(f"Verified {len(CASES)} synthetic frames using the original decoders")


if __name__ == "__main__":
    main()
