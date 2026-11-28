# Firmware, flash dumps and device images

Always work on a copy of the image.

## 1. Survey
- Run triage and look at the embedded signatures and the entropy map. Flat high
  entropy means compressed or encrypted. Mixed regions mean a bootloader, a kernel,
  and then a filesystem.
- `binwalk image.bin` (signatures), `binwalk -E image.bin` (entropy graph),
  `binwalk -Me image.bin` (recursive extraction into `_image.bin.extracted/`).
  Without binwalk, carve by hand at the offsets triage reports:
  `dd if=image.bin of=part.bin bs=1 skip=$((0x40000)) count=...`
  (or `tail -c +$((OFF+1))` for the rest of the file).
- Common containers: U-Boot uImage (`27 05 19 56`, 64-byte header), device tree
  (`d0 0d fe ed`, `dtc -I dtb -O dts`), SquashFS (`hsqs`, `unsquashfs`), JFFS2,
  UBI (`ubireader_extract_images`), CramFS, ext4 (`debugfs`), LZMA (`5d 00 00`),
  TRX or vendor headers that wrap the above.

## 2. Inspect the filesystem
Start from `etc/`: `passwd`/`shadow`, `init.d`, `inittab`, and the startup scripts,
which show what runs. Then `www/` and the CGI binaries (web UI handlers),
configuration defaults, certificates and private keys (`find . -name '*.pem' -o -name '*.key'`),
hard-coded credentials (`grep -rIn 'passw' .`), and update and telnet daemons. Find
the architecture from any binary (`file bin/busybox`), then use
[binaries.md](binaries.md).

## 3. Emulate (optional)
Run single binaries with `qemu-<arch>-static -L ./rootfs ./rootfs/bin/x`. For full
system emulation, use FirmAE or firmadyne. Keep the network isolated.

## 4. Bare-metal or RTOS blobs (no filesystem)
Find the load address: vector table at offset 0 (Cortex-M: initial SP, then reset
handler, an odd Thumb address in flash range like `0x0800xxxx`), or strings pointing
to absolute addresses. Load the blob into Ghidra with the right processor and base,
and use the SVD file for peripheral registers.

## 5. Encrypted images
Look for the decryption in the previous firmware version or the bootloader, or in the
vendor's updater app. Note whether signature checks exist, since that matters for
security reports. Only modify and flash devices the user owns.
