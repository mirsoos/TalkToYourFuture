import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "context"))
from ast_repomap import build_repo_map  # noqa: E402


class TestAstRepoMap(unittest.TestCase):
    def test_extracts_python_and_ts_symbols_and_skips_pycache(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "__pycache__").mkdir()

            (root / "src" / "auth.py").write_text(
                "class AuthService:\n    def login(self, user: str) -> bool:\n        return True\n\n"
                "def hash_pw(pw: str) -> str:\n    return pw\n",
                encoding="utf-8",
            )
            (root / "src" / "types.ts").write_text(
                "export interface UserPayload {\n  id: string;\n}\n"
                "export function validateUser(id: string): boolean { return true; }\n",
                encoding="utf-8",
            )
            (root / "__pycache__" / "ignored.py").write_text("def should_skip(): pass\n", encoding="utf-8")

            repo_map = build_repo_map(root)
            self.assertIn("class AuthService(login)", repo_map)
            self.assertIn("def hash_pw(pw)", repo_map)
            self.assertIn("export interface UserPayload", repo_map)
            self.assertIn("export function validateUser", repo_map)
            self.assertNotIn("should_skip", repo_map)

    def test_extracts_csharp_symbols(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "FutureChat.cs").write_text(
                "namespace TalkToYourFuture.Core;\n"
                "public sealed class FutureChatService\n"
                "{\n"
                "    public async Task<string> SendMessageAsync(string prompt)\n"
                "    {\n"
                "        return prompt;\n"
                "    }\n"
                "}\n",
                encoding="utf-8",
            )
            repo_map = build_repo_map(root)
            self.assertIn("namespace TalkToYourFuture.Core;", repo_map)
            self.assertIn("public sealed class FutureChatService", repo_map)
            self.assertIn("SendMessageAsync", repo_map)


if __name__ == "__main__":
    unittest.main()
