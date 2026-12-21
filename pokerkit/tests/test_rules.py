""":mod:`pokerkit.tests.test_rules` implements unit tests for the
various rules of poker.
"""

from copy import deepcopy
from unittest import main, TestCase

from pokerkit.games import (
    FixedLimitAceToFiveLowballTripleDraw,
    FixedLimitBadacey,
    FixedLimitBadugi,
    FixedLimitDeuceToSevenLowballTripleDraw,
    FixedLimitOmahaHoldemHighLowSplitEightOrBetter,
    FixedLimitRazz,
    FixedLimitSevenCardStud,
    FixedLimitSevenCardStudHighLowSplitEightOrBetter,
    FixedLimitSevenCardStudHighLowSplitRegular,
    FixedLimitTexasHoldem,
    HeadsUpFixedLimitTexasHoldem,
    NoLimitDeuceToSevenLowballSingleDraw,
    NoLimitFiveCardSingleDraw,
    NoLimitTexasHoldem,
    PotLimitBigOHoldemHighLowSplitEightOrBetter,
    PotLimitOmahaHoldem,
)
from pokerkit.hands import (
    BadugiHand,
    EightOrBetterLowHand,
    OmahaEightOrBetterLowHand,
    OmahaHoldemHand,
    RegularLowHand,
    ShortDeckHoldemHand,
    StandardBadugiHand,
    StandardHighHand,
    StandardLowHand,
)
from pokerkit.lookups import Label
from pokerkit.state import (
    Automation,
    BettingStructure,
    CardBurning,
    ChipsPushing,
    Mode,
    Opening,
    Pot,
    State,
    Street,
)
from pokerkit.utilities import Card, Deck, Rank

