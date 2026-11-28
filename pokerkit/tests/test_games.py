""":mod:`pokerkit.tests.test_games` implements unit tests for
:mod:`pokerkit.games`.
"""

from unittest import main, TestCase

from pokerkit.games import (
    BombPot,
    FixedLimitAceToFiveLowballTripleDraw,
    FixedLimitBadacey,
    FixedLimitSevenCardStudHighLowSplitRegular,
    HeadsUpFixedLimitTexasHoldem,
    KuhnPoker,
    NoLimitFiveCardSingleDraw,
    NoLimitRoyalHoldem,
    NoLimitTexasHoldemBombPot,
    PotLimitBigOHoldemHighLowSplitEightOrBetter,
    PotLimitBigOHoldemHighLowSplitEightOrBetterBombPot,
    PotLimitOmahaHoldem,
    PotLimitOmahaHoldemBombPot,
    PotLimitOmahaHoldemHighLowSplitEightOrBetter,
    PotLimitOmahaHoldemHighLowSplitEightOrBetterBombPot,
    RhodeIslandHoldem,
)
from pokerkit.hands import (
    BadugiHand,
    KuhnPokerHand,
    OmahaEightOrBetterLowHand,
    OmahaHoldemHand,
    RegularLowHand,
    StandardHighHand,
)
from pokerkit.state import (
    Automation,
    BettingStructure,
    ChipsPushing,
    Mode,
    Opening,
    State,
    Street,
)
from pokerkit.utilities import Card, Deck

_MANUAL_DEALING_AUTOMATIONS = (
    Automation.ANTE_POSTING,
    Automation.BET_COLLECTION,
    Automation.BLIND_OR_STRADDLE_POSTING,
    Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
    Automation.HAND_KILLING,
    Automation.CHIPS_PUSHING,
    Automation.CHIPS_PULLING,
)


def _check_or_call_street(state: State) -> None:
    street_index = state.street_index

    while (
            state.actor_index is not None
            and state.street_index == street_index
    ):
        state.check_or_call()


def _play_automatically(state: State) -> None:
    while state.status:
        if state.can_stand_pat_or_discard():
            state.stand_pat_or_discard()
        elif state.can_post_bring_in():
            state.post_bring_in()
        else:
            state.check_or_call()


class PotLimitOmahaHoldemTestCase(TestCase):
    def test_double_board(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            [1, 2],
            2,
            200,
            4,
            starting_board_count=2,
            mode=Mode.CASH_GAME,
        )

        state.deal_hole('AcKc3c2c')
        state.deal_hole('AdKd3d2d')
        state.deal_hole('AhKh3h2h')
        state.deal_hole('AsKs3s2s')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.burn_card('??')
        state.deal_board('QcJcTc')
        state.deal_board('QdJdTd')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.burn_card('??')
        state.deal_board('9c')
        state.deal_board('9d')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.burn_card('??')
        state.deal_board('8c')
        state.deal_board('8d')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [202, 202, 198, 198])
        self.assertEqual(state.board_count, 2)
        self.assertEqual(
            list(state.get_board_cards(0)),
            list(Card.parse('QcJcTc9c8c')),
        )
        self.assertEqual(
            list(state.get_board_cards(1)),
            list(Card.parse('QdJdTd9d8d')),
        )

        state = PotLimitOmahaHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            [1, 2],
            2,
            200,
            4,
            starting_board_count=2,
            mode=Mode.CASH_GAME,
        )

        state.deal_hole('AcKc3c2c')
        state.deal_hole('AdKd3d2d')
        state.deal_hole('AhKh3h2h')
        state.deal_hole('AsKs3s2s')
        state.complete_bet_or_raise_to(7)
        state.complete_bet_or_raise_to(24)
        state.complete_bet_or_raise_to(81)
        state.complete_bet_or_raise_to(200)
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.select_runout_count(1)
        state.select_runout_count(1)
        state.select_runout_count(1)
        state.select_runout_count(1)

        state.burn_card('??')
        state.deal_board('QcJcTc')
        state.deal_board('QdJdTd')

        state.burn_card('??')
        state.deal_board('9c')
        state.deal_board('9d')

        state.burn_card('??')
        state.deal_board('8c')
        state.deal_board('8d')

        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [400, 400, 0, 0])
        self.assertEqual(state.board_count, 2)
        self.assertEqual(
            list(state.get_board_cards(0)),
            list(Card.parse('QcJcTc9c8c')),
        )
        self.assertEqual(
            list(state.get_board_cards(1)),
            list(Card.parse('QdJdTd9d8d')),
        )

        state = PotLimitOmahaHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            [1, 2],
            2,
            200,
            4,
            starting_board_count=2,
            mode=Mode.CASH_GAME,
        )

        state.deal_hole('AcKc3c2c')
        state.deal_hole('AdKd3d2d')
        state.deal_hole('AhKh3h2h')
        state.deal_hole('AsKs3s2s')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.burn_card('??')
        state.deal_board('QcJcTc')
        state.deal_board('QdJhTs')
        state.complete_bet_or_raise_to(8)
        state.complete_bet_or_raise_to(32)
        state.complete_bet_or_raise_to(112)
        state.complete_bet_or_raise_to(198)
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.select_runout_count(None)
        state.select_runout_count(None)
        state.select_runout_count(None)
        state.select_runout_count(2)

        state.burn_card('??')
        state.deal_board('7c')
        state.deal_board('7d')

        state.burn_card('??')
        state.deal_board('6c')
        state.deal_board('6d')

        state.burn_card('??')
        state.deal_board('5c')
        state.deal_board('7s')

        state.burn_card('??')
        state.deal_board('4c')
        state.deal_board('6s')

        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [450, 50, 50, 250])
        self.assertEqual(state.board_count, 4)
        self.assertEqual(
            list(state.get_board_cards(0)),
            list(Card.parse('QcJcTc7c6c')),
        )
        self.assertEqual(
            list(state.get_board_cards(1)),
            list(Card.parse('QcJcTc7d6d')),
        )
        self.assertEqual(
            list(state.get_board_cards(2)),
            list(Card.parse('QdJhTs5c4c')),
        )
        self.assertEqual(
            list(state.get_board_cards(3)),
            list(Card.parse('QdJhTs7s6s')),
        )


