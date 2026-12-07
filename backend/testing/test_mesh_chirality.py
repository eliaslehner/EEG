"""
Regression test for the exported brain mesh's left-right orientation.

A single-axis negation in the mesh export is a reflection (determinant -1),
which silently mirrors the brain so that, e.g., a top-down nose-up view shows
the anatomical-left hemisphere on the screen-right. The export must instead use
a proper rotation (determinant +1) so the rendered geometry has the same
handedness as the real brain.

This test is viewing-independent: it builds an anatomical basis
(right, anterior, superior) purely from Destrieux region names and checks that
the basis is right-handed, exactly as the real (R, A, S) frame is. A mirrored
mesh flips the sign of that determinant.
"""

import json
import unittest
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "frontend" / "public" / "data"
PLY_PATH = DATA_DIR / "brain_mesh_destrieux_mapped.ply"
META_PATH = DATA_DIR / "region_metadata.json"

# Anatomical reference regions (base names, hemisphere-agnostic). Chosen to be
# unambiguously anterior / posterior / superior / inferior regardless of axes.
ANTERIOR = {"G_and_S_transv_frontopol", "G_and_S_frontomargin"}
POSTERIOR = {"Pole_occipital", "G_occipital_sup", "S_calcarine", "G_cuneus"}
SUPERIOR = {"G_parietal_sup", "G_precuneus", "S_intrapariet_and_P_trans"}
INFERIOR = {"Pole_temporal", "G_temporal_inf", "G_oc-temp_lat-fusifor"}


def _load_ply_vertices(path):
    """Read XYZ vertices from the binary little-endian PLY (numpy only)."""
    raw = path.read_bytes()
    header_end = raw.index(b"end_header\n") + len(b"end_header\n")
    header = raw[:header_end].decode("ascii").splitlines()
    n_verts = int(
        next(l for l in header if l.startswith("element vertex")).split()[-1]
    )
    # Layout written by the pipeline: double xyz + double normals + uchar rgb.
    vdt = np.dtype(
        [("x", "<f8"), ("y", "<f8"), ("z", "<f8"),
         ("nx", "<f8"), ("ny", "<f8"), ("nz", "<f8"),
         ("r", "u1"), ("g", "u1"), ("b", "u1")]
    )
    vs = np.frombuffer(raw, dtype=vdt, count=n_verts, offset=header_end)
    return np.stack([vs["x"], vs["y"], vs["z"]], axis=1)


@unittest.skipUnless(
    PLY_PATH.exists() and META_PATH.exists(),
    "exported mesh / region_metadata not present",
)
class MeshChiralityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.V = _load_ply_vertices(PLY_PATH)
        meta = json.loads(META_PATH.read_text())
        vrid = np.asarray(meta["vertex_region_ids"])
        id_to_name = {r["id"]: r["name"] for r in meta["regions"]}
        names = np.array([id_to_name.get(int(i), "") for i in vrid]).astype(str)
        cls.names = names
        cls.base = np.array(
            [n[2:] if n[:2] in ("L ", "R ") else n for n in names]
        )
        cls.is_l = np.char.startswith(names, "L ")
        cls.is_r = np.char.startswith(names, "R ")

    def _centroid(self, mask):
        return self.V[mask].mean(axis=0)

    def _set_centroid(self, base_names):
        return self._centroid(np.isin(self.base, list(base_names)))

    def _anatomical_basis(self):
        right = self._centroid(self.is_r) - self._centroid(self.is_l)
        anterior = self._set_centroid(ANTERIOR) - self._set_centroid(POSTERIOR)
        superior = self._set_centroid(SUPERIOR) - self._set_centroid(INFERIOR)
        return right, anterior, superior

    def test_mesh_is_not_mirrored(self):
        """(right, anterior, superior) must be right-handed, like real (R,A,S)."""
        right, anterior, superior = self._anatomical_basis()
        det = float(np.linalg.det(np.stack([right, anterior, superior], axis=0)))
        self.assertGreater(
            det, 0.0,
            "Mesh is left-right MIRRORED (reflection, det<0): the anatomical "
            "right/anterior/superior basis is left-handed. Fix the export "
            "reorientation in backend/model/pointcloud.py to a proper rotation.",
        )

    def test_top_down_screen_right_is_anatomical_right(self):
        """In a top-down nose-up view, screen-right must be anatomical right."""
        right, anterior, superior = self._anatomical_basis()
        up = anterior / np.linalg.norm(anterior)          # screen-up = anterior
        out = superior / np.linalg.norm(superior)         # toward viewer = superior
        screen_right = np.cross(up, out)
        self.assertGreater(
            float(np.dot(screen_right, right / np.linalg.norm(right))), 0.0,
            "Top-down nose-up view shows the LEFT hemisphere on the screen-right.",
        )

    def test_hemispheres_separate_on_z(self):
        """L/R labels must occupy opposite sides of the medial-lateral (Z) axis."""
        self.assertLess(self.V[self.is_l, 2].mean(), 0.0)
        self.assertGreater(self.V[self.is_r, 2].mean(), 0.0)


if __name__ == "__main__":
    unittest.main()
