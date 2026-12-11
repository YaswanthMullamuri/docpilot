from app.agent import _parse_route


def test_parse_route_valid_json():
    r = _parse_route('noise {"tools": ["search_github_issues"], "query": "x"} noise', "q")
    assert r == {"tools": ["search_github_issues"], "query": "x"}


def test_parse_route_falls_back_on_garbage():
    assert _parse_route("not json", "q") == {"tools": ["search_docs"], "query": "q"}


def test_parse_route_drops_unknown_tools():
    assert _parse_route('{"tools": ["rm_rf"]}', "q")["tools"] == ["search_docs"]
