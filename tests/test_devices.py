import json
import unittest

from pydantic import ValidationError

from asyncio_gpsd_client.schemas import Devices, Response


class DevicesTest(unittest.TestCase):
    def parse_device(self, **details):
        device = {
            "class": "DEVICE",
            "path": "/dev/ttyUSB0",
            "driver": "NMEA0183",
            "activated": "2024-02-29T12:00:00Z",
            "flags": 1,
            "native": 0,
            "bps": 4800,
            "parity": "N",
            "stopbits": 1,
            "cycle": 1.0,
            **details,
        }
        payload = json.dumps({"class": "DEVICES", "devices": [device]})
        result = Response.parse_raw(payload).__root__
        self.assertIsInstance(result, Devices)
        return result.devices[0]

    def test_missing_device_details(self):
        device = self.parse_device()
        self.assertIsNone(device.subtype)
        self.assertIsNone(device.mincycle)

    def test_reported_device_details(self):
        device = self.parse_device(subtype="GPS", mincycle=0.25)
        self.assertEqual(device.subtype, "GPS")
        self.assertEqual(device.mincycle, 0.25)

    def test_invalid_mincycle(self):
        with self.assertRaises(ValidationError):
            self.parse_device(subtype="GPS", mincycle="invalid")
