# Unknown and proprietary file formats

## 1. Is it a known format in disguise?
- Triage magic bytes and embedded signatures. Many "proprietary" formats are ZIP, SQLite,
  gzip/zlib, protobuf, msgpack, BSON, CBOR, plist, or JSON underneath.
- A zlib stream starts with `78 01`, `78 9c` or `78 da`. Try a scan:
  ```python
  import zlib, sys
  d = open(sys.argv[1], 'rb').read()
  for i in range(len(d) - 2):
      if d[i] == 0x78 and d[i+1] in (1, 0x5e, 0x9c, 0xda):
          try: out = zlib.decompressobj().decompress(d[i:]); print(hex(i), len(out), out[:60])
          except zlib.error: pass
  ```
- Protobuf without a schema: `protoc --decode_raw < blob`, or parse the varints
  `(field << 3) | wiretype` by hand.
- Entropy near 8 everywhere and no structure means it's encrypted. Then the key and
  algorithm live in the program that reads it, so reverse that program instead.

## 2. Structure from samples
- `xxd file | head -40`, and look for:
  - magic or version at offset 0;
  - little-endian lengths and counts (`0a 00 00 00`) that match the remaining size or
    an array count;
  - offset tables (rising u32s pointing inside the file);
  - repeated record strides (use `xxd -c <stride>` until columns line up);
  - strings with a length prefix (u8/u16/u32) or a NUL terminator, in UTF-8 or UTF-16LE;
  - checksums at the end (try CRC32, Adler32, MD5, SHA1 over different ranges).
- **Differential analysis** is what does the most work. Make a set of samples that
  differ in one known way (rename one item, add one record, change a value from 1 to
  2) and diff them:
  ```bash
  cmp -l a.bin b.bin | head            # differing offsets (decimal, octal values)
  diff <(xxd a.bin) <(xxd b.bin)
  ```
- Float values: try interpreting 4 or 8 bytes as IEEE754 at aligned offsets.
  Timestamps: Unix seconds near `0x6xxxxxxx` (2021+), FILETIME is 100 ns ticks since 1601.

## 3. Write the parser
Write it as a small script using `struct` or Kaitai Struct (`.ksy`, which also gives
you a visualizer). Make it **round-trip**: parse → serialize → byte-identical. Run it
against every sample and fail loudly on unexpected values. That's how unknown fields
show up.

## 4. Document
Produce a field table: offset, size, type, meaning, confidence, the example values
you've seen. Add a Kaitai `.ksy` or a 010 Editor template if the user wants a reusable
spec.