class NoLimitRoyalHoldemTestCase(TestCase):
    def test_create_state(self) -> None:
        state = NoLimitRoyalHoldem.create_state(
            tuple(Automation),
            True,
            0,
            [1, 2],
            2,
            200,
            3,
        )

        self.assertEqual(len(state.deck), 20)
        self.assertEqual(len(state.deck_cards), 14)
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        self.assertEqual(len(state.deck_cards), 10)
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        self.assertEqual(len(state.deck_cards), 8)
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        self.assertEqual(len(state.deck_cards), 6)
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        self.assertFalse(state.status)


class KuhnPokerTestCase(TestCase):
    def test_create_state(self) -> None:
        state_0 = State(
            (),
            Deck.KUHN_POKER,
            (KuhnPokerHand,),
            (
                Street(
                    False,
                    (False,),
                    0,
                    False,
                    Opening.POSITION,
                    1,
                    1,
                ),
            ),
            BettingStructure.FIXED_LIMIT,
            True,
            (1,) * 2,
            (0,) * 2,
            0,
            (2,) * 2,
            2,
        )
        state_1 = KuhnPoker.create_state(())

        state_0.deck_cards.clear()
        state_1.deck_cards.clear()
        self.assertEqual(state_0, state_1)


class RhodeIslandHoldemTestCase(TestCase):
    def test_create_state(self) -> None:
        state = RhodeIslandHoldem.create_state(())

        self.assertEqual(state.starting_stacks, (155,) * 2)

        state.post_ante()
        state.post_ante()
        state.collect_bets()

        state.deal_hole('As')
        state.deal_hole('Kc')
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.collect_bets()

        state.burn_card('??')
        state.deal_board('Ac')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.collect_bets()

        state.burn_card('??')
        state.deal_board('Qc')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.collect_bets()

        state.show_or_muck_hole_cards()
        state.show_or_muck_hole_cards()
        state.kill_hand()
        state.push_chips()
        state.pull_chips()

        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [100, 210])

        state = RhodeIslandHoldem.create_state(())

        self.assertEqual(state.starting_stacks, (155,) * 2)

        state.post_ante()
        state.post_ante()
        state.collect_bets()

        state.deal_hole('As')
        state.deal_hole('Kc')
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        self.assertFalse(state.can_complete_bet_or_raise_to())
        state.check_or_call()
        state.collect_bets()

        state.burn_card('??')
        state.deal_board('Ac')
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        self.assertFalse(state.can_complete_bet_or_raise_to())
        state.check_or_call()
        state.collect_bets()

        state.burn_card('??')
        state.deal_board('Qc')
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        self.assertFalse(state.can_complete_bet_or_raise_to())
        state.check_or_call()
        state.collect_bets()

        state.show_or_muck_hole_cards()
        state.show_or_muck_hole_cards()
        state.kill_hand()
        state.push_chips()
        state.pull_chips()

        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [000, 310])


