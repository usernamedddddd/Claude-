# Network, serial, BLE and USB protocols

## Capture
- Network: `tcpdump -i any -w cap.pcap host X`, or Wireshark. Then
  `tshark -r cap.pcap -q -z conv,tcp` for conversations, and
  `tshark -r cap.pcap -Y tcp.stream==0 -T fields -e data` for payloads.
  Follow a stream with `tshark -q -z follow,tcp,raw,0`.
- TLS: if it's your own client, use `SSLKEYLOGFILE=keys.log` (browsers, curl, many
  SDKs) and load the file in Wireshark. Otherwise use mitmproxy, see
  [web-and-api.md](web-and-api.md).
- Serial/UART: `screen /dev/ttyUSB0 115200`, or a logic analyzer with sigrok
  (`sigrok-cli`, PulseView decoders for UART, SPI, I2C and CAN). To find the baud
  rate, measure the shortest pulse; the usual rates are 9600, 57600 and 115200.
- BLE: nRF Connect or `btmon` / `bluetoothctl` to list GATT services and
  characteristics. On Android, the developer-options HCI snoop log opens in Wireshark.
- USB: `usbmon` + Wireshark on Linux, `lsusb -v` for descriptors. Many devices are
  HID or CDC-ACM, which have known framing.

## Dissect
1. Separate directions and sessions. Line up the request and response pairs.
2. Find the **framing**: a fixed header (magic or sync byte), a length field (check
   that it matches the payload length, and work out whether it includes the header),
   a type or opcode byte, sequence numbers that increment, and a checksum or CRC
   at the end. reveng or CRC RevEng will identify a CRC from samples.
3. Do one action at a time and capture each separately. **Diff** the captures to map
   opcodes to actions.
4. Check for known encodings before inventing a custom one: TLV, protobuf, msgpack,
   CBOR, ASN.1, Modbus, MQTT or CoAP on an odd port.
5. Encrypted payloads: look at key exchange in the first messages. The key often
   lives in the client app, so reverse that instead (see [bytecode.md](bytecode.md)).

## Verify
Write a minimal client or server (Python `socket`/`asyncio`, `pyserial`, `bleak`,
`pyusb`) that replays a captured exchange and then crafts a new valid message. Only
talk to devices and services the user owns or is authorized to test.

Deliver a message-format table, a state or sequence diagram (Mermaid), and the
working client.