_AUTOMATIONS: tuple[Automation, ...] = tuple(Automation)
_MANUAL_DEALING_AUTOMATIONS = (
    Automation.ANTE_POSTING,
    Automation.BET_COLLECTION,
    Automation.BLIND_OR_STRADDLE_POSTING,
    Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
    Automation.HAND_KILLING,
    Automation.CHIPS_PUSHING,
    Automation.CHIPS_PULLING,
)
_MANUAL_SHOWDOWN_AUTOMATIONS = (
    Automation.ANTE_POSTING,
    Automation.BET_COLLECTION,
    Automation.BLIND_OR_STRADDLE_POSTING,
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


def _burn_and_deal_board(state: State, cards: str) -> None:
    state.burn_card('??')
    state.deal_board(cards)


def _burn_and_deal_holes(state: State, *cards: str) -> None:
    state.burn_card('??')

    for card in cards:
        state.deal_hole(card)


def _stand_pat_and_burn(state: State) -> None:
    while state.can_stand_pat_or_discard():
        state.stand_pat_or_discard()

    state.burn_card('??')


def _get_pushed_amounts(state: State) -> list[tuple[int, ...]]:
    amounts = []

    for operation in state.operations:
        if isinstance(operation, ChipsPushing):
            amounts.append(operation.amounts)

    return amounts


def _divmod_in_25s(dividend: int, divisor: int) -> tuple[int, int]:
    quotient = dividend // divisor // 25 * 25

    return quotient, dividend - quotient * divisor


class WSOPTournamentRulesTestCase(TestCase):
    def test_2024_39_a(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (200, 300, 100, 1000),
            4,
        )

        state.deal_hole('AsAh')
        state.deal_hole('3c4d')
        state.deal_hole('9c9d')
        state.deal_hole('QsQh')

        state.complete_bet_or_raise_to(100)
        state.complete_bet_or_raise_to(1000)
        state.check_or_call()
        state.check_or_call()

        pots = tuple(state.pots)

        self.assertEqual(
            pots,
            (
                Pot(0, 400, (0, 1, 2, 3)),
                Pot(0, 300, (0, 1, 3)),
                Pot(0, 200, (1, 3)),
            ),
        )

        for player_index, pot_index in ((2, 0), (0, 1), (1, 2)):
            pot_indices = [
                i for i, pot in enumerate(pots)
                if player_index in pot.player_indices
            ]

            self.assertEqual(max(pot_indices), pot_index)

        _burn_and_deal_board(state, '2c7d9h')
        _burn_and_deal_board(state, 'Js')
        _burn_and_deal_board(state, 'Kc')

        self.assertEqual(
            _get_pushed_amounts(state),
            [(0, 0, 400, 0), (300, 0, 0, 0), (0, 0, 0, 200)],
        )
        self.assertEqual(state.stacks, [300, 0, 400, 900])

    def test_2024_69(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('Ah2c')
        state.deal_hole('KsKd')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'KhQh7h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '9s')

        self.assertEqual(
            state.get_hand(0, 0, 0),
            StandardHighHand('AhKhQh7h3h'),
        )
        self.assertEqual(
            state.get_hand(1, 0, 0),
            StandardHighHand('KsKdKhQh9s'),
        )

        _check_or_call_street(state)

        self.assertEqual(state.stacks, [202, 198])

    def test_2024_70(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (200, 300, 500),
            3,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.deal_hole('QsQh')
        state.complete_bet_or_raise_to(300)
        state.check_or_call()

        self.assertEqual(state.hole_card_statuses, [[False, False]] * 3)

        state.check_or_call()

        self.assertTrue(state.all_in_status)
        self.assertEqual(state.hole_card_statuses, [[True, True]] * 3)
        self.assertEqual(state.board_cards, [])

        state = NoLimitTexasHoldem.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.complete_bet_or_raise_to(200)
        state.check_or_call()

        self.assertTrue(state.all_in_status)

        for _ in range(2):
            self.assertFalse(state.can_show_or_muck_hole_cards(False))
            self.assertTrue(state.can_show_or_muck_hole_cards(True))

            state.show_or_muck_hole_cards()

        self.assertEqual(state.hole_card_statuses, [[True, True]] * 2)

    def test_2024_71(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.deal_hole('QsQh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c7d9h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Js')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3c')
        _check_or_call_street(state)
        state.show_or_muck_hole_cards(True)
        state.show_or_muck_hole_cards(True)
        state.show_or_muck_hole_cards(True)

        self.assertEqual(tuple(state.hand_killing_indices), (1, 2))
        self.assertFalse(state.can_kill_hand(0))
        self.assertTrue(state.can_kill_hand(1))
        self.assertTrue(state.can_kill_hand(2))

        state.kill_hand(1)
        state.kill_hand(2)

        self.assertEqual(state.stacks, [204, 198, 198])

    def test_2024_72(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.deal_hole('QsQh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c7d9h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Js')
        state.check_or_call()
        state.check_or_call()
        state.complete_bet_or_raise_to(10)
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3c')

        bet_state = deepcopy(state)

        bet_state.check_or_call()
        bet_state.complete_bet_or_raise_to(20)
        _check_or_call_street(bet_state)

        self.assertEqual(tuple(bet_state.showdown_indices), (1, 2, 0))

        raise_state = deepcopy(state)

        raise_state.check_or_call()
        raise_state.complete_bet_or_raise_to(20)
        raise_state.complete_bet_or_raise_to(40)
        _check_or_call_street(raise_state)

        self.assertEqual(tuple(raise_state.showdown_indices), (2, 0, 1))

        _check_or_call_street(state)

        self.assertEqual(tuple(state.showdown_indices), (0, 1, 2))

        state = NoLimitTexasHoldem.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c7d9h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Js')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3c')
        _check_or_call_street(state)

        self.assertEqual(tuple(state.showdown_indices), (0, 1))

        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('2c3c4h')
        state.deal_hole('5s6s7d')
        state.deal_hole('KcKd8s')
        state.post_bring_in()
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Jh', 'Qd', 'Ac')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '9h', 'Td', '2s')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '3h', '4d', '5c')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '6c', '8c', '9c')
        _check_or_call_street(state)

        self.assertEqual(tuple(state.showdown_indices), (2, 0, 1))

        state = FixedLimitRazz.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('2c3cKs')
        state.deal_hole('9s9h6s')
        state.deal_hole('7c8cKh')
        state.post_bring_in()
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Qd', '5d', '9d')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Jc', '4c', '8h')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Tc', '3d', '7h')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Ac', 'Ad', 'Ah')
        _check_or_call_street(state)

        self.assertEqual(tuple(state.showdown_indices), (1, 2, 0))

        state = NoLimitTexasHoldem.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c7d9h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Js')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3c')
        state.complete_bet_or_raise_to(10)
        state.check_or_call()
        state.show_or_muck_hole_cards(False)
        state.show_or_muck_hole_cards(True)

        self.assertEqual(state.stacks, [188, 212])

        state = NoLimitTexasHoldem.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.deal_hole('QsQh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c7d9h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Js')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3c')
        _check_or_call_street(state)
        state.show_or_muck_hole_cards(False)
        state.show_or_muck_hole_cards(False)

        self.assertTrue(state.can_show_or_muck_hole_cards(False))

        state.show_or_muck_hole_cards(False)

        self.assertEqual(state.statuses, [False, False, True])
        self.assertEqual(state.hole_card_statuses[2], [False, False])
        self.assertEqual(state.stacks, [198, 198, 204])

    def test_2024_73(self) -> None:

        def play(state: State) -> list[int]:
            state.deal_hole('5h6h')
            state.deal_hole('2c2d')
            state.deal_hole('Th3c')
            state.deal_hole('Td4c')
            state.check_or_call()
            state.check_or_call()
            state.fold()
            state.check_or_call()
            _burn_and_deal_board(state, 'AsKsQd')
            _check_or_call_street(state)
            _burn_and_deal_board(state, 'Jc')
            _check_or_call_street(state)
            _burn_and_deal_board(state, '2h')
            _check_or_call_street(state)

            return state.stacks

        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            4,
        )

        self.assertEqual(play(state), [199, 198, 202, 201])

        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (25, 50),
            50,
            5000,
            4,
            divmod=_divmod_in_25s,
        )

        self.assertEqual(play(state), [4975, 4950, 5050, 5025])

        state = FixedLimitOmahaHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        state.deal_hole('JcJdTcTd')
        state.deal_hole('KdQsJhTh')
        state.deal_hole('As3h4c4d')
        state.check_or_call()
        state.fold()
        state.check_or_call()
        _burn_and_deal_board(state, '2c5d8h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Kc')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Ks')
        _check_or_call_street(state)

        self.assertEqual(_get_pushed_amounts(state), [(0, 3, 0), (0, 0, 2)])
        self.assertEqual(state.stacks, [199, 201, 200])

        state = FixedLimitOmahaHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        state.deal_hole('KcQhJcTs')
        state.deal_hole('Ac4sQdQc')
        state.deal_hole('Ad4hJdJs')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c3d7h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Ks')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Kd')
        _check_or_call_street(state)

        self.assertEqual(_get_pushed_amounts(state), [(3, 0, 0), (0, 2, 1)])
        self.assertEqual(state.stacks, [201, 200, 199])

        state = FixedLimitOmahaHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            1000,
            3,
        )

        state.deal_hole('As2sKcQd')
        state.deal_hole('Ah2hKdQc')
        state.deal_hole('JcJdTcTd')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3c4d5h')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.fold()
        _burn_and_deal_board(state, '9s')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Ts')
        _check_or_call_street(state)

        self.assertEqual(
            _get_pushed_amounts(state),
            [(3, 2, 0), (2, 3, 0)],
        )
        self.assertEqual(state.stacks, [1001, 1001, 998])

        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('5c6d7h')
        state.deal_hole('5s6s7d')
        state.deal_hole('KcKd2s')
        state.post_bring_in()
        state.complete_bet_or_raise_to(10)
        state.check_or_call()
        state.fold()
        _burn_and_deal_holes(state, '8c', '8d')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '9h', '9s')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '2d', '2h')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '3c', '3d')
        _check_or_call_street(state)

        self.assertEqual(state.stacks, [1001, 1002, 997])

        state = FixedLimitRazz.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('Ah2c6h')
        state.deal_hole('As2d6s')
        state.deal_hole('JcJdKs')
        state.post_bring_in()
        state.complete_bet_or_raise_to(10)
        state.check_or_call()
        state.fold()
        _burn_and_deal_holes(state, '4d', '4h')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '3c', '3d')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Kc', 'Kd')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Qc', 'Qd')
        _check_or_call_street(state)

        self.assertEqual(state.stacks, [1001, 1002, 997])

        state = FixedLimitSevenCardStudHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            4,
        )

        state.deal_hole('Ac2c3h')
        state.deal_hole('Ad2d3s')
        state.deal_hole('JsJhJd')
        state.deal_hole('TcTdKh')
        state.post_bring_in()
        state.check_or_call()
        state.check_or_call()
        state.fold()
        _burn_and_deal_holes(state, '4d', '4h', '9c')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '6h', '6s', '9d')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Kc', 'Qc', '8s')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Kd', 'Qh', '2h')
        _check_or_call_street(state)

        self.assertEqual(
            _get_pushed_amounts(state),
            [(0, 0, 5, 0), (2, 3, 0, 0)],
        )
        self.assertEqual(state.stacks, [999, 1000, 1002, 999])

    def test_2024_74(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (51, 200, 200),
            3,
        )

        state.deal_hole('Th3c')
        state.deal_hole('Td4c')
        state.deal_hole('9c9d')
        state.complete_bet_or_raise_to(100)
        state.check_or_call()
        state.check_or_call()

        self.assertEqual(
            tuple(state.pots),
            (Pot(0, 153, (0, 1, 2)), Pot(0, 98, (1, 2))),
        )

        _burn_and_deal_board(state, 'AsKsQd')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Jc')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2h')
        _check_or_call_street(state)

        self.assertEqual(
            _get_pushed_amounts(state),
            [(77, 76, 0), (0, 98, 0)],
        )
        self.assertEqual(state.stacks, [77, 274, 100])

    def test_2024_74_high_low(self) -> None:
        state = FixedLimitOmahaHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            (20, 3, 4, 4, 4),
            5,
        )

        state.deal_hole('JsQsJcKc')
        state.deal_hole('2s3sAcTc')
        state.deal_hole('7sQcKd6h')
        state.deal_hole('5s5cAh4h')
        state.deal_hole('6cKs2d9d')
        state.complete_bet_or_raise_to(4)
        state.check_or_call()
        state.check_or_call()
        state.fold()
        state.check_or_call()

        self.assertEqual(
            tuple(state.pots),
            (Pot(0, 13, (1, 2, 3, 4)), Pot(0, 3, (2, 3, 4))),
        )

        _burn_and_deal_board(state, 'AdKh2h')
        _burn_and_deal_board(state, '7d')
        _burn_and_deal_board(state, '3d')

        # The flush wins both odd chips, one from each pot.
        self.assertEqual(
            _get_pushed_amounts(state),
            [
                (0, 0, 0, 0, 7),
                (0, 0, 0, 6, 0),
                (0, 0, 0, 0, 2),
                (0, 0, 0, 1, 0),
            ],
        )
        self.assertEqual(state.stacks, [19, 0, 0, 7, 9])

    def test_2024_75(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_SHOWDOWN_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('2c3d')
        state.deal_hole('4c5d')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'AsKsQs')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Js')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Ts')
        _check_or_call_street(state)

        self.assertFalse(state.can_show_or_muck_hole_cards('2c'))
        self.assertTrue(state.can_show_or_muck_hole_cards(True))

        state.show_or_muck_hole_cards(True)

        self.assertFalse(state.can_show_or_muck_hole_cards('4c'))
        self.assertTrue(state.can_show_or_muck_hole_cards(True))

        state.show_or_muck_hole_cards(True)

        self.assertEqual(state.stacks, [200, 200])

    def test_2024_81(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.deal_hole('QsQh')
        state.complete_bet_or_raise_to(6)
        state.fold()
        state.fold()

        self.assertFalse(state.status)
        self.assertFalse(state.can_burn_card('??'))
        self.assertFalse(state.can_deal_board('2c7d9h'))
        self.assertEqual(state.board_cards, [])

        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c7d9h')
        state.complete_bet_or_raise_to(2)
        state.fold()

        self.assertFalse(state.status)
        self.assertFalse(state.can_burn_card('??'))
        self.assertFalse(state.can_deal_board('Js'))
        self.assertEqual(len(state.board_cards), 3)

    def test_2024_84(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.check_or_call()
        state.check_or_call()

        self.assertEqual(state.actor_index, 1)
        self.assertEqual(state.checking_or_calling_amount, 0)

        with self.assertWarns(UserWarning):
            self.assertTrue(state.can_fold())

        with self.assertWarns(UserWarning):
            state.fold()

        self.assertFalse(state.statuses[1])
        self.assertEqual(state.hole_cards[1], [])

    def test_2024_84_short_all_in(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2, 4),
            2,
            (1, 200, 200),
            3,
        )

        state.fold()

        with self.assertWarns(UserWarning):
            state.fold()

        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [3, 198, 198])

    def test_2024_87(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        self.assertEqual(state.bets, [2, 1])

        hole_dealee_indices = []

        for card in ('Ac', 'Kc', 'Ad', 'Kd'):
            hole_dealee_indices.append(state.hole_dealee_index)
            state.deal_hole(card)

        self.assertEqual(hole_dealee_indices, [0, 1, 0, 1])
        self.assertEqual(state.actor_index, 1)

        state.check_or_call()
        state.check_or_call()

        for cards in ('2c3d4h', '5s', '6s'):
            _burn_and_deal_board(state, cards)

            self.assertEqual(state.actor_index, 0)

            state.check_or_call()

            self.assertEqual(state.actor_index, 1)

            state.check_or_call()

    def test_2024_88_d_2(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('AsAh')

        with self.assertWarns(UserWarning):
            state.deal_hole('AsKd')

    def test_2024_89(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        _check_or_call_street(state)

        self.assertFalse(state.can_deal_board('2c3d4h'))

        state.burn_card('??')

        self.assertFalse(state.can_deal_board('2c3d4h5s'))
        self.assertTrue(state.can_deal_board('2c3d4h'))

        state.deal_board('2c3d4h')

        self.assertEqual(
            list(state.get_board_cards(0)),
            list(Card.parse('2c3d4h')),
        )
        self.assertEqual(state.actor_index, 0)

    def test_2024_90_b_1(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (100, 200),
            200,
            10000,
            3,
        )

        _check_or_call_street(state)

        self.assertEqual(state.check_or_call().amount, 0)
        self.assertFalse(state.can_complete_bet_or_raise_to(199))
        self.assertEqual(state.complete_bet_or_raise_to().amount, 200)

    def test_2024_90_e_1(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (100, 200),
            200,
            10000,
            5,
        )

        _check_or_call_street(state)

        self.assertFalse(state.can_complete_bet_or_raise_to(100))

        state.complete_bet_or_raise_to(600)

        self.assertFalse(state.can_complete_bet_or_raise_to(1000))
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            1200,
        )

        state = FixedLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (100, 200),
            200,
            400,
            10000,
            3,
        )

        _check_or_call_street(state)

        self.assertFalse(state.can_complete_bet_or_raise_to(100))

        state.complete_bet_or_raise_to(200)

        self.assertFalse(state.can_complete_bet_or_raise_to(300))
        self.assertTrue(state.can_complete_bet_or_raise_to(400))

    def test_2024_90_e_2(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (100, 200),
            200,
            10000,
            3,
        )

        _check_or_call_street(state)

        self.assertFalse(state.can_complete_bet_or_raise_to(700))
        self.assertTrue(state.can_complete_bet_or_raise_to(600))

    def test_2024_90_f(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.deal_hole('QsQh')

        for _ in range(3):
            self.assertFalse(state.can_burn_card('??'))
            self.assertFalse(state.can_deal_board('2c7d9h'))

            state.check_or_call()

        _burn_and_deal_board(state, '2c7d9h')
        state.complete_bet_or_raise_to(2)
        state.check_or_call()

        self.assertFalse(state.can_burn_card('??'))
        self.assertFalse(state.can_deal_board('Js'))

        state.check_or_call()

        self.assertTrue(state.can_burn_card('??'))

        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            2,
        )

        state.deal_hole('AsKs2c')
        state.deal_hole('AhKh3c')
        state.post_bring_in()

        self.assertFalse(state.can_burn_card('??'))
        self.assertFalse(state.can_deal_hole('Qs'))

        state.check_or_call()

        self.assertTrue(state.can_burn_card('??'))

    def test_2024_91(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.complete_bet_or_raise_to(6)
        state.check_or_call()
        state.complete_bet_or_raise_to(20)
        state.fold()
        state.fold()

        self.assertEqual(state.stacks, [194, 212, 194])

    def test_2024_95(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (100, 200),
            200,
            10000,
            3,
        )

        _check_or_call_street(state)
        state.complete_bet_or_raise_to(1000)

        self.assertFalse(state.can_complete_bet_or_raise_to(1600))
        self.assertFalse(state.can_complete_bet_or_raise_to(1400))
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            2000,
        )
        self.assertEqual(state.checking_or_calling_amount, 1000)

    def test_2024_96(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (100, 200),
            200,
            (650, 20000, 20000),
            3,
        )

        state.complete_bet_or_raise_to(600)
        state.complete_bet_or_raise_to(650)
        state.check_or_call()

        self.assertFalse(state.can_complete_bet_or_raise_to())

        state = PotLimitOmahaHoldem.create_state(
            tuple(Automation),
            True,
            0,
            [5, 10],
            10,
            (400, 400, 1000, 400, 100),
            5,
        )

        state.complete_bet_or_raise_to(30)
        state.complete_bet_or_raise_to(90)
        state.complete_bet_or_raise_to(100)
        state.fold()
        state.fold()

        self.assertTrue(state.can_complete_bet_or_raise_to(200))

    def test_2024_96_a(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            1,
            0,
            1,
            (20001, 20001, 20001, 1301, 1701),
            5,
        )

        state.complete_bet_or_raise_to(500)
        state.complete_bet_or_raise_to(1000)
        state.check_or_call()
        state.complete_bet_or_raise_to(1300)
        state.complete_bet_or_raise_to(1700)

        hypothetical_state = deepcopy(state)

        hypothetical_state.check_or_call()

        self.assertTrue(hypothetical_state.can_complete_bet_or_raise_to())
        self.assertEqual(
            hypothetical_state.min_completion_betting_or_raising_to_amount,
            2200,
        )
        self.assertEqual(
            hypothetical_state.max_completion_betting_or_raising_to_amount,
            20000,
        )

        hypothetical_state.check_or_call()

        self.assertTrue(hypothetical_state.can_complete_bet_or_raise_to())
        self.assertEqual(
            hypothetical_state.min_completion_betting_or_raising_to_amount,
            2200,
        )
        self.assertEqual(
            hypothetical_state.max_completion_betting_or_raising_to_amount,
            20000,
        )

        hypothetical_state = deepcopy(state)

        hypothetical_state.fold()

        self.assertTrue(hypothetical_state.can_complete_bet_or_raise_to())
        self.assertEqual(
            hypothetical_state.min_completion_betting_or_raising_to_amount,
            2200,
        )
        self.assertEqual(
            hypothetical_state.max_completion_betting_or_raising_to_amount,
            20000,
        )

        hypothetical_state.check_or_call()

        self.assertTrue(hypothetical_state.can_complete_bet_or_raise_to())
        self.assertEqual(
            hypothetical_state.min_completion_betting_or_raising_to_amount,
            2200,
        )
        self.assertEqual(
            hypothetical_state.max_completion_betting_or_raising_to_amount,
            20000,
        )

        state = FixedLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (50, 100),
            100,
            200,
            (1000, 250, 1000, 1000),
            4,
        )

        _check_or_call_street(state)
        state.complete_bet_or_raise_to(100)
        state.complete_bet_or_raise_to(150)
        state.check_or_call()
        state.check_or_call()

        self.assertEqual(state.actor_index, 0)
        self.assertTrue(state.can_complete_bet_or_raise_to())

        state = FixedLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (50, 100),
            100,
            200,
            (1000, 249, 1000, 1000),
            4,
        )

        _check_or_call_street(state)
        state.complete_bet_or_raise_to(100)
        state.complete_bet_or_raise_to(149)
        state.check_or_call()
        state.check_or_call()

        self.assertEqual(state.actor_index, 0)
        self.assertFalse(state.can_complete_bet_or_raise_to())

    def test_2024_100_a(self) -> None:
        states = (
            NoLimitTexasHoldem.create_state(
                _AUTOMATIONS,
                True,
                0,
                (1, 2),
                2,
                10000,
                2,
            ),
            PotLimitOmahaHoldem.create_state(
                _AUTOMATIONS,
                True,
                0,
                (1, 2),
                2,
                10000,
                2,
            ),
        )

        for state in states:
            for _ in range(10):
                state.complete_bet_or_raise_to()

            self.assertTrue(state.can_complete_bet_or_raise_to())

    def test_2024_100_b(self) -> None:
        state = FixedLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            1000,
            3,
        )

        state.fold()

        for amount in (4, 6, 8, 10):
            self.assertTrue(state.can_complete_bet_or_raise_to(amount))

            state.complete_bet_or_raise_to(amount)

        self.assertFalse(state.can_complete_bet_or_raise_to())

        state = FixedLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            1000,
            3,
        )

        _check_or_call_street(state)

        for amount in (2, 4, 6, 8, 10):
            self.assertTrue(state.can_complete_bet_or_raise_to(amount))

            state.complete_bet_or_raise_to(amount)

        self.assertFalse(state.can_complete_bet_or_raise_to())

        state = HeadsUpFixedLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            1000,
            2,
        )

        for _ in range(10):
            state.complete_bet_or_raise_to()

        self.assertTrue(state.can_complete_bet_or_raise_to())

    def test_2024_101(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            1000,
            4,
        )

        self.assertEqual(state.total_pot_amount, 3)

        state.complete_bet_or_raise_to(7)

        self.assertEqual(state.total_pot_amount, 10)

        _check_or_call_street(state)

        self.assertEqual(state.total_pot_amount, 28)

    def test_2024_108(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (300, 150, 300),
            3,
        )

        state.deal_hole('AsAh')
        state.deal_hole('KsKh')
        state.deal_hole('QsQh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c7d9h')
        state.complete_bet_or_raise_to(200)
        state.check_or_call()
        state.fold()

        self.assertFalse(state.statuses[2])
        self.assertEqual(state.hole_cards[2], [])
        self.assertEqual(state.stacks, [150, 0, 298])
        self.assertEqual(state.total_pot_amount, 302)

    def test_2024_viii_limit_a(self) -> None:
        state = FixedLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        for amount in (4, 2, 4, 4):
            self.assertEqual(
                state.min_completion_betting_or_raising_to_amount,
                amount,
            )
            self.assertEqual(
                state.max_completion_betting_or_raising_to_amount,
                amount,
            )

            _check_or_call_street(state)

    def test_2024_viii_limit_b(self) -> None:
        state = FixedLimitDeuceToSevenLowballTripleDraw.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        while state.can_deal_hole():
            state.deal_hole()

        _check_or_call_street(state)
        _stand_pat_and_burn(state)

        for amount in (2, 4, 6, 8, 10):
            self.assertTrue(state.can_complete_bet_or_raise_to(amount))

            state.complete_bet_or_raise_to(amount)

        self.assertFalse(state.can_complete_bet_or_raise_to())

        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('AsKs2c')
        state.deal_hole('AhKh3c')
        state.deal_hole('AdKd4c')
        state.post_bring_in()
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Qs', 'Qh', 'Qd')

        for amount in (10, 20, 30, 40, 50):
            self.assertTrue(state.can_complete_bet_or_raise_to(amount))

            state.complete_bet_or_raise_to(amount)

        self.assertFalse(state.can_complete_bet_or_raise_to())

    def test_2024_viii_no_limit_a(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (200, 300, 400),
            3,
        )

        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            400,
        )

        _check_or_call_street(state)

        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            198,
        )

    def test_2024_viii_no_limit_b(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        _check_or_call_street(state)

        self.assertEqual(state.min_completion_betting_or_raising_to_amount, 2)
        self.assertFalse(state.can_complete_bet_or_raise_to(1))

    def test_2024_viii_pot_limit_a(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (25, 50),
            50,
            10000,
            6,
        )

        _check_or_call_street(state)

        self.assertEqual(state.total_pot_amount, 300)
        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            300,
        )

    def test_2024_viii_pot_limit_b(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (25, 50),
            50,
            10000,
            6,
        )

        _check_or_call_street(state)

        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            50,
        )
        self.assertFalse(state.can_complete_bet_or_raise_to(49))

    def test_2024_viii_pot_limit_c(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            1000,
            4,
        )

        self.assertEqual(state.pot_completion_betting_or_raising_to_amount, 7)

        state.complete_bet_or_raise_to(7)

        self.assertEqual(
            state.pot_completion_betting_or_raising_to_amount,
            24,
        )

        _check_or_call_street(state)

        self.assertEqual(state.total_pot_amount, 28)
        self.assertEqual(
            state.pot_completion_betting_or_raising_to_amount,
            28,
        )

    def test_2024_viii_pot_limit_d(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (25, 50),
            50,
            10000,
            6,
        )

        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            100,
        )
        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            175,
        )

    def test_2024_ix_flop_games_a(self) -> None:
        for player_count in range(2, 11):
            state = NoLimitTexasHoldem.create_state(
                _AUTOMATIONS,
                True,
                0,
                (1, 2),
                2,
                200,
                player_count,
            )

            self.assertEqual(
                list(map(len, state.hole_cards)),
                [2] * player_count,
            )

            while state.status:
                state.check_or_call()

            self.assertEqual(sum(state.stacks), 200 * player_count)

    def test_2024_ix_flop_games_b(self) -> None:
        for player_count in range(2, 11):
            state = NoLimitTexasHoldem.create_state(
                _MANUAL_DEALING_AUTOMATIONS,
                True,
                0,
                (1, 2),
                2,
                200,
                player_count,
            )
            hole_dealee_indices = []

            while state.can_deal_hole():
                hole_dealee_indices.append(state.hole_dealee_index)
                state.deal_hole()

            self.assertEqual(
                hole_dealee_indices,
                list(range(player_count)) * 2,
            )

    def test_2024_ix_flop_games_1(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        self.assertEqual(
            [street.hole_dealing_statuses for street in state.streets],
            [(False, False), (), (), ()],
        )
        self.assertEqual(
            [street.board_dealing_count for street in state.streets],
            [0, 3, 1, 1],
        )

        state.deal_hole('Ts2c')
        state.deal_hole('3c4d')
        state.deal_hole('9c9h')
        _check_or_call_street(state)

        for cards in ('AsKsQs', 'Js'):
            self.assertFalse(state.can_deal_board(cards))

            _burn_and_deal_board(state, cards)
            _check_or_call_street(state)

        self.assertFalse(state.can_deal_board('9d'))

        _burn_and_deal_board(state, '9d')

        self.assertEqual(
            sum(
                isinstance(operation, CardBurning)
                for operation in state.operations
            ),
            3,
        )
        self.assertEqual(
            state.get_hand(0, 0, 0),
            StandardHighHand('AsKsQsJsTs'),
        )
        self.assertEqual(
            state.get_hand(1, 0, 0),
            StandardHighHand('AsKsQsJs9d'),
        )
        self.assertEqual(
            state.get_hand(2, 0, 0),
            StandardHighHand('9c9h9dAsKs'),
        )

        _check_or_call_street(state)

        self.assertEqual(state.stacks, [204, 198, 198])

    def test_2024_ix_flop_games_2(self) -> None:
        self.assertEqual(len(Deck.SHORT_DECK_HOLDEM), 36)
        self.assertTrue(
            {Rank.DEUCE, Rank.TREY, Rank.FOUR, Rank.FIVE}.isdisjoint(
                Card.get_ranks(Deck.SHORT_DECK_HOLDEM),
            ),
        )

        hands = [
            ShortDeckHoldemHand('AsKdQh9c7s'),
            ShortDeckHoldemHand('AsAdKhQc9s'),
            ShortDeckHoldemHand('AsAdKhKc9s'),
            ShortDeckHoldemHand('AsAdAhKc9s'),
            ShortDeckHoldemHand('9s8d7h6cAs'),
            ShortDeckHoldemHand('Ts9d8h7c6s'),
            ShortDeckHoldemHand('AsAdAhKcKs'),
            ShortDeckHoldemHand('6s7s8sTsQs'),
            ShortDeckHoldemHand('AsAdAhAcKs'),
            ShortDeckHoldemHand('6s7s8s9sTs'),
            ShortDeckHoldemHand('AsKsQsJsTs'),
        ]

        self.assertEqual(sorted(hands), hands)
        self.assertEqual(
            [hand.entry.label for hand in hands],
            [
                Label.HIGH_CARD,
                Label.ONE_PAIR,
                Label.TWO_PAIR,
                Label.THREE_OF_A_KIND,
                Label.STRAIGHT,
                Label.STRAIGHT,
                Label.FULL_HOUSE,
                Label.FLUSH,
                Label.FOUR_OF_A_KIND,
                Label.STRAIGHT_FLUSH,
                Label.STRAIGHT_FLUSH,
            ],
        )

        streets = (
            Street(False, (False,) * 2, 0, False, Opening.POSITION, 400, None),
            Street(True, (), 3, False, Opening.POSITION, 200, None),
            Street(True, (), 1, False, Opening.POSITION, 200, None),
            Street(True, (), 1, False, Opening.POSITION, 200, None),
        )
        state = State(
            _AUTOMATIONS,
            Deck.SHORT_DECK_HOLDEM,
            (ShortDeckHoldemHand,),
            streets,
            BettingStructure.NO_LIMIT,
            True,
            200,
            {-1: 200},
            0,
            100000,
            6,
        )

        self.assertEqual(state.payoffs, [-200] * 5 + [-400])
        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.checking_or_calling_amount, 200)
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            600,
        )

        _check_or_call_street(state)

        self.assertEqual(state.total_pot_amount, 2400)
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            200,
        )

    def test_2024_ix_flop_games_3(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('QhJsTs9s')
        state.deal_hole('KcKd8c8d')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'AhKh7h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3c')

        self.assertEqual(
            state.get_hand(0, 0, 0),
            OmahaHoldemHand('AhKhQhJs7h'),
        )
        self.assertEqual(
            state.get_hand(1, 0, 0),
            OmahaHoldemHand('KcKdKhAh7h'),
        )

        _check_or_call_street(state)

        self.assertEqual(state.stacks, [198, 202])

    def test_2024_ix_flop_games_4(self) -> None:
        self.assertRaises(ValueError, EightOrBetterLowHand, '9c7d4h3sAs')
        self.assertEqual(
            EightOrBetterLowHand('5h4h3h2hAh'),
            EightOrBetterLowHand('5c4d3h2sAs'),
        )
        self.assertGreater(
            EightOrBetterLowHand('5c4d3h2sAs'),
            EightOrBetterLowHand('6c4d3h2sAs'),
        )

        state = FixedLimitOmahaHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            2,
        )

        state.deal_hole('As2sKcKd')
        state.deal_hole('QcQdJcJd')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '3h4h8c')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Kh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '9s')

        self.assertEqual(
            state.get_hand(0, 0, 0),
            OmahaHoldemHand('KcKdKh9s8c'),
        )
        self.assertEqual(
            state.get_hand(0, 0, 1),
            OmahaEightOrBetterLowHand('8c4h3h2sAs'),
        )
        self.assertIsNone(state.get_hand(1, 0, 1))

        _check_or_call_street(state)

        self.assertEqual(state.stacks, [202, 198])

        state = FixedLimitOmahaHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        state.deal_hole('AsTs9d9h')
        state.deal_hole('Ac2d3h4s')
        state.deal_hole('7c7d6h6s')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'KsQdJh')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '8c')
        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c')
        _check_or_call_street(state)

        self.assertEqual(_get_pushed_amounts(state), [(6, 0, 0)])
        self.assertEqual(state.stacks, [204, 198, 198])

    def test_2024_ix_flop_games_5(self) -> None:
        state = PotLimitBigOHoldemHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.deal_hole('AhAs4c5c7d')
        state.deal_hole('KcKhQcQh9s')
        state.deal_hole('JcJdTcTh9c')

        self.assertEqual(list(map(len, state.hole_cards)), [5, 5, 5])

        _check_or_call_street(state)
        _burn_and_deal_board(state, '2c3d8h')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Ks')
        _check_or_call_street(state)
        _burn_and_deal_board(state, 'Kd')

        self.assertEqual(
            state.get_hand(0, 0, 0),
            OmahaHoldemHand('AhAsKsKd8h'),
        )
        self.assertEqual(
            state.get_hand(0, 0, 1),
            OmahaEightOrBetterLowHand('8h4c3d2cAh'),
        )
        self.assertEqual(
            state.get_hand(1, 0, 0),
            OmahaHoldemHand('KcKhKsKd8h'),
        )

        _check_or_call_street(state)

        self.assertEqual(state.stacks, [201, 201, 198])

    def test_2024_ix_seven_card_games(self) -> None:
        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            2,
        )

        self.assertEqual(len(state.streets), 5)

        state.deal_hole('AsKs2c')
        state.deal_hole('AhKh3c')
        state.post_bring_in()

        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            10,
        )

        state.check_or_call()

        for cards, amount in (
                (('Qs', 'Qh'), 10),
                (('Js', 'Jh'), 20),
                (('Ts', 'Th'), 20),
                (('9s', '9h'), 20),
        ):
            _burn_and_deal_holes(state, *cards)

            self.assertEqual(
                state.min_completion_betting_or_raising_to_amount,
                amount,
            )
            self.assertEqual(
                state.max_completion_betting_or_raising_to_amount,
                amount,
            )

            if len(state.hole_cards[0]) == 7:
                self.assertEqual(
                    state.hole_card_statuses,
                    [[False, False, True, True, True, True, False]] * 2,
                )

            _check_or_call_street(state)

        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            100,
            400,
            800,
            100000,
            3,
        )

        state.deal_hole('AsKs2c')
        state.deal_hole('AhKh3c')
        state.deal_hole('AdKd4c')
        state.post_bring_in()

        for amount in (400, 800, 1200, 1600, 2000):
            self.assertTrue(state.can_complete_bet_or_raise_to(amount))

            state.complete_bet_or_raise_to(amount)

        self.assertFalse(state.can_complete_bet_or_raise_to())

    def test_2024_ix_seven_card_games_1(self) -> None:
        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('KsQs2d')
        state.deal_hole('Jd9c2c')
        state.deal_hole('7c8dAh')

        self.assertEqual(state.actor_index, 1)
        self.assertTrue(state.can_post_bring_in())
        self.assertTrue(state.can_complete_bet_or_raise_to(10))
        self.assertFalse(state.can_fold())
        self.assertFalse(state.can_check_or_call())

        state.post_bring_in()
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Qh', '2h', '3s')

        self.assertEqual(state.actor_index, 1)
        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            10,
        )

        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('5c6d7h')
        state.deal_hole('5s6s7d')
        state.deal_hole('KcKd2s')
        state.post_bring_in()
        state.complete_bet_or_raise_to(10)
        state.check_or_call()
        state.fold()
        _burn_and_deal_holes(state, '8c', '8d')

        self.assertEqual(state.actor_index, 1)

        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            5,
            10,
            20,
            40,
            (5, 1000, 1000, 1000),
            4,
        )

        state.deal_hole('AcKc2c')
        state.deal_hole('AdKd3c')
        state.deal_hole('AhKh4c')
        state.deal_hole('AsKs5c')

        self.assertEqual(state.stacks[0], 0)
        self.assertEqual(state.actor_index, 1)

        state = FixedLimitSevenCardStud.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            4,
            10,
            20,
            (3, 1000, 1000),
            3,
        )

        state.deal_hole('AsKs2c')
        state.deal_hole('AhKh3c')
        state.deal_hole('AdKd4c')

        self.assertEqual(state.post_bring_in().amount, 2)
        self.assertEqual(state.checking_or_calling_amount, 4)
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            10,
        )
        self.assertEqual(state.check_or_call().amount, 4)
        self.assertEqual(state.checking_or_calling_amount, 4)

    def test_2024_ix_seven_card_games_2(self) -> None:
        state = FixedLimitSevenCardStudHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            (11, 1000, 1000),
            3,
        )

        state.deal_hole('9s9hAc')
        state.deal_hole('Ts3s2d')
        state.deal_hole('JsJhKh')

        self.assertEqual(state.actor_index, 1)

        state.post_bring_in()
        state.check_or_call()
        state.complete_bet_or_raise_to(10)
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Ad', '7c', 'Qh')

        self.assertEqual(state.stacks[0], 0)
        self.assertEqual(state.opener_index, 0)
        self.assertEqual(state.actor_index, 1)

        state = FixedLimitSevenCardStudHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('4c5c2c')
        state.deal_hole('KcKd9h')
        state.deal_hole('QcQd9s')
        state.post_bring_in()
        _check_or_call_street(state)
        _burn_and_deal_holes(state, '3d', '7d', '7c')

        self.assertEqual(state.actor_index, 1)

        state = FixedLimitSevenCardStudHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            2,
        )

        state.deal_hole('4c5c2c')
        state.deal_hole('9d9hKh')
        state.post_bring_in()
        state.check_or_call()
        _burn_and_deal_holes(state, '3d', 'Kd')

        self.assertEqual(state.actor_index, 1)
        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            10,
        )

        state = FixedLimitSevenCardStudHighLowSplitEightOrBetter.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('KcKdKs')
        state.deal_hole('Ac2c5h')
        state.deal_hole('9c9d2s')
        state.post_bring_in()
        state.complete_bet_or_raise_to(10)
        state.check_or_call()
        state.fold()
        _burn_and_deal_holes(state, '8d', 'Ts')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Qc', '4c')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Jh', 'Td')
        _check_or_call_street(state)

        qualified_state = deepcopy(state)

        _burn_and_deal_holes(qualified_state, '9s', '7s')
        _check_or_call_street(qualified_state)

        self.assertEqual(
            qualified_state.get_hand(0, 0, 0),
            StandardHighHand('KcKdKsQcJh'),
        )
        self.assertEqual(
            qualified_state.get_hand(1, 0, 1),
            EightOrBetterLowHand('7s5h4c2cAc'),
        )
        self.assertEqual(
            _get_pushed_amounts(qualified_state),
            [(13, 0, 0), (0, 12, 0)],
        )
        self.assertEqual(qualified_state.stacks, [1002, 1001, 997])

        _burn_and_deal_holes(state, '9s', 'Kh')
        _check_or_call_street(state)

        self.assertEqual(_get_pushed_amounts(state), [(25, 0, 0)])
        self.assertEqual(state.stacks, [1014, 989, 997])

    def test_2024_ix_seven_card_games_3(self) -> None:
        state = FixedLimitSevenCardStudHighLowSplitRegular.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            3,
        )

        state.deal_hole('AhAdAs')
        state.deal_hole('AcJcKh')
        state.deal_hole('9c9dKs')

        self.assertEqual(state.actor_index, 2)

        state.post_bring_in()
        state.complete_bet_or_raise_to(10)
        state.check_or_call()
        state.fold()
        _burn_and_deal_holes(state, 'Qs', 'Td')

        self.assertEqual(state.actor_index, 0)

        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Jd', '8c')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Js', '6h')
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Qd', '3d')
        _check_or_call_street(state)

        self.assertEqual(
            state.get_hand(1, 0, 1),
            RegularLowHand('Td8c6h3dAc'),
        )
        self.assertEqual(
            _get_pushed_amounts(state),
            [(13, 0, 0), (0, 12, 0)],
        )
        self.assertEqual(state.stacks, [1002, 1001, 997])

    def test_2024_ix_seven_card_games_4(self) -> None:
        state = FixedLimitRazz.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            1,
            2,
            10,
            20,
            1000,
            4,
        )

        state.deal_hole('2c3cKs')
        state.deal_hole('4c5c6s')
        state.deal_hole('7c8c6h')
        state.deal_hole('9cTcKh')

        self.assertEqual(state.actor_index, 0)

        state.post_bring_in()
        _check_or_call_street(state)
        _burn_and_deal_holes(state, 'Kd', '5d', '5h', 'Qd')

        self.assertEqual(state.actor_index, 1)

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        self.assertEqual(state.actor_index, 0)
        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            10,
        )

        self.assertGreater(
            RegularLowHand('AsAd2h3c4s'),
            RegularLowHand('2s2d3hAc4s'),
        )
        self.assertEqual(
            RegularLowHand('5h4h3h2hAh'),
            RegularLowHand('5c4d3h2sAs'),
        )
        self.assertGreater(
            RegularLowHand('5c4d3h2sAs'),
            RegularLowHand('6c4d3h2sAs'),
        )

    def test_2024_ix_draw_games(self) -> None:
        self.assertEqual(
            len(
                FixedLimitDeuceToSevenLowballTripleDraw(
                    _AUTOMATIONS,
                    True,
                    0,
                    (1, 2),
                    2,
                    4,
                ).streets,
            ),
            4,
        )
        self.assertEqual(
            len(
                NoLimitDeuceToSevenLowballSingleDraw(
                    _AUTOMATIONS,
                    True,
                    0,
                    (1, 2),
                    2,
                ).streets,
            ),
            2,
        )
        self.assertEqual(
            FixedLimitBadugi(
                _AUTOMATIONS,
                True,
                0,
                (1, 2),
                2,
                4,
            ).streets[0].hole_dealing_statuses,
            (False,) * 4,
        )

        state = FixedLimitDeuceToSevenLowballTripleDraw.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        self.assertEqual(state.bets, [1, 2, 0])

        while state.can_deal_hole():
            state.deal_hole()

        self.assertEqual(state.hole_card_statuses, [[False] * 5] * 3)

        _check_or_call_street(state)

        self.assertEqual(state.stand_patter_or_discarder_index, 0)
        self.assertFalse(state.can_burn_card('??'))

        state.stand_pat_or_discard(state.hole_cards[0])

        self.assertEqual(state.stand_patter_or_discarder_index, 1)
        self.assertFalse(state.can_burn_card('??'))

        state.stand_pat_or_discard()

        self.assertEqual(state.stand_patter_or_discarder_index, 2)
        self.assertFalse(state.can_burn_card('??'))

        state.stand_pat_or_discard(state.hole_cards[2][:2])
        state.burn_card('??')

        for player_index in (0,) * 5 + (2,) * 2:
            self.assertEqual(state.hole_dealee_index, player_index)

            state.deal_hole()

        self.assertEqual(list(map(len, state.hole_cards)), [5, 5, 5])

        _check_or_call_street(state)
        state.stand_pat_or_discard()
        state.stand_pat_or_discard()
        state.stand_pat_or_discard()

        self.assertIsNone(state.actor_index)
        self.assertTrue(state.can_burn_card('??'))

        state.burn_card('??')

        self.assertEqual(state.actor_index, 0)

        state = FixedLimitDeuceToSevenLowballTripleDraw.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            6,
        )

        while state.can_deal_hole():
            state.deal_hole()

        _check_or_call_street(state)

        for hole_cards in tuple(state.hole_cards):
            state.stand_pat_or_discard(hole_cards[:3])

        state.burn_card()

        while state.can_deal_hole():
            state.deal_hole()

        _check_or_call_street(state)

        for hole_cards in tuple(state.hole_cards):
            state.stand_pat_or_discard(hole_cards[:2])

        state.burn_card()

        self.assertEqual(len(state.deck_cards), 2)

        dealable_cards = set(state.get_dealable_cards(12, False))

        self.assertTrue(set(state.discarded_cards[1]) <= dealable_cards)
        self.assertTrue(dealable_cards.isdisjoint(state.discarded_cards[2]))

        current_discarded_cards = set(state.discarded_cards[2])

        with self.assertWarns(UserWarning):
            while state.can_deal_hole():
                state.deal_hole()

        for hole_cards in state.hole_cards:
            self.assertTrue(current_discarded_cards.isdisjoint(hole_cards))

        self.assertEqual(
            set(state.discarded_cards[2]),
            current_discarded_cards,
        )

    def test_2024_ix_limit_triple_draw_games_1(self) -> None:
        self.assertEqual(
            RegularLowHand('5h4h3h2hAh'),
            RegularLowHand('5c4d3h2sAs'),
        )
        self.assertGreater(
            RegularLowHand('6c4d3h2sAs'),
            RegularLowHand('6c5d4h3s2s'),
        )
        self.assertGreater(
            StandardLowHand('7c5d4h3s2s'),
            StandardLowHand('7c6d4h3s2s'),
        )
        self.assertGreater(
            StandardLowHand('8c6d4h3s2s'),
            StandardLowHand('7h5h4h3h2h'),
        )
        self.assertGreater(
            StandardLowHand('KcQdJh9s8s'),
            StandardLowHand('6c5d4h3s2s'),
        )
        self.assertGreater(
            StandardLowHand('KcQdJh9s8s'),
            StandardLowHand('Ac5d4h3s2s'),
        )
        self.assertEqual(
            StandardLowHand('Ac5d4h3s2s').entry.label,
            Label.HIGH_CARD,
        )

        state = FixedLimitAceToFiveLowballTripleDraw.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            2,
        )

        state.deal_hole('5h4h3h2hAh')
        state.deal_hole('6c4d3c2sAs')
        _check_or_call_street(state)

        for _ in range(3):
            _stand_pat_and_burn(state)
            _check_or_call_street(state)

        self.assertEqual(state.stacks, [202, 198])

        state = FixedLimitDeuceToSevenLowballTripleDraw.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        state.deal_hole('7c5d4h3s2s')
        state.deal_hole('6c5c4d3c2d')
        state.deal_hole('AhKhQhJh9c')
        _check_or_call_street(state)

        for _ in range(3):
            _stand_pat_and_burn(state)
            _check_or_call_street(state)

        self.assertEqual(state.stacks, [204, 198, 198])

    def test_2024_ix_limit_triple_draw_games_2(self) -> None:
        state = FixedLimitBadugi.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )
        hole_dealee_indices = []

        while state.can_deal_hole():
            hole_dealee_indices.append(state.hole_dealee_index)
            state.deal_hole()

        self.assertEqual(hole_dealee_indices, [0, 1, 2] * 4)

        self.assertGreater(BadugiHand('Ac2d3h4s'), BadugiHand('Ac2d3h5s'))
        self.assertGreater(BadugiHand('KcQdJhTs'), BadugiHand('Ac2d3h'))
        self.assertGreater(BadugiHand('Ac2d3h'), BadugiHand('Ac2d4h'))
        self.assertEqual(
            BadugiHand.from_game('Ac2c3d4h'),
            BadugiHand('Ac3d4h'),
        )

    def test_2024_ix_limit_triple_draw_games_3(self) -> None:
        self.assertEqual(
            BadugiHand.from_game('As2c3d4h5s'),
            BadugiHand('As2c3d4h'),
        )
        self.assertEqual(
            RegularLowHand.from_game('As2c3d4h5s'),
            RegularLowHand('5s4h3d2cAs'),
        )

        state = FixedLimitBadacey.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            3,
        )

        state.deal_hole('As2h3c4dKs')
        state.deal_hole('Ac2c3s4s5c')
        state.deal_hole('KcQhJdTs9c')
        _check_or_call_street(state)

        for _ in range(3):
            _stand_pat_and_burn(state)
            _check_or_call_street(state)

        self.assertEqual(_get_pushed_amounts(state), [(3, 0, 0), (0, 3, 0)])
        self.assertEqual(state.stacks, [201, 201, 198])

        self.assertEqual(
            StandardBadugiHand.from_game('2c3d4h5s7c'),
            StandardBadugiHand('2c3d4h5s'),
        )
        self.assertGreater(
            StandardBadugiHand('2c3d4h5s'),
            StandardBadugiHand('Ac2d3h4s'),
        )
        self.assertEqual(
            StandardLowHand.from_game('2c3d4h5s7c'),
            StandardLowHand('7c5s4h3d2c'),
        )

    def test_2024_ix_no_limit_single_draw_games_1(self) -> None:
        state = NoLimitDeuceToSevenLowballSingleDraw.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('7c5d4h3s2s')
        state.deal_hole('Ac2d3h4c5c')
        _check_or_call_street(state)
        _stand_pat_and_burn(state)
        _check_or_call_street(state)

        self.assertEqual(state.stacks, [202, 198])

    def test_2024_ix_no_limit_single_draw_games_2(self) -> None:
        state = NoLimitFiveCardSingleDraw.create_state(
            _MANUAL_DEALING_AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        state.deal_hole('AsAdAh2c3d')
        state.deal_hole('KsKdKhKc2s')
        _check_or_call_street(state)
        _stand_pat_and_burn(state)
        _check_or_call_street(state)

        self.assertEqual(state.stacks, [198, 202])

    def test_2024_glossary_all_in(self) -> None:
        state = FixedLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            4,
            1000,
            3,
        )

        self.assertEqual(state.max_completion_betting_or_raising_to_amount, 4)

        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (300, 400, 500),
            3,
        )

        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            500,
        )

        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            1000,
            3,
        )

        self.assertEqual(state.max_completion_betting_or_raising_to_amount, 7)

        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (1000, 1000, 152, 1000),
            4,
        )

        _check_or_call_street(state)
        state.complete_bet_or_raise_to(100)
        state.check_or_call()
        state.complete_bet_or_raise_to(150)

        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            250,
        )

    def test_2024_glossary_blinds(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.fold()
        state.fold()

        self.assertEqual(state.stacks, [199, 201, 200])

        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.check_or_call()
        state.check_or_call()

        self.assertEqual(state.actor_index, 1)
        self.assertEqual(state.checking_or_calling_amount, 0)
        self.assertTrue(state.can_complete_bet_or_raise_to(4))

    def test_2024_glossary_burn_card(self) -> None:
        games = (
            NoLimitTexasHoldem(_AUTOMATIONS, True, 0, (1, 2), 2),
            FixedLimitSevenCardStud(_AUTOMATIONS, True, 1, 2, 10, 20),
            FixedLimitDeuceToSevenLowballTripleDraw(
                _AUTOMATIONS,
                True,
                0,
                (1, 2),
                2,
                4,
            ),
        )

        for game in games:
            self.assertEqual(
                [street.card_burning_status for street in game.streets],
                [False] + [True] * (len(game.streets) - 1),
            )

        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            2,
        )

        while state.status:
            state.check_or_call()

        self.assertEqual(len(state.burn_cards), 3)

    def test_2024_glossary_call(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            200,
            6,
        )

        self.assertEqual(state.actor_index, 2)
        self.assertEqual(state.checking_or_calling_amount, 2)
        self.assertEqual(state.check_or_call().amount, 2)

    def test_2024_viii_pot_limit_d_overbetting(self) -> None:
        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (200, 200),
            2,
        )

        self.assertEqual(state.max_completion_betting_or_raising_to_amount, 6)
        self.assertFalse(state.can_complete_bet_or_raise_to(7))

        state = PotLimitOmahaHoldem.create_state(
            _AUTOMATIONS,
            True,
            0,
            (1, 2),
            2,
            (200, 200),
            2,
            pot_limit_overbetting_status=True,
        )

        self.assertEqual(state.pot_completion_betting_or_raising_to_amount, 6)
        self.assertEqual(
            state.max_completion_betting_or_raising_to_amount,
            200,
        )

        state.complete_bet_or_raise_to(7)
        state.check_or_call()

        self.assertEqual(state.total_pot_amount, 14)