class HeadsUpFixedLimitTexasHoldemTestCase(TestCase):
    def test_create_state(self) -> None:
        state = HeadsUpFixedLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (1, 2),
            2,
            4,
            1000,
            2,
        )

        self.assertEqual(state.betting_structure, BettingStructure.FIXED_LIMIT)
        self.assertEqual(
            [
                street.max_completion_betting_or_raising_count
                for street in state.streets
            ],
            [None] * 4,
        )

        for _ in range(10):
            state.complete_bet_or_raise_to()

        self.assertTrue(state.can_complete_bet_or_raise_to())

        state.check_or_call()

        for _ in range(10):
            state.complete_bet_or_raise_to()

        self.assertTrue(state.can_complete_bet_or_raise_to())


class PotLimitOmahaHoldemHighLowSplitEightOrBetterTestCase(TestCase):
    def test_create_state(self) -> None:
        state = PotLimitOmahaHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        self.assertEqual(state.betting_structure, BettingStructure.POT_LIMIT)
        self.assertEqual(
            state.hand_types,
            (OmahaHoldemHand, OmahaEightOrBetterLowHand),
        )

        state.deal_hole('As2sKhKd')
        state.deal_hole('QcQdJcJd')

        self.assertEqual(state.max_completion_betting_or_raising_to_amount, 6)

        _check_or_call_street(state)

        for cards in ('KcTs9d', 'Qs', '5c'):
            state.burn_card('??')
            state.deal_board(cards)
            _check_or_call_street(state)

        # Without a qualifying low, the high hand (a king-high straight)
        # wins the entire pot.
        self.assertFalse(state.status)
        self.assertIsNone(state.get_hand(0, 0, 1))
        self.assertEqual(state.stacks, [198, 202])


class PotLimitBigOHoldemHighLowSplitEightOrBetterTestCase(TestCase):
    def test_create_state(self) -> None:
        state = PotLimitBigOHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        self.assertEqual(state.betting_structure, BettingStructure.POT_LIMIT)
        self.assertEqual(
            state.hand_types,
            (OmahaHoldemHand, OmahaEightOrBetterLowHand),
        )
        self.assertEqual(
            state.streets[0].hole_dealing_statuses,
            (False,) * 5,
        )

        state.deal_hole('AsKsQsJs2c')
        state.deal_hole('9h9d8h8d7c')
        _check_or_call_street(state)

        for cards in ('9s8s3d', '4h', '5c'):
            state.burn_card('??')
            state.deal_board(cards)

            if cards == '5c':
                # Exactly two hole cards are used, so there is no flush.
                self.assertEqual(
                    state.get_hand(0, 0, 0),
                    OmahaHoldemHand('As2c3d4h5c'),
                )
                self.assertEqual(
                    state.get_hand(0, 0, 1),
                    OmahaEightOrBetterLowHand('5c4h3d2cAs'),
                )

            _check_or_call_street(state)

        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [202, 198])


