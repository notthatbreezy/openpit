import json
import socket
import struct
import tempfile
import threading
import time
import unittest
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError

from openpit.bios import A10, CDU, GAUGES, Reader, SYNC, load_map
from openpit.__main__ import Handler, Link, ThreadingHTTPServer, listen


def frame(*writes):
    return SYNC + b"".join(struct.pack("<HH", addr, len(data)) + data
                           for addr, data in (*writes, (65534, b"\x01\x00")))


def fixture():
    controls = {}
    for i, key in enumerate([*GAUGES.values(), *CDU]):
        output = {"address": 1000 + i * 32, "type": "integer", "mask": 65535, "max_value": 65535}
        if key in CDU:
            output.update(type="string", max_length=24)
        controls[key] = {"outputs": [output]}
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "example.json"
        path.write_text(json.dumps({"Test": controls}))
        return load_map(path)


class Tests(unittest.TestCase):
    def setUp(self):
        self.fields = fixture()
        self.plane = A10(self.fields)
        self.name = (0, b"A-10C_2\0")
        self.heading = (self.fields["HSI_HDG"].start, b"\0\x40")
        self.row = self.fields["CDU_LINE0"].start

    def test_stream_boundaries(self):
        packet = frame(self.name, self.heading, (self.row, b"ABCD"))
        expected = [[self.name, self.heading, (self.row, b"ABCD"), (65534, b"\1\0")]]
        for n in range(len(packet) + 1):
            reader = Reader()
            self.assertEqual(list(reader.feed(b"junk" + packet[:n])) +
                             list(reader.feed(packet[n:])), expected)
        reader = Reader()
        self.assertEqual(list(reader.feed(packet * 3)), expected * 3)

    def test_damaged_stream(self):
        reader = Reader()
        self.assertEqual(list(reader.feed(SYNC + b"\x04\0\x10\0xy")), [])
        payload = SYNC + b"\1\0\4\0" + frame(self.name)
        self.assertEqual(list(reader.feed(payload))[0][0], self.name)

    def test_incremental_updates_and_aircraft_changes(self):
        state = self.plane.update([self.name, self.heading, (self.row, b"ABCD")])
        self.assertEqual(state["status"], "live")
        self.assertAlmostEqual(state["heading"], 90, places=2)
        self.assertEqual(len(state["lines"]), 10)
        self.assertEqual(self.plane.update([(self.row + 2, b"XY")])["lines"][0], "ABXY")
        self.assertEqual(self.plane.update([(0, b"F-14\0\0")]), {"status": "wrong-aircraft"})
        new = self.plane.update([self.name])
        self.assertEqual(new["status"], "syncing")
        self.assertEqual(new["lines"][0], "")
        self.assertNotIn("heading", new)

    def test_power_and_deviation(self):
        data = self.plane.update([self.name, self.heading,
                                  (self.fields["HSI_DEVIATION"].start, b"\0\0"),
                                  (self.fields["HSI_PWROFF_FLAG"].start, b"\xff\xff")])
        self.assertTrue(data["off"])
        self.assertEqual(data["deviation"], -1)

    def test_freshness(self):
        link = Link()
        for mode in ["demo", "live"]:
            link.publish({"status": mode})
            link.updated -= 10
            self.assertEqual(link.sample()["status"], "demo" if mode == "demo" else "stale")

    def test_local_feed_to_http(self):
        link = Link()
        with socket.create_server(("127.0.0.1", 0)) as source, \
                ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
            source.settimeout(3)
            http.link = link
            stop = threading.Event()
            tcp = threading.Thread(target=listen, args=(link, self.fields, source.getsockname()[1], stop))
            web = threading.Thread(target=http.serve_forever)
            tcp.start()
            web.start()
            base = f"http://127.0.0.1:{http.server_port}"

            def wait_for(status):
                deadline = time.monotonic() + 4
                while time.monotonic() < deadline:
                    with urlopen(base + "/state", timeout=2) as response:
                        state = json.load(response)
                    if state["status"] == status:
                        return state
                    time.sleep(.03)
                self.fail(f"Expected {status}, got {state}")

            try:
                with source.accept()[0] as conn:
                    conn.sendall(frame(self.name, self.heading, (self.row, b"CHECK OK")))
                    self.assertEqual(wait_for("live")["lines"][0], "CHECK OK")
                    self.assertEqual(wait_for("stale"), {"status": "stale"})
                    conn.sendall(frame((self.row, b"BACK")))
                    self.assertEqual(wait_for("live")["lines"][0], "BACKK OK")
                self.assertEqual(wait_for("disconnected"), {"status": "disconnected"})
                for endpoint in ("/", "/app.js", "/style.css", "/mark.svg"):
                    with urlopen(base + endpoint, timeout=2) as response:
                        self.assertEqual(response.status, 200)
                with self.assertRaises(HTTPError) as error:
                    urlopen(base + "/../LICENSE", timeout=2)
                self.assertEqual(error.exception.code, 404)
            finally:
                stop.set()
                http.shutdown()
                web.join(3)
                tcp.join(3)
