import math

import cv2
import numpy as np
import pytest

from decision import backproject, evaluate_candidates, image_moments_geometry, select_target


def test_grasp_geometry_on_horizontal_ellipse():
    mask = np.zeros((200, 200), dtype=np.uint8)
    cv2.ellipse(mask, (100, 100), (60, 20), 0, 0, 360, 1, -1)
    geom = image_moments_geometry(mask > 0)
    assert np.allclose(geom["center_xy"], [100, 100], atol=1.0)
    assert abs(geom["major_axis_px"] - 120) < 8
    assert abs(geom["minor_axis_px"] - 40) < 8
    assert abs(geom["major_yaw_deg"] - 0) < 3 or abs(geom["major_yaw_deg"] - 180) < 3
    assert abs(geom["grasp_yaw_deg"] - 90) < 3


def test_select_filters_low_iou_and_picks_nearest_valid():
    masks = np.zeros((2, 200, 200), dtype=bool)
    masks[0, 60:90, 60:90] = True
    masks[1, 100:130, 100:130] = True
    rows = [
        {"id": 1, "proximity": 9.0, "proximity_rank": 1, "sam_iou": 0.4, "mask_area_px": 900},
        {"id": 2, "proximity": 3.0, "proximity_rank": 2, "sam_iou": 0.9, "mask_area_px": 900},
    ]
    candidates = evaluate_candidates(rows, masks, (200, 200), min_sam_iou=0.75)
    assert not candidates[0].valid
    target = select_target(candidates)
    assert target.id == 2


def test_backprojection():
    point = backproject(400, 300, 1.0, fx=600, fy=600, cx=400, cy=300)
    assert np.allclose(point, [0, 0, 1])
    point = backproject(500, 300, 2.0, fx=500, fy=500, cx=400, cy=300)
    assert np.allclose(point, [0.4, 0.0, 2.0])


def test_select_raises_when_no_valid():
    masks = np.zeros((1, 200, 200), dtype=bool)
    masks[0, 60:90, 60:90] = True
    rows = [{"id": 1, "proximity": 1.0, "proximity_rank": 1, "sam_iou": 0.1, "mask_area_px": 900}]
    candidates = evaluate_candidates(rows, masks, (200, 200))
    with pytest.raises(ValueError):
        select_target(candidates)
