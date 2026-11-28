import gzip
import importlib.util
import json
import sqlite3
import struct
import sys
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/reverse-engineering/scripts/triage.py"
spec = importlib.util.spec_from_file_location("triage", SCRIPT)
triage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(triage)


def make_pe(path: Path) -> None:
    """Minimal PE32+ with one .idata section importing KERNEL32.dll."""
    d = bytearray(0x400)
    d[0:2] = b"MZ"
    struct.pack_into("<I", d, 0x3C, 0x80)
    d[0x80:0x84] = b"PE\x00\x00"
    opt_size = 240
    struct.pack_into("<HHIIIHH", d, 0x84, 0x8664, 1, 0x5F000000, 0, 0, opt_size, 0x22)
    opt = 0x98
    struct.pack_into("<H", d, opt, 0x20B)
    struct.pack_into("<I", d, opt + 16, 0x1000)          # entry RVA
    struct.pack_into("<Q", d, opt + 24, 0x140000000)     # image base
    struct.pack_into("<H", d, opt + 68, 3)               # console
    dd = opt + 112
    struct.pack_into("<II", d, dd + 8, 0x1000, 40)       # import directory
    sec = opt + opt_size
    struct.pack_into("<8sIIII", d, sec, b".idata", 0x200, 0x1000, 0x200, 0x200)
    # import descriptor at file 0x200 (RVA 0x1000); name at RVA 0x1100
    struct.pack_into("<IIIII", d, 0x200, 0, 0, 0, 0x1100, 0)
    d[0x300:0x30D] = b"KERNEL32.dll\x00"
    path.write_bytes(bytes(d))


def test_pe(tmp_path):
    p = tmp_path / "a.exe"
    make_pe(p)
    r = triage.triage(p)
    pe = r["details"]["pe"]
    assert pe["format"] == "PE32+"
    assert pe["machine"] == "x86-64"
    assert pe["subsystem"] == "Windows console"
    assert pe["entry_rva"] == "0x1000"
    assert pe["imported_dlls"] == ["KERNEL32.dll"]
    assert pe["sections"][0]["name"] == ".idata"


def test_elf_self():
    exe = Path(sys.executable).resolve()
    if exe.read_bytes()[:4] != b"\x7fELF":
        return
    r = triage.triage(exe)
    assert r["details"]["elf"]["class"] in ("ELF64", "ELF32")
    assert r["detected"][0].startswith("ELF")


def test_zip_apk_kind(tmp_path):
    p = tmp_path / "app.apk"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("AndroidManifest.xml", b"\x03\x00")
        z.writestr("classes.dex", b"dex\n035\x00")
    r = triage.triage(p)
    assert r["details"]["zip"]["kind"] == "Android APK"


def test_gzip_name_and_embedded(tmp_path):
    inner = tmp_path / "payload.txt"
    inner.write_bytes(b"hello " * 50)
    blob = tmp_path / "blob.bin"
    gz = gzip.compress(inner.read_bytes())
    # gzip header with FNAME flag set, hand-built
    hdr = b"\x1f\x8b\x08\x08" + b"\x00" * 4 + b"\x00\x03" + b"payload.txt\x00"
    (tmp_path / "x.gz").write_bytes(hdr + gz[10:])
    assert triage.triage(tmp_path / "x.gz")["details"]["gzip"]["original_name"] == "payload.txt"
    blob.write_bytes(b"\x00" * 100 + b"\x89PNG\r\n\x1a\n" + b"\x00" * 50)
    offs = [(e["offset"], e["type"]) for e in triage.triage(blob)["embedded_signatures"]]
    assert (100, "PNG image") in offs


def test_sqlite_tables(tmp_path):
    p = tmp_path / "d.db"
    c = sqlite3.connect(p)
    c.execute("create table accounts(id integer, name text)")
    c.commit(); c.close()
    r = triage.triage(p)
    assert "accounts" in r["details"]["sqlite"]["tables_seen"]


def test_interesting_strings(tmp_path):
    p = tmp_path / "s.bin"
    p.write_bytes(b"\x00\x01https://api.example.com/v1/items\x00 10.0.0.1 "
                  b"api_key=ABCDEF1234567890 \x00AKIAABCDEFGHIJKLMNOP\x00")
    i = triage.triage(p)["interesting"]
    assert "https://api.example.com/v1/items" in i["url"]
    assert "10.0.0.1" in i["ipv4"]
    assert i["aws-key"] == ["AKIAABCDEFGHIJKLMNOP"]
    assert i["secret-like"]


def test_entropy_bounds():
    assert triage.entropy(b"") == 0
    assert triage.entropy(b"aaaa") == 0
    assert abs(triage.entropy(bytes(range(256))) - 8.0) < 1e-9


def test_cli_json(tmp_path, capsys):
    p = tmp_path / "t.json"
    p.write_text('{"a": 1}')
    assert triage.main([str(p), "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["detected"] == ["Text (looks like JSON)"]
    assert triage.main([str(tmp_path / "missing")]) == 2
