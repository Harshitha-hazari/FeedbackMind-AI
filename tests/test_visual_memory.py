
from modules.visual_memory import (
    get_visual_memory_summary,
    search_visual_memory
)


def test_visual_memory_summary():

    result = get_visual_memory_summary()

    assert "total_cases" in result
    assert "products" in result
    assert "recent_cases" in result


def test_visual_memory_products():

    result = get_visual_memory_summary()

    assert isinstance(result["products"], list)


def test_empty_visual_search():

    result = search_visual_memory("")

    assert result == []


def test_visual_search_limit():

    result = search_visual_memory(
        "product damage",
        limit=2
    )

    assert len(result) <= 2


def test_visual_search_invalid_query():

    result = search_visual_memory(None)

    assert result == []
