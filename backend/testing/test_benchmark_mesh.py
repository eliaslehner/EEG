import math
import tempfile
import unittest
from pathlib import Path

from benchmark_mesh import (
    format_latex_number,
    parse_float_list,
    read_summary_csv,
    summarize_by_algorithm,
    write_summary_csv,
)


class BenchmarkMeshHelpersTest(unittest.TestCase):
    def test_parse_float_list_accepts_comma_separated_values(self):
        self.assertEqual(parse_float_list("0.10,0.15, 0.20"), [0.10, 0.15, 0.20])

    def test_parse_float_list_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            parse_float_list(" , ")

    def test_summarize_by_algorithm_computes_mean_and_sample_std(self):
        rows = [
            {"algorithm": "alpha_shapes", "mesh_time_s": 1.0, "raw_faces": 10},
            {"algorithm": "alpha_shapes", "mesh_time_s": 3.0, "raw_faces": 14},
            {"algorithm": "marching_cubes", "mesh_time_s": 4.0, "raw_faces": 100},
        ]

        summary = summarize_by_algorithm(rows, ["mesh_time_s", "raw_faces"])

        self.assertEqual(summary["alpha_shapes"]["runs"], 2)
        self.assertEqual(summary["alpha_shapes"]["mesh_time_s_mean"], 2.0)
        self.assertAlmostEqual(summary["alpha_shapes"]["mesh_time_s_std"], 1.41421356)
        self.assertEqual(summary["alpha_shapes"]["raw_faces_mean"], 12.0)
        self.assertEqual(summary["marching_cubes"]["mesh_time_s_std"], 0.0)

    def test_format_latex_number_handles_missing_values_and_precision(self):
        self.assertEqual(format_latex_number(None), "--")
        self.assertEqual(format_latex_number(12.3456), "12.35")
        self.assertEqual(format_latex_number(12345.0, precision=0), "12,345")

    def test_read_summary_csv_round_trips_written_summary(self):
        rows = [
            {"algorithm": "alpha_shapes", "mesh_time_s": 1.0, "raw_faces": 10},
            {"algorithm": "alpha_shapes", "mesh_time_s": 3.0, "raw_faces": 14},
            {"algorithm": "marching_cubes", "mesh_time_s": 4.0, "raw_faces": 100},
        ]
        metrics = ["mesh_time_s", "raw_faces"]
        summary = summarize_by_algorithm(rows, metrics)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "summary.csv"
            write_summary_csv(path, summary, metrics)
            loaded = read_summary_csv(path)

        self.assertEqual(set(loaded), {"alpha_shapes", "marching_cubes"})
        self.assertEqual(loaded["alpha_shapes"]["runs"], 2.0)
        self.assertAlmostEqual(loaded["alpha_shapes"]["mesh_time_s_mean"], 2.0)
        self.assertAlmostEqual(loaded["alpha_shapes"]["mesh_time_s_std"], 1.41421356)
        self.assertAlmostEqual(loaded["marching_cubes"]["mesh_time_s_mean"], 4.0)

    def test_read_summary_csv_coerces_blank_cells_to_nan(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "summary.csv"
            path.write_text(
                "algorithm,runs,mesh_time_s_mean,mesh_time_s_std\n"
                "alpha_shapes,1,2.5,\n",
                encoding="utf-8",
            )
            loaded = read_summary_csv(path)

        self.assertEqual(loaded["alpha_shapes"]["mesh_time_s_mean"], 2.5)
        self.assertTrue(math.isnan(loaded["alpha_shapes"]["mesh_time_s_std"]))


if __name__ == "__main__":
    unittest.main()
