from hanabi_rl.engine.cards import RANKS, Card, Color
from hanabi_rl.engine.hand import Hand, HandSlot
from hanabi_rl.engine.knowledge import CardKnowledge

R3, B1, R5, G2 = (
    Card(Color.RED, 3),
    Card(Color.BLUE, 1),
    Card(Color.RED, 5),
    Card(Color.GREEN, 2),
)


def make_hand(*cards: Card) -> Hand:
    hand = Hand()
    for card in cards:
        hand.add(card)
    return hand


def test_new_slots_fresh_knowledge():
    a, b = HandSlot(R3), HandSlot(B1)
    assert a.knowledge == CardKnowledge()
    assert a.knowledge is not b.knowledge

    hand_1 = make_hand(R3, B1, R5, G2)
    removed = hand_1.remove(1)
    assert len(hand_1._slots) == 3
    assert removed == B1
    hand_1.add(B1)
    assert len(hand_1) == 4
    assert hand_1.cards[3] == B1


def test_update_color_knowledge():
    hand_1 = make_hand(R3, B1, R5, G2)
    red_slots = hand_1.update_color_clue(Color.RED)
    assert red_slots == [0, 2]
    assert hand_1.knowledge[0].color_options == {Color.RED}
    assert hand_1.knowledge[1].color_options == {
        c for c in Color if c not in {Color.RED}
    }


def test_update_rank_knowledge():
    hand_1 = make_hand(R3, B1, R5, G2)
    five_slots = hand_1.update_rank_clue(5)
    assert five_slots == [2]
    assert hand_1.knowledge[2].rank_options == {5}
    assert hand_1.knowledge[1].rank_options == {r for r in RANKS if r not in {5}}
