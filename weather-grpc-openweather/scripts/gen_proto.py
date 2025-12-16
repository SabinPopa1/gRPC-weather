import pathlib
import subprocess
import sys
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROTO_DIR = ROOT / "proto"
OUT_DIR = ROOT / "proto_gen"

def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    protos = [str(p) for p in PROTO_DIR.glob("*.proto")]
    if not protos:
        print(f"No .proto files found in {PROTO_DIR}")
        return 1

    cmd = [
        sys.executable, "-m", "grpc_tools.protoc",
        f"-I{PROTO_DIR}",
        f"--python_out={OUT_DIR}",
        f"--grpc_python_out={OUT_DIR}",
        *protos,
    ]
    print("Running:", " ".join(cmd))
    subprocess.check_call(cmd)

    (OUT_DIR / "__init__.py").write_text("", encoding="utf-8")

    # Make imports package-relative inside *_pb2_grpc.py
    for p in OUT_DIR.glob("*_pb2_grpc.py"):
        txt = p.read_text(encoding="utf-8")
        fixed = re.sub(r"^import (.+_pb2) as", r"from . import \1 as", txt, flags=re.M)
        if fixed != txt:
            p.write_text(fixed, encoding="utf-8")

    print("Generated to:", OUT_DIR)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
