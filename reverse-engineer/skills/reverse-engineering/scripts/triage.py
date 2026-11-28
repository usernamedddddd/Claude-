#!/usr/bin/env python3
"""First-pass triage for an unknown file. Standard library only.

Reports: size and hashes, detected format (magic bytes), entropy (whole file and
per block, to spot packed or encrypted regions), interesting strings (URLs, IPs,
emails, paths, key-like tokens), format-specific headers (ELF, PE, Mach-O, ZIP,
gzip, PDF, PNG, SQLite, Java class, DEX, WASM, pyc), and signatures of files
embedded at non-zero offsets.

Usage:
    triage.py FILE [--json] [--strings N] [--min-len N] [--max-bytes N]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path

# (magic bytes, offset, label). Order matters: more specific first.
SIGNATURES: list[tuple[bytes, int, str]] = [
    (b"\x7fELF", 0, "ELF executable/object"),
    (b"MZ", 0, "DOS/PE executable (MZ)"),
    (b"\xcf\xfa\xed\xfe", 0, "Mach-O 64-bit (little-endian)"),
    (b"\xce\xfa\xed\xfe", 0, "Mach-O 32-bit (little-endian)"),
    (b"\xfe\xed\xfa\xcf", 0, "Mach-O 64-bit (big-endian)"),
    (b"\xfe\xed\xfa\xce", 0, "Mach-O 32-bit (big-endian)"),
    (b"\xca\xfe\xba\xbe", 0, "Mach-O universal binary or Java class"),
    (b"dex\n", 0, "Android DEX bytecode"),
    (b"\x00asm", 0, "WebAssembly module"),
    (b"PK\x03\x04", 0, "ZIP archive (also JAR/APK/DOCX/XLSX/IPA...)"),
    (b"PK\x05\x06", 0, "ZIP archive (empty)"),
    (b"\x1f\x8b", 0, "gzip"),
    (b"BZh", 0, "bzip2"),
    (b"\xfd7zXZ\x00", 0, "xz"),
    (b"\x28\xb5\x2f\xfd", 0, "zstd"),
    (b"7z\xbc\xaf\x27\x1c", 0, "7-Zip archive"),
    (b"Rar!\x1a\x07", 0, "RAR archive"),
    (b"ustar", 257, "tar archive"),
    (b"%PDF-", 0, "PDF document"),
    (b"\x89PNG\r\n\x1a\n", 0, "PNG image"),
    (b"\xff\xd8\xff", 0, "JPEG image"),
    (b"GIF87a", 0, "GIF image"),
    (b"GIF89a", 0, "GIF image"),
    (b"RIFF", 0, "RIFF container (WAV/AVI/WEBP)"),
    (b"OggS", 0, "Ogg container"),
    (b"ID3", 0, "MP3 audio (ID3 tag)"),
    (b"ftyp", 4, "ISO media (MP4/MOV/HEIC)"),
    (b"SQLite format 3\x00", 0, "SQLite database"),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", 0, "OLE2 compound file (old Office/MSI)"),
    (b"hsqs", 0, "SquashFS filesystem (little-endian)"),
    (b"sqsh", 0, "SquashFS filesystem (big-endian)"),
    (b"\x27\x05\x19\x56", 0, "U-Boot uImage"),
    (b"\xd0\x0d\xfe\xed", 0, "Flattened device tree (DTB)"),
    (b"-----BEGIN ", 0, "PEM-encoded key/certificate"),
    (b"\x30\x82", 0, "DER-encoded ASN.1 (certificate/key?)"),
    (b"bplist00", 0, "Apple binary property list"),
    (b"\x04\x22\x4d\x18", 0, "LZ4 frame"),
    (b"\x00\x00\x01\x00", 0, "Windows ICO"),
    (b"<?xml", 0, "XML document"),
    (b"#!", 0, "Script with shebang"),
]

# Signatures worth hunting for inside a file (binwalk-lite). Short or very
# common magics are excluded to keep false positives down.
EMBEDDED = [s for s in SIGNATURES if len(s[0]) >= 4 and s[1] == 0 and s[0] not in (
    b"#!", b"<?xml", b"\x00\x00\x01\x00", b"RIFF", b"\xca\xfe\xba\xbe")]

ELF_MACHINES = {0x03: "x86", 0x08: "MIPS", 0x14: "PowerPC", 0x15: "PowerPC64",
                0x28: "ARM", 0x2A: "SuperH", 0x32: "IA-64", 0x3E: "x86-64",
                0xB7: "AArch64", 0xF3: "RISC-V", 0xF7: "eBPF", 0x102: "LoongArch"}
ELF_TYPES = {1: "relocatable", 2: "executable", 3: "shared object / PIE", 4: "core dump"}
PE_MACHINES = {0x14C: "x86", 0x8664: "x86-64", 0x1C0: "ARM", 0x1C4: "ARMv7 Thumb-2",
               0xAA64: "ARM64", 0x200: "IA-64", 0xEBC: "EFI bytecode"}
PE_SUBSYSTEMS = {1: "native", 2: "Windows GUI", 3: "Windows console", 9: "Windows CE",
                 10: "EFI application", 11: "EFI boot driver", 12: "EFI runtime driver",
                 14: "Xbox", 16: "Windows boot application"}
MACHO_CPUS = {7: "x86", 0x01000007: "x86-64", 12: "ARM", 0x0100000C: "ARM64",
              18: "PowerPC", 0x01000012: "PowerPC64"}
MACHO_FILETYPES = {1: "object", 2: "executable", 6: "dylib", 7: "dylinker",
                   8: "bundle", 10: "dSYM", 11: "kext"}
PYC_MAGIC = {3413: "3.8", 3425: "3.9", 3439: "3.10", 3495: "3.11", 3531: "3.12",
             3571: "3.13"}

INTERESTING = {
    "url": re.compile(rb"(?:https?|wss?|ftp)://[\w.\-~:/?#\[\]@!$&'()*+,;=%]{4,}", re.I),
    "ipv4": re.compile(rb"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"),
    "email": re.compile(rb"\b[\w.+-]{2,}@[\w-]+\.[\w.-]{2,}\b"),
    "path": re.compile(rb"(?:[A-Za-z]:\\|/(?:usr|etc|bin|tmp|var|home|opt|proc|dev|lib|system)/)[\w./\\\-]{3,}"),
    "secret-like": re.compile(rb"(?i)(?:api[_-]?key|secret|token|passw(?:or)?d|auth|bearer)[\"'\s:=]{1,4}[\w\-./+]{8,}"),
    "aws-key": re.compile(rb"\bAKIA[0-9A-Z]{16}\b"),
    "jwt": re.compile(rb"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}\b"),
}


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    n = len(data)
    return -sum(c / n * math.log2(c / n) for c in Counter(data).values())


def detect(data: bytes) -> list[str]:
    hits = [label for magic, off, label in SIGNATURES if data[off:off + len(magic)] == magic]
    if not hits:
        sample = data[:4096]
        if sample and all(b in b"\t\n\r" or 32 <= b < 127 for b in sample):
            stripped = sample.lstrip()
            if stripped[:1] in (b"{", b"["):
                hits.append("Text (looks like JSON)")
            else:
                hits.append("ASCII text")
        elif sample.startswith((b"\xff\xfe", b"\xfe\xff")):
            hits.append("UTF-16 text (BOM)")
    return hits or ["unknown (no known magic bytes)"]


def extract_strings(data: bytes, min_len: int) -> list[tuple[int, str, str]]:
    out: list[tuple[int, str, str]] = []
    for m in re.finditer(rb"[\x20-\x7e]{%d,}" % min_len, data):
        out.append((m.start(), "ascii", m.group().decode("ascii")))
    for m in re.finditer(rb"(?:[\x20-\x7e]\x00){%d,}" % min_len, data):
        out.append((m.start(), "utf16le", m.group().decode("utf-16le")))
    out.sort()
    return out


def find_interesting(data: bytes) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for name, rx in INTERESTING.items():
        vals = sorted({m.group().decode("latin-1") for m in rx.finditer(data)})
        if vals:
            found[name] = vals[:50]
    return found


def entropy_blocks(data: bytes, block: int = 4096) -> dict:
    vals = [entropy(data[i:i + block]) for i in range(0, len(data), block)]
    high = [i * block for i, e in enumerate(vals) if e > 7.2]
    return {
        "block_size": block,
        "blocks": len(vals),
        "max": round(max(vals), 3) if vals else 0,
        "min": round(min(vals), 3) if vals else 0,
        "high_entropy_blocks": len(high),
        "first_high_offsets": [hex(o) for o in high[:10]],
    }


# ---------------------------------------------------------------- format parsers

def parse_elf(d: bytes) -> dict:
    cls = {1: 32, 2: 64}.get(d[4], 0)
    end = "<" if d[5] == 1 else ">"
    info: dict = {"class": f"ELF{cls}", "endian": "little" if end == "<" else "big",
                  "os_abi": d[7]}
    if cls == 64:
        (e_type, e_machine, _, e_entry, _, e_shoff, _, _, _, _, e_shentsize, e_shnum,
         e_shstrndx) = struct.unpack_from(end + "HHIQQQIHHHHHH", d, 16)
    else:
        (e_type, e_machine, _, e_entry, _, e_shoff, _, _, _, _, e_shentsize, e_shnum,
         e_shstrndx) = struct.unpack_from(end + "HHIIIIIHHHHHH", d, 16)
    info["type"] = ELF_TYPES.get(e_type, e_type)
    info["machine"] = ELF_MACHINES.get(e_machine, hex(e_machine))
    info["entry"] = hex(e_entry)
    sections = []
    try:
        def sh(i: int) -> tuple:
            off = e_shoff + i * e_shentsize
            if cls == 64:
                return struct.unpack_from(end + "IIQQQQIIQQ", d, off)
            return struct.unpack_from(end + "IIIIIIIIII", d, off)
        if e_shnum and e_shstrndx < e_shnum:
            strtab = sh(e_shstrndx)
            str_off = strtab[4]
            for i in range(min(e_shnum, 200)):
                s = sh(i)
                name_end = d.index(b"\x00", str_off + s[0])
                sections.append({"name": d[str_off + s[0]:name_end].decode(errors="replace"),
                                 "size": s[5]})
    except (struct.error, ValueError, IndexError):
        pass
    names = [s["name"] for s in sections]
    info["sections"] = sections
    info["stripped"] = ".symtab" not in names if sections else None
    info["has_debug_info"] = any(n.startswith(".debug") for n in names)
    info["dynamically_linked"] = ".dynamic" in names
    hints = []
    if ".gopclntab" in names or ".go.buildinfo" in names:
        hints.append("Go binary")
    if any("rust" in n for n in names) or b"/rustc/" in d:
        hints.append("Rust binary")
    if b"UPX!" in d[:4096]:
        hints.append("UPX packed")
    if b"PyInstaller" in d or b"MEIPASS" in d:
        hints.append("PyInstaller bundle")
    info["toolchain_hints"] = hints
    return info


def parse_pe(d: bytes) -> dict:
    (e_lfanew,) = struct.unpack_from("<I", d, 0x3C)
    if d[e_lfanew:e_lfanew + 4] != b"PE\x00\x00":
        return {"note": "MZ header only (DOS executable or corrupt PE)"}
    machine, nsec, ts, _, _, opt_size, chars = struct.unpack_from("<HHIIIHH", d, e_lfanew + 4)
    opt = e_lfanew + 24
    magic = struct.unpack_from("<H", d, opt)[0]
    pe32plus = magic == 0x20B
    entry = struct.unpack_from("<I", d, opt + 16)[0]
    image_base = struct.unpack_from("<Q" if pe32plus else "<I", d, opt + (24 if pe32plus else 28))[0]
    subsystem = struct.unpack_from("<H", d, opt + 68)[0]
    dd_off = opt + (112 if pe32plus else 96)
    info: dict = {
        "format": "PE32+" if pe32plus else "PE32",
        "machine": PE_MACHINES.get(machine, hex(machine)),
        "timestamp": ts,
        "is_dll": bool(chars & 0x2000),
        "entry_rva": hex(entry),
        "image_base": hex(image_base),
        "subsystem": PE_SUBSYSTEMS.get(subsystem, subsystem),
    }
    sec_off = opt + opt_size
    sections = []
    for i in range(min(nsec, 96)):
        name, vsize, vaddr, rsize, raddr = struct.unpack_from("<8sIIII", d, sec_off + i * 40)
        sections.append({"name": name.rstrip(b"\x00").decode(errors="replace"),
                         "vaddr": vaddr, "vsize": vsize, "raw_off": raddr, "raw_size": rsize,
                         "entropy": round(entropy(d[raddr:raddr + rsize]), 2)})
    info["sections"] = [{k: s[k] for k in ("name", "raw_size", "entropy")} for s in sections]

    def rva_to_off(rva: int) -> int | None:
        for s in sections:
            if s["vaddr"] <= rva < s["vaddr"] + max(s["vsize"], s["raw_size"]):
                return rva - s["vaddr"] + s["raw_off"]
        return None

    try:
        imp_rva = struct.unpack_from("<I", d, dd_off + 8)[0]
        dlls = []
        off = rva_to_off(imp_rva) if imp_rva else None
        while off is not None and len(dlls) < 200:
            fields = struct.unpack_from("<IIIII", d, off)
            if not any(fields):
                break
            name_off = rva_to_off(fields[3])
            if name_off is None:
                break
            dlls.append(d[name_off:d.index(b"\x00", name_off)].decode(errors="replace"))
            off += 20
        info["imported_dlls"] = dlls
        clr_rva = struct.unpack_from("<I", d, dd_off + 14 * 8)[0]
        info["dotnet"] = bool(clr_rva)
    except (struct.error, ValueError):
        pass
    names = [s["name"] for s in sections]
    hints = []
    if any(n.startswith("UPX") for n in names):
        hints.append("UPX packed")
    if any(s["entropy"] > 7.2 for s in sections):
        hints.append("high-entropy section (packed/encrypted?)")
    if info.get("dotnet"):
        hints.append(".NET assembly: decompile with ILSpy/dnSpy")
    if b"PyInstaller" in d or b"MEIPASS" in d:
        hints.append("PyInstaller bundle")
    if b"Go build ID" in d:
        hints.append("Go binary")
    info["toolchain_hints"] = hints
    return info


def parse_macho(d: bytes) -> dict:
    magic = d[:4]
    if magic == b"\xca\xfe\xba\xbe":
        nfat = struct.unpack_from(">I", d, 4)[0]
        if nfat > 30:  # Java class files share this magic; their next field is the version
            return parse_java(d)
        archs = []
        for i in range(nfat):
            cpu, _, off, size, _ = struct.unpack_from(">IIIII", d, 8 + i * 20)
            archs.append({"cpu": MACHO_CPUS.get(cpu, hex(cpu)), "offset": off, "size": size})
        return {"universal": True, "architectures": archs}
    end = "<" if magic in (b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe") else ">"
    cpu, _, ftype, ncmds, _, flags = struct.unpack_from(end + "IIIIII", d, 4)
    return {"cpu": MACHO_CPUS.get(cpu, hex(cpu)), "filetype": MACHO_FILETYPES.get(ftype, ftype),
            "load_commands": ncmds, "pie": bool(flags & 0x200000)}


def parse_java(d: bytes) -> dict:
    minor, major = struct.unpack_from(">HH", d, 4)
    return {"java_class": True, "class_version": f"{major}.{minor}",
            "java_release": major - 44 if major >= 49 else "<5"}


def parse_zip(path: Path) -> dict:
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
    except zipfile.BadZipFile as e:
        return {"error": str(e)}
    kind = "ZIP"
    if "AndroidManifest.xml" in names:
        kind = "Android APK"
    elif "META-INF/MANIFEST.MF" in names:
        kind = "Java JAR"
    elif "[Content_Types].xml" in names:
        kind = "Office Open XML (docx/xlsx/pptx)"
    elif any(n.startswith("Payload/") and n.endswith(".app/") for n in names):
        kind = "iOS IPA"
    elif "mimetype" in names:
        kind = "OpenDocument/EPUB"
    exts = Counter(Path(n).suffix.lower() or "(none)" for n in names)
    return {"kind": kind, "entries": len(names), "top_extensions": exts.most_common(10),
            "first_entries": names[:40]}


def parse_pdf(d: bytes) -> dict:
    return {"version": d[5:8].decode(errors="replace"),
            "objects": len(re.findall(rb"\d+ \d+ obj", d)),
            "has_javascript": b"/JavaScript" in d or b"/JS" in d,
            "has_embedded_files": b"/EmbeddedFile" in d,
            "has_openaction": b"/OpenAction" in d,
            "encrypted": b"/Encrypt" in d}


def parse_png(d: bytes) -> dict:
    w, h, depth, color = struct.unpack_from(">IIBB", d, 16)
    chunks, off = [], 8
    while off + 8 <= len(d) and len(chunks) < 200:
        length, ctype = struct.unpack_from(">I4s", d, off)
        chunks.append(ctype.decode(errors="replace"))
        off += 12 + length
        if ctype == b"IEND":
            break
    trailing = len(d) - off
    return {"width": w, "height": h, "bit_depth": depth, "color_type": color,
            "chunks": sorted(set(chunks)), "bytes_after_IEND": max(trailing, 0)}


def parse_sqlite(d: bytes) -> dict:
    page = struct.unpack_from(">H", d, 16)[0]
    page = 65536 if page == 1 else page
    tables = sorted({m.decode() for m in re.findall(rb"CREATE TABLE [\"'`]?(\w+)", d)})
    return {"page_size": page, "pages": struct.unpack_from(">I", d, 28)[0], "tables_seen": tables}


def parse_dex(d: bytes) -> dict:
    sizes = struct.unpack_from("<IIIIIIII", d, 56)
    return {"version": d[4:7].decode(errors="replace"), "strings": sizes[0], "types": sizes[2],
            "methods": sizes[6] if len(sizes) > 6 else None}


def parse_wasm(d: bytes) -> dict:
    names = {0: "custom", 1: "type", 2: "import", 3: "function", 4: "table", 5: "memory",
             6: "global", 7: "export", 8: "start", 9: "element", 10: "code", 11: "data",
             12: "datacount"}
    off, secs = 8, []

    def leb(o: int) -> tuple[int, int]:
        r = s = 0
        while True:
            b = d[o]; o += 1
            r |= (b & 0x7F) << s; s += 7
            if not b & 0x80:
                return r, o
    try:
        while off < len(d) and len(secs) < 100:
            sid = d[off]
            size, off = leb(off + 1)
            secs.append(names.get(sid, str(sid)))
            off += size
    except IndexError:
        pass
    return {"version": struct.unpack_from("<I", d, 4)[0], "sections": secs}


def parse_gzip(d: bytes) -> dict:
    flags, mtime = d[3], struct.unpack_from("<I", d, 4)[0]
    info = {"mtime": mtime, "os": d[9]}
    if flags & 0x08:
        start = 10 + (2 + struct.unpack_from("<H", d, 10)[0] if flags & 0x04 else 0)
        info["original_name"] = d[start:d.index(b"\x00", start)].decode(errors="replace")
    return info


def parse_pyc(d: bytes) -> dict | None:
    if len(d) < 16 or d[2:4] != b"\r\n":
        return None
    magic = struct.unpack_from("<H", d, 0)[0]
    ver = PYC_MAGIC.get(magic)
    if not ver and not (3000 <= magic <= 4000):
        return None
    return {"python_magic": magic, "python_version": ver or "unknown 3.x"}


def format_details(path: Path, d: bytes) -> dict:
    try:
        if d[:4] == b"\x7fELF":
            return {"elf": parse_elf(d)}
        if d[:2] == b"MZ" and len(d) > 0x40:
            return {"pe": parse_pe(d)}
        if d[:4] in (b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xcf",
                     b"\xfe\xed\xfa\xce", b"\xca\xfe\xba\xbe"):
            return {"macho_or_java": parse_macho(d)}
        if d[:2] == b"PK":
            return {"zip": parse_zip(path)}
        if d[:5] == b"%PDF-":
            return {"pdf": parse_pdf(d)}
        if d[:8] == b"\x89PNG\r\n\x1a\n":
            return {"png": parse_png(d)}
        if d[:16] == b"SQLite format 3\x00":
            return {"sqlite": parse_sqlite(d)}
        if d[:4] == b"dex\n":
            return {"dex": parse_dex(d)}
        if d[:4] == b"\x00asm":
            return {"wasm": parse_wasm(d)}
        if d[:2] == b"\x1f\x8b":
            return {"gzip": parse_gzip(d)}
        pyc = parse_pyc(d)
        if pyc:
            return {"pyc": pyc}
    except (struct.error, ValueError, IndexError) as e:
        return {"parse_error": f"{type(e).__name__}: {e}"}
    return {}


def embedded(d: bytes, limit: int = 40) -> list[dict]:
    hits = []
    for magic, _, label in EMBEDDED:
        start = 1
        while len(hits) < limit * 4:
            i = d.find(magic, start)
            if i == -1:
                break
            hits.append({"offset": i, "hex": hex(i), "type": label})
            start = i + 1
    hits.sort(key=lambda h: h["offset"])
    return hits[:limit]


def triage(path: Path, min_len: int = 6, n_strings: int = 60, max_bytes: int = 256 << 20) -> dict:
    size = path.stat().st_size
    with path.open("rb") as f:
        d = f.read(max_bytes)
    strings = extract_strings(d, min_len)
    report = {
        "file": str(path),
        "size": size,
        "analyzed_bytes": len(d),
        "md5": hashlib.md5(d).hexdigest(),
        "sha1": hashlib.sha1(d).hexdigest(),
        "sha256": hashlib.sha256(d).hexdigest(),
        "detected": detect(d),
        "entropy": round(entropy(d), 3),
        "entropy_blocks": entropy_blocks(d),
        "details": format_details(path, d),
        "embedded_signatures": embedded(d),
        "interesting": find_interesting(d),
        "string_count": len(strings),
        "strings_sample": [f"{hex(o)} [{k}] {s[:160]}" for o, k, s in strings[:n_strings]],
    }
    if "pyc" in report["details"]:
        report["detected"] = [f"Python bytecode (.pyc, {report['details']['pyc']['python_version']})"]
    e = report["entropy"]
    report["entropy_verdict"] = (
        "very high: compressed, encrypted or packed" if e > 7.5 else
        "high: compressed data or mixed code/data" if e > 6.5 else
        "typical of native code" if e > 4.5 else
        "low: text or sparse/structured data")
    return report


def print_human(r: dict) -> None:
    def h(title: str) -> None:
        print(f"\n== {title} " + "=" * max(0, 60 - len(title)))
    print(f"File:    {r['file']}")
    print(f"Size:    {r['size']:,} bytes" + ("" if r['size'] == r['analyzed_bytes'] else
                                            f" (analyzed first {r['analyzed_bytes']:,})"))
    print(f"SHA256:  {r['sha256']}")
    print(f"MD5:     {r['md5']}")
    print(f"Type:    {'; '.join(r['detected'])}")
    print(f"Entropy: {r['entropy']} / 8.0 ({r['entropy_verdict']})")
    eb = r["entropy_blocks"]
    if eb["high_entropy_blocks"]:
        print(f"         {eb['high_entropy_blocks']}/{eb['blocks']} blocks > 7.2, first at "
              f"{', '.join(eb['first_high_offsets'][:5])}")
    if r["details"]:
        h("Format details")
        for fmt, info in r["details"].items():
            print(f"  [{fmt}]")
            items = info.items() if isinstance(info, dict) else [("value", info)]
            for k, v in items:
                if k == "sections" and isinstance(v, list):
                    v = ", ".join(f"{x['name'] or '-'}({x.get('size', x.get('raw_size'))}"
                                  + (f", H={x['entropy']}" if "entropy" in x else "") + ")"
                                  for x in v)
                elif isinstance(v, (list, dict)):
                    v = json.dumps(v, default=str)
                print(f"    {k}: {v}")
    if r["embedded_signatures"]:
        h("Embedded signatures (offset > 0)")
        for e in r["embedded_signatures"]:
            print(f"  {e['hex']:>10}  {e['type']}")
    if r["interesting"]:
        h("Interesting strings")
        for k, vals in r["interesting"].items():
            print(f"  {k}:")
            for v in vals[:15]:
                print(f"    {v[:160]}")
    h(f"Strings ({r['string_count']} total, first {len(r['strings_sample'])})")
    for s in r["strings_sample"]:
        print("  " + s)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--strings", type=int, default=60, help="strings to show (default 60)")
    ap.add_argument("--min-len", type=int, default=6, help="minimum string length (default 6)")
    ap.add_argument("--max-bytes", type=int, default=256 << 20, help="read at most this many bytes")
    a = ap.parse_args(argv)
    if not a.file.is_file():
        print(f"triage: not a file: {a.file}", file=sys.stderr)
        return 2
    r = triage(a.file, a.min_len, a.strings, a.max_bytes)
    if a.json:
        print(json.dumps(r, indent=2, default=str))
    else:
        print_human(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
