import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mcp_cut import draft, paths, server


class DraftPathSafetyTests(unittest.TestCase):
    def test_only_direct_children_are_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "drafts"
            outside = Path(tmp) / "outside"
            root.mkdir()
            outside.mkdir()
            (root / "link").symlink_to(outside, target_is_directory=True)
            (root / "self").symlink_to(root, target_is_directory=True)
            with patch.object(paths, "CAPCUT_PROJECTS_ROOT", root):
                self.assertEqual(paths.draft_dir("my video"), root / "my video")
                for name in (
                    "", " ", ".", "..", "../outside", "a/b", "a/", "./a",
                    str(outside), "link", "self",
                ):
                    with self.subTest(name=name):
                        with self.assertRaises(ValueError):
                            paths.draft_dir(name)
                        with self.assertRaises(ValueError):
                            draft.inspect_draft(name)
            self.assertTrue(root.is_dir())
            self.assertTrue(outside.is_dir())

    def test_delete_is_not_exposed(self) -> None:
        tools = asyncio.run(server.mcp.list_tools())
        self.assertNotIn("delete_draft", {tool.name for tool in tools})


if __name__ == "__main__":
    unittest.main()
