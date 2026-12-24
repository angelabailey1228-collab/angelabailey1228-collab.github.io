"""Offline regression tests. Run with python -B -m unittest -v test_portfolio."""
import csv
import json
from pathlib import Path
import shutil
from statistics import mean
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


def rows(slug):
    with (ROOT / "projects" / slug / "results.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class ReportedResults(unittest.TestCase):
    """Recompute headline results from the aggregates without importing the demos."""

    def test_matched_station_utilization(self):
        matched = {r["month"]: r for r in rows("ev-analysis") if r["cohort"] == "matched"}
        jan, jul = matched["2025-01"], matched["2025-07"]
        rates = []
        for r in (jan, jul):
            self.assertEqual(int(r["stations"]), 5661)
            minutes = int(r["guns"]) * int(r["days"]) * 1440
            rates.append(100 * float(r["minutes"]) / minutes)
        self.assertAlmostEqual(rates[1] - rates[0], 4.421, places=3)

    def test_relative_rmse_reduction(self):
        scores = {r["design"]: float(r["rmse"]) for r in rows("sampling-audit") if r["n"] == "500"}
        self.assertAlmostEqual(100 * (1 - scores["RF8_neyman"] / scores["B1"]), 24.91, places=2)
        self.assertAlmostEqual(100 * (scores["B3"] - scores["RF8_neyman"]), 0.0073, places=4)

    def test_text_supervision_gain_over_fusion(self):
        full = {(r["split"], r["model"]): int(r["hits"]) / int(r["targets"])
                for r in rows("deep-learning") if r["task"] == "SD198" and r["setting"] == "all"}
        gains = [full[s, "fusion_text"] - full[s, "fusion"] for s in ("42", "43", "44")]
        self.assertAlmostEqual(100 * mean(gains), 0.71, places=2)

    def test_denoising_holdout(self):
        data = {(r["sigma"], r["config"]): r for r in rows("bsd68-doe") if r["phase"] == "holdout"}
        for sigma, expected, wins in [("15", -1.03, 4), ("25", 0.93, 20), ("50", -2.29, 1)]:
            with self.subTest(sigma=sigma):
                v2, v3 = data[sigma, "V2"], data[sigma, "V3"]
                self.assertEqual(int(v3["images"]), 20)
                self.assertEqual(int(v3["v3_wins_psnr"]), wins)
                self.assertAlmostEqual(float(v3["psnr_db"]) - float(v2["psnr_db"]), expected, places=2)


class SiteCommands(unittest.TestCase):
    """Run every mutating command in a fresh disposable checkout."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site = Path(tmp.name) / "site"
        skip = shutil.ignore_patterns(".git", ".venv", "__pycache__", ".env*", "private", "raw")
        shutil.copytree(ROOT, self.site, ignore=skip)

    def cli(self, *args, stdin="", fails=False):
        proc = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "portfolio.py", *args],
            cwd=self.site, input=stdin, capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(proc.returncode != 0, fails, proc.stderr or proc.stdout)

    def test_build_and_read_only_drift_check(self):
        self.cli("build")
        self.cli("check")
        index = self.site / "index.html"
        reference = index.read_bytes()
        index.write_bytes(b"stale")
        self.cli("check", fails=True)
        self.assertEqual(index.read_bytes(), b"stale")
        self.cli("build")
        self.assertEqual(index.read_bytes(), reference)

    def test_project_registration_and_feature_swap(self):
        slug = "test-audit"
        answers = f"{slug}\n1\nAudit fixture\nTeam analysis\nSampling\nFive observations.\n"
        self.cli("new", stdin=answers)
        for filename in ("README.md", "index.html"):
            self.assertIn("Audit fixture", (self.site / filename).read_text(encoding="utf-8"))
        pins = self.site / "featured.json"
        before = json.loads(pins.read_text(encoding="utf-8"))
        self.cli("feature", slug, "1", fails=True)
        self.assertEqual(json.loads(pins.read_text(encoding="utf-8")), before)
        projects = self.site / "projects"
        shutil.copyfile(projects / before[0] / "cover.png", projects / slug / "cover.png")
        self.cli("feature", slug, "1")
        self.cli("feature", slug, "2")
        self.assertEqual(json.loads(pins.read_text(encoding="utf-8")), [before[1], slug, *before[2:]])
        self.cli("check")

    def test_new_rejects_path_escape_and_existing_directory(self):
        project = self.site / "projects" / "ev-analysis" / "README.md"
        original = project.read_bytes()
        for slug in ("../outside", "ev-analysis"):
            self.cli("new", stdin=f"{slug}\n1\nNew\nTest\nTest\nTest\n", fails=True)
        self.assertFalse((self.site / "outside").exists())
        self.assertEqual(project.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
