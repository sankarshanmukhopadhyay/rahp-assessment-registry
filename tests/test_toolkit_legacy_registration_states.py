import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import verify_toolkit_legacy_registration_states as module


class LegacyRegistrationStateTests(unittest.TestCase):
    def setUp(self):
        paths = [(p, "active") for p in module.REPLACEMENTS]
        paths += [(p, "disabled_manually") for p in sorted(module.CURRENT_WRITER_WORKFLOWS)]
        self.rows = [{"id": i + 1, "path": p, "state": s}
                     for i, (p, s) in enumerate(paths)]

    def verify(self, rows=None, total=None):
        rows = self.rows if rows is None else rows
        return module.verify(lambda url: {"total_count": len(rows) if total is None else total,
                                           "workflows": rows})

    def test_current_cutover_configuration(self):
        evidence = self.verify()
        self.assertTrue(evidence["legacy_registration_retirement_verified"])
        self.assertEqual(len(evidence["disabled_external_writer_registrations"]), 4)
        self.assertEqual(len(evidence["replacement_registrations"]), 5)
        self.assertEqual(set(evidence["absent_legacy_registrations"]), module.RETIRED_WRITER_WORKFLOWS)
        self.assertFalse(evidence["historical_dispatch_denial_observed"])
        self.assertFalse(evidence["registry_cutover_authorized"])
        self.assertFalse(evidence["toolkit_external_case_publication_exclusive"])

    def test_present_retired_predecessor_must_be_disabled(self):
        for path in module.RETIRED_WRITER_WORKFLOWS:
            row = {"id": 100, "path": path, "state": "disabled_manually"}
            self.assertEqual(len(self.verify(self.rows + [row])["retired_legacy_registrations"]), 1)
            with self.assertRaises(module.RegistrationError):
                self.verify(self.rows + [dict(row, state="active")])

    def test_missing_duplicate_or_disabled_observer_fails(self):
        for row in self.rows[:len(module.REPLACEMENTS)]:
            others = [r for r in self.rows if r != row]
            for bad in (others, self.rows + [dict(row, id=100)],
                        others + [dict(row, state="disabled_manually")]):
                with self.subTest(row=row, bad=bad), self.assertRaises(module.RegistrationError):
                    self.verify(bad)

    def test_active_missing_or_ambiguous_current_writer_fails(self):
        for row in self.rows[len(module.REPLACEMENTS):]:
            others = [r for r in self.rows if r != row]
            for bad in (others, self.rows + [dict(row, id=100)],
                        others + [dict(row, state="active")],
                        others + [dict(row, state="disabled_inactivity")]):
                with self.subTest(row=row, bad=bad), self.assertRaises(module.RegistrationError):
                    self.verify(bad)

    def test_incomplete_inventory_or_duplicate_id_fails(self):
        with self.assertRaises(module.RegistrationError):
            self.verify(total=len(self.rows) + 1)
        with self.assertRaises(module.RegistrationError):
            self.verify(self.rows + [{"id": 1, "path": "foreign.yml", "state": "active"}])
        with self.assertRaises(module.RegistrationError):
            module.verify(lambda url: {})

    def test_paginated_inventory_requires_complete_read(self):
        first = self.rows + [{"id": i + 100, "path": f"unrelated-{i}.yml", "state": "active"}
                             for i in range(100 - len(self.rows))]
        last = [{"id": 999, "path": "other.yml", "state": "active"}]
        def fetch(url):
            return {"total_count": 101, "workflows": first if url.endswith("page=1") else last}
        self.assertTrue(module.verify(fetch)["legacy_registration_retirement_verified"])
        with self.assertRaises(module.RegistrationError):
            module.verify(lambda url: {"total_count": 101, "workflows": first if url.endswith("page=1") else []})


if __name__ == "__main__":
    unittest.main()
