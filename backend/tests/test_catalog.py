from app.catalog import V0_PERSONAS, V0_TRACKS, load_roadmaps


def test_all_12_v0_roadmaps_present_and_valid():
    roadmaps = load_roadmaps()
    combos = {(r.persona, r.track) for r in roadmaps}
    expected = {(p, t) for p in V0_PERSONAS for t in V0_TRACKS}
    assert combos == expected
    assert len(roadmaps) == 12


def test_every_roadmap_has_four_stages_with_actions():
    for roadmap in load_roadmaps():
        stage_names = [s.name for s in roadmap.stages]
        assert stage_names == ["Learn", "Build signal", "Bridge role", "Target role"]
        for stage in roadmap.stages:
            assert len(stage.actions) >= 1
            for text, _url in stage.actions:
                assert text.strip()
