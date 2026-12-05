import unittest

import numpy as np

from study import CORNERS, ROT, SHIFT, rigid_fit, simulate, summarize


class RegistrationTests(unittest.TestCase):
    def assert_pose_recovered(self, x):
        r, t = rigid_fit(x, x @ ROT.T + SHIFT)
        np.testing.assert_allclose(r, ROT, atol=1e-12)
        np.testing.assert_allclose(t, SHIFT, atol=1e-12)

    def test_known_pose(self):
        self.assert_pose_recovered(CORNERS)

    def test_nondegenerate_coplanar_points(self):
        self.assert_pose_recovered(CORNERS[[0, 1, 2, 3]])

    def test_reflection_is_not_fit_exactly(self):
        y = CORNERS * [-1., 1., 1.]
        r, t = rigid_fit(CORNERS, y)
        self.assertAlmostEqual(np.linalg.det(r), 1.)
        self.assertGreater(np.linalg.norm(CORNERS @ r.T + t - y), 1.)

    def test_invalid(self):
        for x in (np.zeros((8, 3)), np.arange(9).reshape(3, 3), np.full((3, 3), np.nan),
                  np.zeros((2, 3)), np.zeros((3, 2))):
            with self.assertRaises(ValueError):
                rigid_fit(x, x)

    def test_replay_and_pairing(self):
        rows = simulate(12, 8)
        self.assertEqual(rows, simulate(12, 8))
        self.assertEqual(len(rows), 24)
        _, diff = summarize(rows)
        expected = [rows[i+1]["fre_mm"] - rows[i]["fre_mm"] for i in range(0, 24, 2)]
        self.assertAlmostEqual(diff[0]["mean_difference_mm"], np.mean(expected))
