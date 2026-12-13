"""Geometry and loop checks for the rotating Nacre map."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from rotate_nacre import MAP, load_map, project, renderer


class GlobeTests(unittest.TestCase):
    def test_equator_poles_and_horizon(self):
        # Centre, east, west, north, south, and a point 30 degrees east.
        x = np.array([0, 1, -1, 0, 0, 0.5])
        y = np.array([0, 0, 0, 1, -1, 0])
        u, v, z = project(x, y, 0)
        np.testing.assert_allclose(u, [0.5, 0.75, 0.25, 0.5, 0.5, 7 / 12])
        np.testing.assert_allclose(v, [0.5, 0.5, 0.5, 0, 1, 0.5])
        np.testing.assert_allclose(z, [1, 0, 0, 0, 0, np.sqrt(0.75)])

    def test_tilt_rotates_without_stretching(self):
        angle = np.deg2rad(10)
        _, v, z = project(np.sin(angle), np.cos(angle), 10)
        self.assertAlmostEqual(v, 0)
        self.assertAlmostEqual(z, 0)

    def test_rejects_non_global_aspect_ratio(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "square.png"
            Image.new("RGB", (64, 64)).save(path)
            with self.assertRaisesRegex(ValueError, "2:1"):
                load_map(path)

    def test_loop_uses_both_hemispheres(self):
        render = renderer(load_map(MAP), 128, 10)
        first = render(0)
        self.assertFalse(np.array_equal(first, render(0.5)))
        np.testing.assert_array_equal(first, render(1))


if __name__ == "__main__":
    unittest.main()
