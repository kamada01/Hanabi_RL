from hanabi_rl.engine.cards import RANKS, Color
from hanabi_rl.engine.knowledge import CardKnowledge


# test clue
def test_clues_update_color_rank():
    a = CardKnowledge()
    a.update_color_clue(Color.RED, touched=False)
    assert a.color_options == set(Color) - {Color.RED}
    a.update_color_clue(Color.WHITE, touched=False)
    assert len(a.color_options) == 3

    b = CardKnowledge()
    b.update_color_clue(Color.BLUE, touched=True)
    assert b.color_options == {Color.BLUE}

    a.update_rank_clue(1, touched=False)
    assert a.rank_options == set(RANKS) - {1}

    b.update_rank_clue(2, touched=True)
    assert b.rank_options == {2}
    a.update_rank_clue(3, touched=True)
    assert b.rank_options == {2}
