# Author: Said Sezer

import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import DEFAULT, patch

from cli import runways_menu


class RunwaysMenuTests(unittest.TestCase):
    def run_menu(self, inputs, **results):
        output = StringIO()
        with patch.multiple(
            runways_menu,
            get_runways=DEFAULT,
            get_runways_by_airport=DEFAULT,
            add_runway=DEFAULT,
            get_lighted_runways=DEFAULT,
            get_surfaces_with_many_runways=DEFAULT,
        ) as backend, patch("builtins.input", side_effect=inputs), redirect_stdout(output):
            for name, function in backend.items():
                function.return_value = results.get(name, [])
            runways_menu.runways_menu()
        return output.getvalue(), backend

    def test_invalid_menu_choices_are_retried_and_zero_returns(self):
        output, backend = self.run_menu(["abc", "-1", "5", "0"])
        self.assertIn("Ana Menüye Dön", output)
        self.assertIn("Geçersiz giriş", output)
        self.assertIn("en az 0", output)
        self.assertIn("en fazla 4", output)
        for function in backend.values():
            function.assert_not_called()

    def test_lighted_report_validates_length_and_uses_week8_default(self):
        row = (1, "Test Airport", "Istanbul", "ASPH", 12000)
        output, backend = self.run_menu(
            ["1", "abc", "-1", "", "", "0"],
            get_lighted_runways=[row],
        )
        backend["get_lighted_runways"].assert_called_once_with(10000)
        self.assertIn("Test Airport", output)
        self.assertIn("Istanbul", output)
        self.assertIn("12000", output)
        self.assertNotIn(str(row), output)

    def test_surface_report_uses_week8_threshold_and_separate_surface_values(self):
        output, backend = self.run_menu(
            ["2", "", "", "0"],
            get_surfaces_with_many_runways=[("ASPH", 1002), ("ASP", 1001)],
        )
        backend["get_surfaces_with_many_runways"].assert_called_once_with(1000)
        self.assertIn("ASPH", output)
        self.assertIn("ASP", output)
        self.assertIn("1002", output)
        self.assertNotIn("('ASPH', 1002)", output)

    def test_list_all_validates_limit_and_formats_nullable_fields(self):
        row = (1, 6523, "LTFM", None, 150, None, 1, 0, None, None)
        output, backend = self.run_menu(
            ["3", "", "abc", "-1", "", "", "0"],
            get_runways=[row],
        )
        backend["get_runways"].assert_called_once_with(limit=10)
        backend["get_runways_by_airport"].assert_not_called()
        self.assertIn("LTFM", output)
        self.assertNotIn("None", output)
        self.assertNotIn(str(row), output)

    def test_select_can_use_existing_airport_filter(self):
        row = (1, 6523, "LTFM", 12000, 150, "ASPH", 1, 0, "09", "27")
        output, backend = self.run_menu(
            ["3", "6523", "", "0"],
            get_runways_by_airport=[row],
        )
        backend["get_runways_by_airport"].assert_called_once_with(6523)
        backend["get_runways"].assert_not_called()
        self.assertIn("LTFM", output)
        self.assertIn("09", output)
        self.assertIn("27", output)

    def test_insert_validates_numbers_and_normalizes_codes(self):
        _, backend = self.run_menu(
            ["4", "abc", "-1", "900001", "6523", "", "  test-01  ",
             "0", "12000", "150", "  asph  ", "2", "1", "-1", "0",
             "  09  ", "-", "", "0"],
            add_runway=True,
        )
        backend["add_runway"].assert_called_once_with(
            runway_id=900001,
            airport_ref=6523,
            airport_ident="TEST-01",
            length_ft=12000,
            width_ft=150,
            surface="ASPH",
            lighted=1,
            closed=0,
            le_ident="09",
            he_ident=None,
        )

    def test_insert_defaults_flags_and_reports_failure_without_leaving_menu(self):
        output, backend = self.run_menu(
            ["4", "900001", "6523", "LTFM", "12000", "150", "ASPH",
             "", "", "-", "-", "", "0"],
            add_runway=False,
        )
        self.assertIn("eklenemedi", output)
        self.assertEqual(output.count("Ana Menüye Dön"), 2)
        self.assertEqual(backend["add_runway"].call_args.kwargs["lighted"], 0)
        self.assertEqual(backend["add_runway"].call_args.kwargs["closed"], 0)

    def test_empty_results_are_explained_for_every_read_action(self):
        for result in ([], None):
            for inputs in (["1", "", "", "0"], ["2", "", "", "0"],
                           ["3", "", "", "", "0"], ["3", "999999", "", "0"]):
                with self.subTest(result=result, inputs=inputs):
                    output, _ = self.run_menu(
                        inputs,
                        get_runways=result,
                        get_runways_by_airport=result,
                        get_lighted_runways=result,
                        get_surfaces_with_many_runways=result,
                    )
                    self.assertIn("bulunamadı", output)
                    self.assertNotIn("None", output)

    def test_long_report_states_the_total_and_display_limit(self):
        rows = [(i, "Test Airport", "Istanbul", "ASPH", 12000) for i in range(25)]
        output, _ = self.run_menu(
            ["1", "", "", "0"], get_lighted_runways=rows,
        )
        self.assertIn("25", output)
        self.assertIn("20", output)
        self.assertEqual(output.count("Test Airport"), 20)


if __name__ == "__main__":
    unittest.main()
