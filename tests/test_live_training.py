import json
import tempfile
import unittest
from pathlib import Path

from tools.live_training import parse_metrics, read_bounded


def event(step=0, loss=1.5):
    return {
        "type": "validation",
        "step": step,
        "exposure_tokens": step * 100,
        "validation_loss": loss,
    }


def encode(*rows):
    return b"".join(
        json.dumps(row).encode() + b"\n"
        for row in rows
    )


class LiveTrainingTests(unittest.TestCase):

    def test_complete_events(self):
        self.assertEqual(len(parse_metrics(encode(event(), event(1)))), 2)

    def test_final_newline(self):
        self.assertEqual(len(parse_metrics(encode(event()))), 1)

    def test_partial_live_event(self):
        self.assertEqual(
            len(parse_metrics(encode(event()) + b'{"type":')),
            1,
        )

    def test_empty_input(self):
        self.assertEqual(parse_metrics(b""), [])

    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            parse_metrics(b"invalid\n")

    def test_unknown_event(self):
        with self.assertRaises(ValueError):
            parse_metrics(encode({"type": "unknown"}))

    def test_negative_loss(self):
        with self.assertRaises(ValueError):
            parse_metrics(encode(event(loss=-1)))

    def test_nonfinite_loss(self):
        with self.assertRaises(ValueError):
            parse_metrics(encode(event(loss=float("nan"))))

    def test_step_regression(self):
        with self.assertRaises(ValueError):
            parse_metrics(encode(event(2), event(1)))

    def test_invalid_counter(self):
        with self.assertRaises(ValueError):
            parse_metrics(encode(event(step=True)))

    def test_symlink_denied(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "target"
            target.write_bytes(b"test")
            link = Path(directory) / "link"
            link.symlink_to(target)
            with self.assertRaises(OSError):
                read_bounded(link)

    def test_directory_denied(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                read_bounded(directory)


if __name__ == "__main__":
    unittest.main()
