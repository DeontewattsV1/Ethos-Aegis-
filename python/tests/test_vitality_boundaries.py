"""Boundary contracts for the five-tier VitalityLevel classification."""
import pytest

from ethos_aegis.vitality.protocol import VitalityLevel


# The 20/40/60/80/100 values are the representative points shown on the
# README vitality gauge; each must land in the band its label names.
@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (20, VitalityLevel.SEPTIC),
        (40, VitalityLevel.LEUKOPENIC),
        (60, VitalityLevel.DEPLETED),
        (80, VitalityLevel.HEALTHY),
        (100, VitalityLevel.THRIVING),
    ],
)
def test_representative_gauge_values_map_to_their_labels(score, expected):
    assert VitalityLevel.from_score(score) is expected


# Exact edges of the implemented bands: 30, 50, 70 and 85. A value one
# tenth below an edge stays in the lower band.
@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0, VitalityLevel.SEPTIC),
        (29.9, VitalityLevel.SEPTIC),
        (30, VitalityLevel.LEUKOPENIC),
        (49.9, VitalityLevel.LEUKOPENIC),
        (50, VitalityLevel.DEPLETED),
        (69.9, VitalityLevel.DEPLETED),
        (70, VitalityLevel.HEALTHY),
        (84.9, VitalityLevel.HEALTHY),
        (85, VitalityLevel.THRIVING),
        (100, VitalityLevel.THRIVING),
    ],
)
def test_exact_band_boundaries(score, expected):
    assert VitalityLevel.from_score(score) is expected


def test_out_of_range_scores_fall_back_to_nearest_band():
    assert VitalityLevel.from_score(-1) is VitalityLevel.SEPTIC
    assert VitalityLevel.from_score(101) is VitalityLevel.THRIVING


def test_every_level_is_reachable_and_ordered_by_severity():
    reached = {
        VitalityLevel.from_score(score)
        for score in (0, 30, 50, 70, 85)
    }
    assert reached == set(VitalityLevel)
    assert (
        VitalityLevel.THRIVING.value
        > VitalityLevel.HEALTHY.value
        > VitalityLevel.DEPLETED.value
        > VitalityLevel.LEUKOPENIC.value
        > VitalityLevel.SEPTIC.value
    )
