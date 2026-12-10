"""The server runs a copy of the inference engine of research/deshade: keep the two equal."""

from pathlib import Path

import pytest

SERVER = Path(__file__).resolve().parents[1] / "deshade"
RESEARCH = Path(__file__).resolve().parents[2] / "research" / "deshade"


@pytest.mark.parametrize("name", ["inference.py", "guided_filter.py"])
def test_engine_matches_research_copy(name):
    if not (RESEARCH / name).is_file():
        pytest.skip("research/ is not part of this checkout")
    assert (SERVER / name).read_bytes() == (RESEARCH / name).read_bytes(), (
        f"server/deshade/{name} differs from research/deshade/{name}: copy the research version"
    )
