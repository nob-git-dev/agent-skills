import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/video-production"
SKILLS = PLUGIN / "skills"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class VideoProductionPluginTests(unittest.TestCase):
    def test_manifests_and_marketplaces_agree(self):
        claude = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())
        codex = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(claude["name"], "video-production")
        self.assertEqual(codex["name"], claude["name"])
        self.assertEqual(codex["version"], claude["version"])
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertNotEqual(market["name"], "agent-skills")  # reserved by Claude Code
        entry = next(p for p in market["plugins"] if p["name"] == "video-production")
        self.assertTrue((ROOT / entry["source"]).is_dir())
        codex_market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        self.assertIn("video-production", [p["name"] for p in codex_market["plugins"]])

    def test_every_skill_has_matching_name_and_resolvable_links(self):
        names = sorted(p.name for p in SKILLS.iterdir() if p.is_dir())
        self.assertEqual(len(names), 6)
        for name in names:
            skill = SKILLS / name / "SKILL.md"
            text = skill.read_text()
            self.assertRegex(text, rf"\A---\nname: {re.escape(name)}\ndescription: .+\n---\n")
            self.assertTrue((SKILLS / name / "agents/openai.yaml").is_file())
            for doc in [skill, *sorted((SKILLS / name / "references").glob("*.md"))]:
                for link in re.findall(r"\]\(([^)#\s]+)\)", doc.read_text()):
                    if link.startswith(("http://", "https://")):
                        continue
                    self.assertTrue((doc.parent / link).exists(), f"{doc}: {link}")

    def test_shell_and_node_scripts_parse(self):
        for script in SKILLS.glob("*/scripts/*.sh"):
            result = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        if shutil.which("node"):
            for script in SKILLS.glob("*/scripts/*.mjs"):
                result = subprocess.run(["node", "--check", str(script)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_upstream_installer_defaults_to_dry_run(self):
        script = SKILLS / "video-pipeline/scripts/install_upstream_skills.sh"
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(["bash", str(script), "--dest", directory, "all"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("[予定]", result.stdout)
            self.assertEqual(list(Path(directory).iterdir()), [])
        unknown = subprocess.run(["bash", str(script), "nope"], capture_output=True, text=True)
        self.assertNotEqual(unknown.returncode, 0)

    def test_captions_from_whisperx_and_faster_whisper(self):
        script = SKILLS / "media-assets-audio/scripts/whisperx_to_captions.py"
        whisperx = {"segments": [{"start": 0.5, "end": 2.4, "speaker": "SPEAKER_00", "words": [
            {"word": "こんにちは。", "start": 0.5, "end": 1.1, "score": 0.8},
            {"word": "今日は", "start": 1.3, "end": 1.7, "score": 0.9},
            {"word": "2026"},
            {"word": "年", "start": 2.2, "end": 2.4, "score": 0.7}]}]}
        faster = {"segments": [{"start": 0.0, "end": 1.0, "words": [
            {"word": " Hello", "start": 0.0, "end": 0.4, "probability": 0.95},
            {"word": " world.", "start": 0.4, "end": 1.0, "probability": 0.9}]}]}
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            (d / "wx.json").write_text(json.dumps(whisperx, ensure_ascii=False))
            (d / "fw.json").write_text(json.dumps(faster))
            r = subprocess.run([sys.executable, str(script), d / "wx.json", "--out", d / "a.json", "--srt", d / "a.srt"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            caps = json.loads((d / "a.json").read_text())
            self.assertEqual([c["text"] for c in caps], ["こんにちは。", "今日は", "2026", "年"])
            self.assertEqual((caps[2]["startMs"], caps[2]["endMs"]), (1700, 2200))  # filled from neighbours
            self.assertIsNone(caps[2]["confidence"])
            self.assertEqual(caps[0]["speaker"], "SPEAKER_00")
            srt = (d / "a.srt").read_text()
            self.assertIn("00:00:00,500 --> 00:00:01,100\nこんにちは。", srt)
            self.assertIn("今日は2026年", srt)
            r = subprocess.run([sys.executable, str(script), d / "fw.json", "--out", d / "b.json", "--space"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            caps = json.loads((d / "b.json").read_text())
            self.assertEqual([c["text"] for c in caps], ["Hello", " world."])
            self.assertEqual(caps[0]["confidence"], 0.95)

    def test_openverse_helpers(self):
        ov = load(SKILLS / "media-assets-audio/scripts/openverse_search.py")
        args = Namespace(page_size=5, page=1, license="cc0,by", license_type="commercial", category="sound_effect",
                         extension=None, length="short", aspect_ratio=None, size=None, source=None, mature=False)
        url = ov.build_url("audio", "whoosh hit", args)
        self.assertTrue(url.startswith("https://api.openverse.org/v1/audio/?"))
        for part in ("q=whoosh+hit", "license=cc0%2Cby", "license_type=commercial", "category=sound_effect", "length=short"):
            self.assertIn(part, url)
        self.assertNotIn("mature", url)
        item = ov.simplify({"id": "abc12345-x", "title": "Whoosh", "creator": "A", "license": "by-nc-nd",
                            "license_version": "4.0", "url": "https://x/y.mp3", "foreign_landing_url": "https://x/y",
                            "duration": 1530, "filetype": "mp3", "unused": 1})
        self.assertEqual(item["duration_sec"], 1.53)
        self.assertNotIn("unused", item)
        self.assertEqual(ov.license_label(item), "CC BY-NC-ND 4.0")
        self.assertEqual(ov.license_notes(item), ["表記が必要", "非営利のみ", "改変禁止（切り出し・加工・BGM化に注意）"])
        self.assertEqual(ov.license_notes({"license": "cc0"}), [])
        self.assertIn("https://x/y", ov.credit_line(item))
        self.assertEqual(ov.safe_name(item), "Whoosh_abc12345.mp3")


if __name__ == "__main__":
    unittest.main()
