import tempfile
import unittest
from pathlib import Path

from integrity.hasher import hash_file, hash_directory
from integrity.verifier import compare

ABC_SHA256 = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "a.txt").write_text("hello")
        (self.root / "b.txt").write_text("world")
        self.baseline = hash_directory(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def check(self):
        return compare(self.baseline, hash_directory(self.root))

    def test_known_hash(self):
        f = self.root / "abc.txt"
        f.write_bytes(b"abc")
        self.assertEqual(hash_file(f), ABC_SHA256)

    def test_hash_is_repeatable(self):
        self.assertEqual(hash_directory(self.root), hash_directory(self.root))

    def test_unchanged_files(self):
        self.assertTrue(self.check()["clean"])

    def test_modified_file(self):
        (self.root / "a.txt").write_text("hello!")
        self.assertEqual(self.check()["modified"], ["a.txt"])

    def test_missing_file(self):
        (self.root / "b.txt").unlink()
        self.assertEqual(self.check()["missing"], ["b.txt"])

    def test_new_file(self):
        (self.root / "c.txt").write_text("new")
        self.assertEqual(self.check()["added"], ["c.txt"])

    def test_renamed_file(self):
        (self.root / "a.txt").rename(self.root / "a_old.txt")
        result = self.check()
        self.assertEqual(result["renamed"], [("a.txt", "a_old.txt")])
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["added"], [])


if __name__ == "__main__":
    unittest.main()