class WSOPLiveActionRulesTestCase(TestCase):
    def test_2024_149(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            (*_MANUAL_SHOWDOWN_AUTOMATIONS, Automation.RUNOUT_COUNT_SELECTION),
            True,
            0,
            (1, 2),
            2,
            (3, 4, 4),
            3,
            mode=Mode.CASH_GAME,
        )

        state.deal_hole('9c9d')
        state.deal_hole('Th3c')
        state.deal_hole('Td4c')
        state.complete_bet_or_raise_to(4)
        state.check_or_call()
        state.check_or_call()
        state.show_or_muck_hole_cards(False, 0)

        self.assertEqual(
            tuple(state.pots),
            (Pot(0, 9, (1, 2)), Pot(0, 2, (1, 2))),
        )

        state.show_or_muck_hole_cards(True)
        state.show_or_muck_hole_cards(True)
        _burn_and_deal_board(state, 'AsKsQd')
        _burn_and_deal_board(state, 'Jc')
        _burn_and_deal_board(state, '2h')

        self.assertEqual(_get_pushed_amounts(state), [(0, 5, 4), (0, 1, 1)])

    def test_2023_150(self) -> None:
        def create_state(status: bool) -> State:
            return NoLimitTexasHoldem.create_state(
                _AUTOMATIONS,
                True,
                0,
                (2, 4),
                4,
                (200, 3, 200),
                3,
                full_blind_or_straddle_status=status,
            )

        state = create_state(False)

        self.assertEqual(state.checking_or_calling_amount, 3)
        self.assertEqual(state.min_completion_betting_or_raising_to_amount, 7)

        state = create_state(True)

        self.assertEqual(state.checking_or_calling_amount, 4)
        self.assertEqual(state.min_completion_betting_or_raising_to_amount, 8)

        state.check_or_call()
        state.check_or_call()

        self.assertEqual([pot.amount for pot in state.pots], [9, 2])
        self.assertEqual(state.stacks, [196, 0, 196])

    def test_2023_230(self) -> None:
        def create_state(status: bool) -> State:
            state = FixedLimitSevenCardStud.create_state(
                (
                    Automation.ANTE_POSTING,
                    Automation.BET_COLLECTION,
                    Automation.BLIND_OR_STRADDLE_POSTING,
                    Automation.BOARD_DEALING,
                    Automation.RUNOUT_COUNT_SELECTION,
                    Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                    Automation.HAND_KILLING,
                    Automation.CHIPS_PUSHING,
                    Automation.CHIPS_PULLING,
                ),
                True,
                0,
                1,
                2,
                4,
                (200, 200, 200),
                3,
                open_pair_big_betting_status=status,
            )

            state.deal_hole('AcAd7h')
            state.deal_hole('KcKd2s')
            state.deal_hole('QcQd9s')
            state.post_bring_in()
            state.check_or_call()
            state.check_or_call()
            state.burn_card('??')
            state.deal_hole('7c')
            state.deal_hole('3s')
            state.deal_hole('Ts')

            return state

        state = create_state(False)

        self.assertEqual(state.max_completion_betting_or_raising_to_amount, 2)

        state = create_state(True)

        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.min_completion_betting_or_raising_to_amount, 2)
        self.assertEqual(state.max_completion_betting_or_raising_to_amount, 4)
        self.assertFalse(state.can_complete_bet_or_raise_to(3))

        state.complete_bet_or_raise_to(2)

        self.assertEqual(state.min_completion_betting_or_raising_to_amount, 4)
        self.assertEqual(state.max_completion_betting_or_raising_to_amount, 6)

        state.complete_bet_or_raise_to(6)

        self.assertEqual(state.min_completion_betting_or_raising_to_amount, 10)
        self.assertEqual(state.max_completion_betting_or_raising_to_amount, 10)


if __name__ == '__main__':
    main()  # pragma: no cover
