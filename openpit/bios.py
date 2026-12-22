"""Read DCS-BIOS writes and reconstruct the A-10C's instrument state."""
import json
import struct
from pathlib import Path

SYNC = b"\x55" * 4
END = 0xFFFE
CDU = [f"CDU_LINE{i}" for i in range(10)]
GAUGES = {
    "heading": "HSI_HDG",
    "course": "HSI_CRS",
    "bug": "HSI_HDG_BUG",
    "bearing": "HSI_BEARING1",
    "deviation": "HSI_DEVIATION",
    "off": "HSI_PWROFF_FLAG",
    "bearingFlag": "HSI_BEARING_FLAG",
}
DEFAULT_MAP = Path.home() / "Saved Games/DCS/Scripts/DCS-BIOS/doc/json/A-10C.json"


class Reader:
    """TCP chunks can split a sync, header, or payload anywhere."""

    def __init__(self):
        self.buffer = bytearray()
        self.synced = False
        self.writes = []

    def feed(self, chunk):
        buf = self.buffer
        buf.extend(chunk)
        while True:
            if not self.synced:
                index = buf.find(SYNC)
                if index == -1:
                    del buf[:-3]
                    return
                del buf[:index + 4]
                self.synced = True
                self.writes = []
            if len(buf) < 4:
                return
            addr, size = struct.unpack_from("<HH", buf)
            if addr % 2 or not size or size % 2 or addr + size > 65536:
                self.synced = False
                continue
            # DCS-BIOS reserves four consecutive 0x55 bytes for synchronization.
            if buf.find(SYNC, 0, size + 4) != -1:
                self.synced = False
                continue
            if len(buf) < size + 4:
                return
            self.writes.append((addr, bytes(buf[4:size + 4])))
            del buf[:size + 4]
            if addr + size == END + 2:
                self.synced = False
                yield self.writes


def load_map(path):
    """Map by name, since addresses can change between DCS-BIOS releases."""
    sections = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    controls = {key: item for section in sections.values() for key, item in section.items()}
    fields = {}
    for name in [*GAUGES.values(), *CDU]:
        output = controls[name]["outputs"][0]
        size = output["max_length"] if name in CDU else 2
        address = output["address"]
        expected = "string" if name in CDU else "integer"
        if (output["type"] != expected or not 0 < size <= 256 or
                not 0 <= address <= END - size):
            raise ValueError(f"Unsupported mapping for {name}")
        if name not in CDU and (output["mask"], output["max_value"]) != (65535, 65535):
            raise ValueError(f"Expected a full 16-bit gauge for {name}")
        fields[name] = slice(address, address + size)
    return fields


def text(raw):
    return raw.partition(b"\0")[0].decode("latin-1")


class A10:
    def __init__(self, fields):
        self.fields = fields
        self.aircraft = bytearray(24)
        self.memory = bytearray(65536)
        self.known = bytearray(65536)

    def update(self, writes):
        before = text(self.aircraft)
        for addr, data in writes:
            if addr < 24:
                part = data[:24 - addr]
                self.aircraft[addr:addr + len(part)] = part
        name = text(self.aircraft)
        if name != before:
            self.memory = bytearray(65536)
            self.known = bytearray(65536)
        if name not in ("A-10C", "A-10C_2"):
            return {"status": "wrong-aircraft" if name and name != "NONE" else "waiting"}
        for addr, data in writes:
            self.memory[addr:addr + len(data)] = data
            self.known[addr:addr + len(data)] = b"\x01" * len(data)

        result = {"aircraft": name}
        for key, field in GAUGES.items():
            where = self.fields[field]
            if all(self.known[where]):
                value = int.from_bytes(self.memory[where], "little") / 65535
                if key == "deviation":
                    result[key] = round(2 * value - 1, 4)
                elif key in ("off", "bearingFlag"):
                    result[key] = value >= 0.5
                else:
                    result[key] = round(value * 360, 2) % 360
        result["lines"] = [text(self.memory[self.fields[field]]) for field in CDU]
        result["status"] = "live" if "heading" in result else "syncing"
        return result
