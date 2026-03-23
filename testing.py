from utils.pathfinding import Pathfind

def test_build_cspace_for_agent_footprint_large_grid():
    # 5x6 grid, agent footprint = 2 rows x 2 cols
    # Valid top-left positions:
    # rows 0..3 and cols 0..3
    grid = [
        [1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1],
        [1, 1, 1, 0, 1, 1],
        [1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1],
    ]

    pf = Pathfind(grid, agent_w=2, agent_h=2)

    assert pf.cspace == [
    [0, 0, 0, 0, 0, 1],
    [0, 0, 1, 1, 0, 1],
    [0, 0, 1, 1, 0, 1],
    [0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1],
    ]