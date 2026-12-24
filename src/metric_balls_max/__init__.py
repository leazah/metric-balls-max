"""Maximum number of distinct balls in finite metric spaces (arXiv:2612.38716v1)."""

from .balls import ball_profile, balls, count_balls, distance_order
from .bruteforce import BruteForceResult, brute_force
from .constructions import (
    THREE_POINT_SPACE,
    adjoined_distances,
    even_semimetric,
    extremal_metric,
    extremal_semimetric,
    lemma_space,
    odd_semimetric,
    step3_key,
    step3_linear,
    step3_sorted,
)
from .formulas import A263511_PREFIX, PAPER_SEQUENCE, max_balls, profile_bounds
from .spaces import (
    Distance,
    InvalidInputError,
    Matrix,
    is_metric,
    metrize,
    validate_semimetric,
)

__version__ = "0.1.0"

__all__ = [
    "A263511_PREFIX",
    "PAPER_SEQUENCE",
    "THREE_POINT_SPACE",
    "BruteForceResult",
    "Distance",
    "InvalidInputError",
    "Matrix",
    "__version__",
    "adjoined_distances",
    "ball_profile",
    "balls",
    "brute_force",
    "count_balls",
    "distance_order",
    "even_semimetric",
    "extremal_metric",
    "extremal_semimetric",
    "is_metric",
    "lemma_space",
    "max_balls",
    "metrize",
    "odd_semimetric",
    "profile_bounds",
    "step3_key",
    "step3_linear",
    "step3_sorted",
    "validate_semimetric",
]