class BombPotTestCase(TestCase):
    def test_create_state(self) -> None:
        game_types: tuple[tuple[type[BombPot], int], ...] = (
            (NoLimitTexasHoldemBombPot, 2),
            (PotLimitOmahaHoldemBombPot, 4),
            (PotLimitOmahaHoldemHighLowSplitEightOrBetterBombPot, 4),
            (PotLimitBigOHoldemHighLowSplitEightOrBetterBombPot, 5),
        )

        for game_type, hole_dealing_count in game_types:
            for board_count in (1, 2):
                state = game_type(
                    tuple(Automation),
                    True,
                    10,
                    2,
                    starting_board_count=board_count,
                )(200, 3)

                self.assertEqual(len(state.streets), 3)
                self.assertEqual(state.blinds_or_straddles, (0,) * 3)
                self.assertEqual(
                    list(map(len, state.hole_cards)),
                    [hole_dealing_count] * 3,
                )

                # The betting begins on the flop, after the antes.
                self.assertEqual(len(state.board_cards), 3)
                self.assertEqual(state.board_count, board_count)
                self.assertEqual(state.total_pot_amount, 30)
                self.assertEqual(state.actor_index, 0)
                self.assertEqual(
                    state.min_completion_betting_or_raising_to_amount,
                    2,
                )

                _play_automatically(state)

                self.assertEqual(sum(state.stacks), 600)

    def test_dealing(self) -> None:
        state = PotLimitOmahaHoldemBombPot.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            10,
            2,
            200,
            3,
            starting_board_count=2,
        )

        # There is no pre-flop betting: the hole cards are dealt first,
        # then a card is burned, and then a flop is dealt for each board.
        self.assertEqual(state.bets, [0, 0, 0])
        self.assertFalse(state.can_burn_card('??'))
        self.assertFalse(state.can_deal_board('3c4d8h'))

        state.deal_hole('As2sKhKd')
        state.deal_hole('Ah2hQcQd')

        self.assertFalse(state.can_burn_card('??'))

        state.deal_hole('JcJdTcTd')

        self.assertIsNone(state.actor_index)
        self.assertFalse(state.can_complete_bet_or_raise_to())
        self.assertFalse(state.can_deal_board('3c4d8h'))

        state.burn_card('??')
        state.deal_board('3c4d8h')

        self.assertIsNone(state.actor_index)

        state.deal_board('JhTs9d')

        self.assertEqual(state.actor_index, 0)
        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            30,
        )

    def test_double_board(self) -> None:
        game_type = PotLimitOmahaHoldemHighLowSplitEightOrBetterBombPot
        state = game_type.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            10,
            2,
            200,
            3,
            mode=Mode.CASH_GAME,
            starting_board_count=2,
        )

        state.deal_hole('As2sKhKd')
        state.deal_hole('Ah2hQcQd')
        state.deal_hole('JcJdTcTd')

        for cards in (('3c4d8h', 'JhTs9d'), ('Kc', '2c'), ('9s', '3s')):
            state.burn_card('??')

            for board_cards in cards:
                state.deal_board(board_cards)

            _check_or_call_street(state)

        # Each board gets half of the pot. On the first board, the three
        # kings win the high, and the low is split between two wheels.
        # On the second board, the three jacks win the entire half, as
        # there is no qualifying low.
        self.assertFalse(state.status)
        self.assertEqual(
            [
                (operation.amounts, operation.board_index)
                for operation in state.operations
                if isinstance(operation, ChipsPushing)
            ],
            [((8, 0, 0), 0), ((4, 3, 0), 0), ((0, 0, 15), 1)],
        )
        self.assertEqual(state.stacks, [202, 193, 205])

    def test_heads_up(self) -> None:
        state = NoLimitTexasHoldemBombPot.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            5,
            2,
            (100, 300),
            2,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.burn_card('??')
        state.deal_board('2c7d9h')

        # The player out of position (i.e., not on the button) acts
        # first.
        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.total_pot_amount, 10)
        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            95,
        )

        state.check_or_call()

        self.assertEqual(state.actor_index, 1)


class FixedLimitSevenCardStudHighLowSplitRegularTestCase(TestCase):
    def test_create_state(self) -> None:
        state = FixedLimitSevenCardStudHighLowSplitRegular.create_state(
            tuple(Automation),
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        self.assertEqual(state.hand_types, (StandardHighHand, RegularLowHand))
        self.assertEqual(
            [street.opening for street in state.streets],
            [Opening.HIGH_CARD] + [Opening.LOW_HAND] * 4,
        )

        _play_automatically(state)

        self.assertEqual(sum(state.stacks), 3000)


class FixedLimitAceToFiveLowballTripleDrawTestCase(TestCase):
    def test_create_state(self) -> None:
        state = FixedLimitAceToFiveLowballTripleDraw.create_state(
            tuple(Automation),
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        self.assertEqual(state.hand_types, (RegularLowHand,))
        self.assertEqual(len(state.streets), 4)
        self.assertEqual(list(map(len, state.hole_cards)), [5] * 3)

        _play_automatically(state)

        self.assertEqual(sum(state.stacks), 600)


class FixedLimitBadaceyTestCase(TestCase):
    def test_create_state(self) -> None:
        state = FixedLimitBadacey.create_state(
            tuple(Automation),
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        self.assertEqual(state.hand_types, (BadugiHand, RegularLowHand))
        self.assertEqual(len(state.streets), 4)
        self.assertEqual(list(map(len, state.hole_cards)), [5] * 3)

        _play_automatically(state)

        self.assertEqual(sum(state.stacks), 600)


class NoLimitFiveCardSingleDrawTestCase(TestCase):
    def test_create_state(self) -> None:
        state = NoLimitFiveCardSingleDraw.create_state(
            tuple(Automation),
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        self.assertEqual(state.betting_structure, BettingStructure.NO_LIMIT)
        self.assertEqual(state.hand_types, (StandardHighHand,))
        self.assertEqual(len(state.streets), 2)
        self.assertEqual(list(map(len, state.hole_cards)), [5] * 3)

        _play_automatically(state)

        self.assertEqual(sum(state.stacks), 600)


if __name__ == '__main__':
    main()  # pragma: no cover
