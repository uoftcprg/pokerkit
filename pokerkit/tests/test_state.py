""":mod:`pokerkit.tests.test_state` implements unit tests for
:mod:`pokerkit.state`.
"""

from functools import partial
from hashlib import md5
from itertools import combinations
from unittest import main, TestCase
from warnings import resetwarnings, simplefilter

from pokerkit.games import (
    FixedLimitDeuceToSevenLowballTripleDraw,
    FixedLimitOmahaHoldemHighLowSplitEightOrBetter,
    FixedLimitRazz,
    FixedLimitSevenCardStud,
    FixedLimitTexasHoldem,
    LeducHoldem,
    NoLimitDeuceToSevenLowballSingleDraw,
    NoLimitShortDeckHoldem,
    NoLimitTexasHoldem,
    Numeral211Holdem,
    PotLimitOmahaHoldem,
    RhodeIslandHoldem,
)
from pokerkit.hands import KuhnPokerHand, StandardHighHand
from pokerkit.notation import HandHistory
from pokerkit.state import (
    Automation,
    BettingStructure,
    BoardDealing,
    CardBurning,
    CheckingOrCalling,
    _HighHandOpeningLookup,
    HoleDealing,
    _LowHandOpeningLookup,
    Mode,
    Opening,
    Pot,
    State,
    Street,
)
from pokerkit.tests.test_lookups import LookupTestCaseMixin
from pokerkit.utilities import Deck, rake, ValuesLike


class LowHandOpeningLookupTestCase(LookupTestCaseMixin, TestCase):
    def test_get_entry(self) -> None:
        combinations_ = []

        for i in range(1, 5):
            for combination in combinations(Deck.STANDARD, i):
                combinations_.append(combination)

        lookup = _LowHandOpeningLookup()
        combinations_.sort(key=lookup.get_entry)
        string = self.serialize_combinations(combinations_)
        algorithm = md5()
        algorithm.update(string.encode())

        self.assertEqual(
            algorithm.hexdigest(),
            '9b19d8c42e4b03661329b424d7b6c8e9',
        )


class HighHandOpeningLookupTestCase(LookupTestCaseMixin, TestCase):
    def test_get_entry(self) -> None:
        combinations_ = []

        for i in range(1, 5):
            for combination in combinations(Deck.STANDARD, i):
                combinations_.append(combination)

        lookup = _HighHandOpeningLookup()
        combinations_.sort(key=lookup.get_entry)
        string = self.serialize_combinations(combinations_)
        algorithm = md5()
        algorithm.update(string.encode())

        self.assertEqual(
            algorithm.hexdigest(),
            'b11a0c444a528e78c5be57c7bb6db06c',
        )


class StreetTestCase(TestCase):
    def test_init(self) -> None:
        self.assertRaises(
            ValueError,
            Street,
            False,
            (False, False),
            -1,
            False,
            Opening.POSITION,
            2,
            None,
        )
        self.assertRaises(
            ValueError,
            Street,
            True,
            (False, False),
            0,
            False,
            Opening.POSITION,
            0,
            None,
        )
        self.assertRaises(
            ValueError,
            Street,
            True,
            (False, False),
            0,
            False,
            Opening.POSITION,
            2,
            -1,
        )


class StateTestCase(TestCase):
    def test_init(self) -> None:
        self.assertRaises(
            ValueError,
            State,
            (),
            Deck.KUHN_POKER,
            (KuhnPokerHand,),
            (),
            BettingStructure.FIXED_LIMIT,
            True,
            (1,) * 2,
            (0,) * 2,
            0,
            (2,) * 2,
            2,
        )
        self.assertRaises(
            ValueError,
            State,
            (),
            Deck.KUHN_POKER,
            (KuhnPokerHand,),
            (
                Street(
                    True,
                    (),
                    3,
                    False,
                    Opening.POSITION,
                    1,
                    None,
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
        self.assertRaises(
            ValueError,
            State,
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
                    None,
                ),
            ),
            BettingStructure.FIXED_LIMIT,
            True,
            (-1,) * 2,
            (0,) * 2,
            0,
            (2,) * 2,
            2,
        )
        self.assertRaises(
            ValueError,
            State,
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
                    None,
                ),
            ),
            BettingStructure.FIXED_LIMIT,
            True,
            (0,) * 2,
            (0,) * 2,
            0,
            (2,) * 2,
            2,
        )
        self.assertRaises(
            ValueError,
            State,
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
                    None,
                ),
            ),
            BettingStructure.FIXED_LIMIT,
            True,
            (1,) * 2,
            (0,) * 2,
            0,
            (2, 0),
            2,
        )
        self.assertRaises(
            ValueError,
            State,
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
                    None,
                ),
            ),
            BettingStructure.FIXED_LIMIT,
            True,
            (0,) * 2,
            (1,) * 2,
            1,
            (2,) * 2,
            2,
        )
        self.assertRaises(
            ValueError,
            State,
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
                    None,
                ),
            ),
            BettingStructure.FIXED_LIMIT,
            True,
            (0,) * 2,
            (0,) * 2,
            1,
            (2,) * 2,
            2,
        )
        self.assertRaises(
            ValueError,
            State,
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
                    None,
                ),
            ),
            BettingStructure.FIXED_LIMIT,
            True,
            (1,),
            (0,),
            0,
            (2,),
            1,
        )

    def test_ante_trimming_limit(self) -> None:
        game = NoLimitTexasHoldem((), True, (1, 1, 7), (5, 10), 10)
        game.ante_trimming_limit = 2
        state = game((1, 1, 200), 3)

        while state.can_post_ante():
            state.post_ante()

        # Return one unmatched chip from the ante. The entire missed
        # small blind stays in the main pot.
        self.assertEqual(state.collect_bets().bets, (1, 1, 6))
        self.assertEqual(state.stacks, [0, 0, 194])
        self.assertEqual(tuple(state.pots), (Pot(0, 8, (0, 1, 2)),))

        game.ante_trimming_limit = -1

        with self.assertRaises(ValueError):
            game((1, 1, 200), 3)

    def test_all_ins(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            False,
            {1: 2},
            (1, 2),
            2,
            (6, 4, 1),
            3,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        self.assertRaises(ValueError, state.complete_bet_or_raise_to)
        state.check_or_call()
        self.assertRaises(ValueError, state.complete_bet_or_raise_to)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('QhQs2c')
        state.burn_card('??')
        state.deal_board('3c')
        state.burn_card('??')
        state.deal_board('4c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [6, 0, 5])

        state = NoLimitTexasHoldem.create_state(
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
            2,
            (1, 2),
            2,
            (6, 4, 1),
            3,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        self.assertRaises(ValueError, state.complete_bet_or_raise_to)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('QhQs2c')
        state.burn_card('??')
        state.deal_board('3c')
        state.burn_card('??')
        state.deal_board('4c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [8, 0, 3])

        state = NoLimitTexasHoldem.create_state(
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
            2,
            (1, 2),
            2,
            (3, 4, 1),
            3,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        state.burn_card('??')
        state.deal_board('QhQs2c')
        state.burn_card('??')
        state.deal_board('3c')
        state.burn_card('??')
        state.deal_board('4c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [4, 1, 3])

        state = NoLimitTexasHoldem.create_state(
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
            2,
            (1, 2),
            2,
            (3, 4, 6, 1, 2, 2),
            6,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        state.deal_hole('JcJd')
        state.deal_hole('TcTd')
        state.deal_hole('9c9d')
        self.assertRaises(ValueError, state.complete_bet_or_raise_to)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('QhQs2c')
        state.burn_card('??')
        state.deal_board('3c')
        state.burn_card('??')
        state.deal_board('4c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [0, 0, 18, 0, 0, 0])

        state = NoLimitTexasHoldem.create_state(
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
            (1, 2),
            2,
            (200, 2, 200),
            3,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        state.complete_bet_or_raise_to(100)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('QhQs2c')
        state.complete_bet_or_raise_to(100)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('3c')
        state.burn_card('??')
        state.deal_board('4c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [0, 0, 402])

        state = NoLimitTexasHoldem.create_state(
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
            (1, 2),
            2,
            (2, 200, 200),
            3,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        state.complete_bet_or_raise_to(100)
        self.assertRaises(ValueError, state.complete_bet_or_raise_to)
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('QhQs2c')
        state.complete_bet_or_raise_to(100)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('3c')
        state.burn_card('??')
        state.deal_board('4c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [0, 0, 402])

        state = NoLimitShortDeckHoldem.create_state(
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
            2,
            {-1: 2},
            2,
            (2, 2, 2, 2, 2, 6),
            6,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        state.deal_hole('JcJd')
        state.deal_hole('TcTd')
        state.deal_hole('9c9d')
        state.burn_card('??')
        state.deal_board('QhQs6c')
        state.burn_card('??')
        state.deal_board('7c')
        state.burn_card('??')
        state.deal_board('8c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [0, 0, 12, 0, 0, 4])

        state = NoLimitShortDeckHoldem.create_state(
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
            2,
            {-1: 2},
            2,
            (2, 2, 3, 3, 2, 6),
            6,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        state.deal_hole('JcJd')
        state.deal_hole('TcTd')
        state.deal_hole('9c9d')
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('QhQs6c')
        state.burn_card('??')
        state.deal_board('7c')
        state.burn_card('??')
        state.deal_board('8c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [0, 0, 15, 0, 0, 3])

        state = NoLimitShortDeckHoldem.create_state(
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
            2,
            {-1: 2},
            2,
            (2, 2, 3, 3, 2, 6),
            6,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        state.deal_hole('JcJd')
        state.deal_hole('TcTd')
        state.deal_hole('9c9d')
        state.check_or_call()
        state.fold()
        state.burn_card('??')
        state.deal_board('QhQs6c')
        state.burn_card('??')
        state.deal_board('7c')
        state.burn_card('??')
        state.deal_board('8c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [0, 0, 14, 1, 0, 3])

        state = NoLimitShortDeckHoldem.create_state(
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
            2,
            {-1: 2},
            2,
            (2, 2, 5, 3, 2, 6),
            6,
        )

        state.deal_hole('AcAd')
        state.deal_hole('KcKd')
        state.deal_hole('QcQd')
        state.deal_hole('JcJd')
        state.deal_hole('TcTd')
        state.deal_hole('9c9d')
        state.check_or_call()
        state.fold()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('QhQs6c')
        state.burn_card('??')
        state.deal_board('7c')
        state.burn_card('??')
        state.deal_board('8c')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [0, 0, 18, 1, 0, 1])

        state = FixedLimitOmahaHoldemHighLowSplitEightOrBetter.create_state(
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
            100,
            (100, 200),
            200,
            400,
            150,
            2,
        )

        state.deal_hole('AcAdAhAs')
        state.deal_hole('KcKdKhKs')
        state.burn_card('??')
        state.deal_board('JcJdJh')
        state.burn_card('??')
        state.deal_board('Js')
        state.burn_card('??')
        state.deal_board('Tc')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [300, 0])

        state = FixedLimitSevenCardStud.create_state(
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
            50,
            200,
            400,
            (200, 150, 175),
            3,
        )

        state.deal_hole('AcAdAh')
        state.deal_hole('KcKdKh')
        state.deal_hole('QcQdQh')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_hole('As')
        state.deal_hole('Ks')
        state.deal_hole('Qs')
        state.burn_card('??')
        state.deal_hole('2c')
        state.deal_hole('2d')
        state.deal_hole('2h')
        state.burn_card('??')
        state.deal_hole('3c')
        state.deal_hole('3d')
        state.deal_hole('3h')
        state.burn_card('??')
        state.deal_hole('4c')
        state.deal_hole('4d')
        state.deal_hole('4h')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [525, 0, 0])

        state = FixedLimitSevenCardStud.create_state(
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
            50,
            200,
            400,
            (200, 150, 175),
            3,
        )

        state.deal_hole('AcAdAh')
        state.deal_hole('KcKdKh')
        state.deal_hole('QcQdQh')
        state.post_bring_in()
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_hole('As')
        state.deal_hole('Ks')
        state.deal_hole('Qs')
        state.burn_card('??')
        state.deal_hole('2c')
        state.deal_hole('2d')
        state.deal_hole('2h')
        state.burn_card('??')
        state.deal_hole('3c')
        state.deal_hole('3d')
        state.deal_hole('3h')
        state.burn_card('??')
        state.deal_hole('4c')
        state.deal_hole('4d')
        state.deal_hole('4h')
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [525, 0, 0])

    def test_automated_dealing(self) -> None:
        simplefilter('ignore')

        state = FixedLimitDeuceToSevenLowballTripleDraw.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_DEALING,
                Automation.BOARD_DEALING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            6,
        )

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.stand_pat_or_discard(state.hole_cards[0])
        state.stand_pat_or_discard(state.hole_cards[1])
        state.stand_pat_or_discard(state.hole_cards[2])
        state.stand_pat_or_discard(state.hole_cards[3])
        state.stand_pat_or_discard(state.hole_cards[4])
        state.stand_pat_or_discard(state.hole_cards[5])
        state.burn_card('??')
        state.check_or_call()

        resetwarnings()

        state = State(
            tuple(Automation),
            Deck.STANDARD,
            (StandardHighHand,),
            (
                Street(
                    True,
                    (False, False),
                    3,
                    False,
                    Opening.POSITION,
                    2,
                    None,
                ),
            ),
            BettingStructure.NO_LIMIT,
            True,
            10,
            0,
            0,
            200,
            6,
        )

        self.assertFalse(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertEqual(state.actor_index, 0)
        self.assertIsInstance(state.operations[-3], HoleDealing)
        self.assertIsInstance(state.operations[-2], CardBurning)
        self.assertIsInstance(state.operations[-1], BoardDealing)

        state = State(
            tuple(Automation),
            Deck.STANDARD,
            (StandardHighHand,),
            (
                Street(
                    True,
                    (False, False),
                    0,
                    False,
                    Opening.POSITION,
                    2,
                    None,
                ),
            ),
            BettingStructure.NO_LIMIT,
            True,
            10,
            0,
            0,
            200,
            6,
        )

        self.assertFalse(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertEqual(state.actor_index, 0)
        self.assertIsInstance(state.operations[-13], CardBurning)

        for i in range(-12, 0):
            self.assertIsInstance(state.operations[i], HoleDealing)

        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (0, 2),
            2,
            200,
            6,
        )

        state.fold()
        state.fold()
        state.fold()
        state.fold()
        state.check_or_call()
        state.check_or_call()

        self.assertFalse(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertEqual(state.actor_index, 0)
        self.assertIsInstance(state.operations[-2], CardBurning)
        self.assertIsInstance(state.operations[-1], BoardDealing)

    def test_dealing_action_queries(self) -> None:
        automations = (
            Automation.ANTE_POSTING,
            Automation.BET_COLLECTION,
            Automation.BLIND_OR_STRADDLE_POSTING,
            Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
            Automation.HAND_KILLING,
            Automation.CHIPS_PUSHING,
            Automation.CHIPS_PULLING,
        )
        state = State(
            automations,
            Deck.STANDARD,
            (StandardHighHand,),
            (
                Street(
                    True,
                    (False, False),
                    3,
                    False,
                    Opening.POSITION,
                    2,
                    None,
                ),
            ),
            BettingStructure.NO_LIMIT,
            True,
            10,
            0,
            0,
            200,
            6,
        )

        self.assertFalse(state.can_burn_card())
        self.assertTrue(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertIsNone(state.actor_index)

        while state.can_deal_hole():
            state.deal_hole()

        self.assertTrue(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertIsNone(state.actor_index)

        state.burn_card()

        self.assertFalse(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertTrue(state.can_deal_board())
        self.assertIsNone(state.actor_index)

        state.deal_board()

        self.assertFalse(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertEqual(state.actor_index, 0)

        state = State(
            automations,
            Deck.STANDARD,
            (StandardHighHand,),
            (
                Street(
                    True,
                    (False, False),
                    0,
                    False,
                    Opening.POSITION,
                    2,
                    None,
                ),
            ),
            BettingStructure.NO_LIMIT,
            True,
            10,
            0,
            0,
            200,
            6,
        )

        self.assertTrue(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertIsNone(state.actor_index)

        state.burn_card()

        self.assertFalse(state.can_burn_card())
        self.assertTrue(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertIsNone(state.actor_index)

        while state.can_deal_hole():
            state.deal_hole()

        self.assertFalse(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertEqual(state.actor_index, 0)

        state = NoLimitTexasHoldem.create_state(
            automations,
            True,
            0,
            (0, 2),
            2,
            200,
            6,
        )

        while state.can_deal_hole():
            state.deal_hole()

        state.fold()
        state.fold()
        state.fold()
        state.fold()
        state.check_or_call()
        state.check_or_call()

        self.assertTrue(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertIsNone(state.actor_index)

        state.burn_card()

        self.assertFalse(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertTrue(state.can_deal_board())
        self.assertIsNone(state.actor_index)

        state.deal_board()

        self.assertFalse(state.can_burn_card())
        self.assertFalse(state.can_deal_hole())
        self.assertFalse(state.can_deal_board())
        self.assertEqual(state.actor_index, 0)

    def test_turn_index(self) -> None:
        state = NoLimitDeuceToSevenLowballSingleDraw.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.CARD_BURNING,
                Automation.HOLE_DEALING,
                Automation.BOARD_DEALING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            200,
            6,
        )

        self.assertEqual(state.turn_index, 2)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, 2)
        self.assertEqual(state.showdown_index, None)
        state.fold()
        self.assertEqual(state.turn_index, 3)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, 3)
        self.assertEqual(state.showdown_index, None)
        state.fold()
        self.assertEqual(state.turn_index, 4)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, 4)
        self.assertEqual(state.showdown_index, None)
        state.fold()
        self.assertEqual(state.turn_index, 5)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, 5)
        self.assertEqual(state.showdown_index, None)
        state.fold()
        self.assertEqual(state.turn_index, 0)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.showdown_index, None)
        state.check_or_call()
        self.assertEqual(state.turn_index, 1)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, 1)
        self.assertEqual(state.showdown_index, None)
        state.check_or_call()

        self.assertEqual(state.turn_index, 0)
        self.assertEqual(state.stand_patter_or_discarder_index, 0)
        self.assertEqual(state.actor_index, None)
        self.assertEqual(state.showdown_index, None)
        state.stand_pat_or_discard()
        self.assertEqual(state.turn_index, 1)
        self.assertEqual(state.stand_patter_or_discarder_index, 1)
        self.assertEqual(state.actor_index, None)
        self.assertEqual(state.showdown_index, None)
        state.stand_pat_or_discard()

        self.assertEqual(state.turn_index, 0)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.showdown_index, None)
        state.check_or_call()
        self.assertEqual(state.turn_index, 1)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, 1)
        self.assertEqual(state.showdown_index, None)
        state.check_or_call()

        self.assertEqual(state.turn_index, 0)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, None)
        self.assertEqual(state.showdown_index, 0)
        state.show_or_muck_hole_cards()
        self.assertEqual(state.turn_index, 1)
        self.assertEqual(state.stand_patter_or_discarder_index, None)
        self.assertEqual(state.actor_index, None)
        self.assertEqual(state.showdown_index, 1)

    def test_reshuffling(self) -> None:
        simplefilter('ignore')

        state = FixedLimitDeuceToSevenLowballTripleDraw.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.CARD_BURNING,
                Automation.HOLE_DEALING,
                Automation.BOARD_DEALING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            4,
            200,
            6,
        )

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.stand_pat_or_discard(state.hole_cards[0])
        state.stand_pat_or_discard(state.hole_cards[1])
        state.stand_pat_or_discard(state.hole_cards[2])
        state.stand_pat_or_discard(state.hole_cards[3])
        state.stand_pat_or_discard(state.hole_cards[4])
        state.stand_pat_or_discard(state.hole_cards[5])
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.stand_pat_or_discard(state.hole_cards[0])
        state.stand_pat_or_discard(state.hole_cards[1])
        state.stand_pat_or_discard(state.hole_cards[2])
        state.stand_pat_or_discard(state.hole_cards[3])
        state.stand_pat_or_discard(state.hole_cards[4])
        state.stand_pat_or_discard(state.hole_cards[5])
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.stand_pat_or_discard(state.hole_cards[0])
        state.stand_pat_or_discard(state.hole_cards[1])
        state.stand_pat_or_discard(state.hole_cards[2])
        state.stand_pat_or_discard(state.hole_cards[3])
        state.stand_pat_or_discard(state.hole_cards[4])
        state.stand_pat_or_discard(state.hole_cards[5])
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        resetwarnings()

    def test_hole_to_board_dealing(self) -> None:
        state = FixedLimitRazz.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.CARD_BURNING,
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
            200,
            9,
        )

        for _ in range(3 * state.player_count):
            state.deal_hole()

        state.complete_bet_or_raise_to()

        for _ in range(state.player_count - 1):
            state.check_or_call()

        for _ in range(state.player_count):
            state.deal_hole()

        for _ in range(state.player_count):
            state.check_or_call()

        for _ in range(state.player_count):
            state.deal_hole()

        for _ in range(state.player_count):
            state.check_or_call()

        self.assertFalse(state.can_deal_hole())
        self.assertRaises(ValueError, state.deal_hole)
        self.assertTrue(state.can_deal_board())
        state.deal_board()

        for _ in range(state.player_count):
            state.check_or_call()

        self.assertFalse(state.can_deal_hole())
        self.assertRaises(ValueError, state.deal_hole)
        self.assertTrue(state.can_deal_board())
        state.deal_board()

        for _ in range(state.player_count):
            state.check_or_call()

    def test_preflop_opener(self) -> None:

        def create_state(
                forced_bets: ValuesLike,
                player_count: int,
        ) -> State:
            return NoLimitTexasHoldem.create_state(
                tuple(Automation),
                False,
                0,
                forced_bets,
                2,
                200,
                player_count,
            )

        self.assertEqual(create_state((1, 2), 2).actor_index, 1)
        self.assertEqual(create_state((1, 2), 3).actor_index, 2)
        self.assertEqual(create_state((1, 2), 6).actor_index, 2)
        self.assertEqual(create_state((1, 2, 4), 6).actor_index, 3)
        self.assertEqual(create_state((1, 2, 4, 8), 6).actor_index, 4)
        self.assertEqual(create_state((1, 2, 0, 0, 0, 4), 6).actor_index, 0)
        self.assertEqual(create_state((1, 2, 4, 0, 0, 8), 6).actor_index, 0)

        state = NoLimitShortDeckHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
                Automation.HOLE_DEALING,
                Automation.BOARD_DEALING,
                Automation.CARD_BURNING,
            ),
            True,
            1,
            (0, 2),
            2,
            (400, 400),
            2,
        )

        self.assertEqual(state.actor_index, 1)

    def test_chips_pushing(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            (100, 10),
            2,
            rake=partial(rake, percentage=0.1),
        )

        state.deal_hole('2c3c')
        state.deal_hole('2d3d')
        state.complete_bet_or_raise_to(10)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('TsJsQs')
        state.burn_card('??')
        state.deal_board('Ks')
        state.burn_card('??')
        state.deal_board('As')
        state.push_chips()
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [99, 9])

        state = NoLimitTexasHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            (100, 10, 1000),
            3,
            rake=partial(rake, percentage=0.1),
        )

        state.deal_hole('2c3c')
        state.deal_hole('2d3d')
        state.deal_hole('2h3h')
        state.complete_bet_or_raise_to(1000)
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('TsJsQs')
        state.burn_card('??')
        state.deal_board('Ks')
        state.burn_card('??')
        state.deal_board('As')
        state.push_chips()
        state.push_chips()
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [90, 9, 990])

        state = NoLimitTexasHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            (100, 10, 10000, 1000),
            4,
            rake=partial(rake, percentage=0.1),
        )

        state.deal_hole('2c3c')
        state.deal_hole('2d3d')
        state.deal_hole('2h3h')
        state.deal_hole('2s3s')
        state.complete_bet_or_raise_to(10000)
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('TsJsQs')
        state.burn_card('??')
        state.deal_board('Ks')
        state.burn_card('??')
        state.deal_board('As')
        state.push_chips()
        state.push_chips()
        state.push_chips()
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [90, 9, 9900, 900])

        state = NoLimitTexasHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            (100, 10, 100000, 10000, 1000),
            5,
            rake=partial(rake, percentage=0.1),
        )

        state.deal_hole('2c3c')
        state.deal_hole('2d3d')
        state.deal_hole('2h3h')
        state.deal_hole('2s3s')
        state.deal_hole('4c5c')
        state.complete_bet_or_raise_to(100000)
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('TsJsQs')
        state.burn_card('??')
        state.deal_board('Ks')
        state.burn_card('??')
        state.deal_board('As')
        state.push_chips()
        state.push_chips()
        state.push_chips()
        state.push_chips()
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [90, 9, 99000, 9000, 900])

        state = NoLimitTexasHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            100,
            2,
            rake=partial(rake, percentage=0.1),
        )

        state.deal_hole('????')
        state.deal_hole('????')
        state.complete_bet_or_raise_to(6)
        state.complete_bet_or_raise_to(18)
        state.complete_bet_or_raise_to(54)
        state.fold()
        state.push_chips()
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [82, 116])

        state = NoLimitTexasHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            100,
            2,
            rake=partial(rake, percentage=0.1, no_flop_no_drop=True),
        )

        state.deal_hole('????')
        state.deal_hole('????')
        state.complete_bet_or_raise_to(6)
        state.complete_bet_or_raise_to(18)
        state.complete_bet_or_raise_to(54)
        state.fold()
        state.push_chips()
        self.assertFalse(state.status)
        self.assertEqual(state.stacks, [82, 118])

    def test_unknown_showdown(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PULLING,
                Automation.CHIPS_PUSHING,
            ),
            True,
            0,
            (1, 2),
            2,
            200,
            3,
        )

        state.deal_hole('????')
        state.deal_hole('????')
        state.deal_hole('????')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('TsJsQs')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Ks')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('As')
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        for _ in range(3):
            self.assertTrue(state.can_show_or_muck_hole_cards(False))
            self.assertFalse(state.can_show_or_muck_hole_cards(True))
            self.assertFalse(state.can_show_or_muck_hole_cards('????'))
            self.assertFalse(state.can_show_or_muck_hole_cards('??2d'))
            self.assertTrue(state.can_show_or_muck_hole_cards('TcJc'))
            self.assertEqual(
                state.show_or_muck_hole_cards(False).hole_cards,
                (),
            )

        self.assertFalse(state.status)
        self.assertEqual(state.statuses, [False, False, True])
        self.assertEqual(state.hole_card_statuses[2], [False, False])
        self.assertEqual(tuple(state.pots), (Pot(0, 0, (2,)),))
        self.assertEqual(tuple(state.pot_amounts), (0,))
        self.assertEqual(state.total_pot_amount, 0)
        self.assertEqual(state.starting_stacks, (200,) * 3)
        self.assertEqual(state.stacks, [198, 198, 204])

    def test_post_bets(self) -> None:
        def create_state(blinds_or_straddles: ValuesLike) -> State:
            return NoLimitTexasHoldem.create_state(
                (
                    Automation.ANTE_POSTING,
                    Automation.BET_COLLECTION,
                    Automation.BLIND_OR_STRADDLE_POSTING,
                    Automation.CARD_BURNING,
                    Automation.HOLE_DEALING,
                    Automation.BOARD_DEALING,
                    Automation.RUNOUT_COUNT_SELECTION,
                    Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                    Automation.HAND_KILLING,
                    Automation.CHIPS_PUSHING,
                    Automation.CHIPS_PULLING,
                ),
                True,
                0,
                blinds_or_straddles,
                2,
                200,
                6,
            )

        self.assertEqual(create_state({0: 1, 1: 2}).actor_index, 2)
        self.assertEqual(create_state({0: 1, 1: 2, 2: -2}).actor_index, 2)
        self.assertEqual(create_state({0: 1, 1: 2, 3: -2}).actor_index, 2)
        self.assertEqual(create_state({0: 1, 1: 2, 4: -2}).actor_index, 2)
        self.assertEqual(
            create_state({0: 1, 1: 2, 2: -2, 5: -2}).actor_index,
            2,
        )
        self.assertEqual(create_state({0: 2, 1: 2}).actor_index, 2)
        self.assertEqual(create_state({0: 1, 1: 2, 2: 4}).actor_index, 3)
        self.assertEqual(
            create_state({0: 1, 1: 2, 2: 4, 3: -2, 4: -2}).actor_index,
            3,
        )

        state = create_state({0: 1, 1: 2, 4: -2, 5: -2})

        self.assertEqual(
            state.check_or_call(),
            CheckingOrCalling(commentary=None, player_index=2, amount=2),
        )
        self.assertEqual(
            state.check_or_call(),
            CheckingOrCalling(commentary=None, player_index=3, amount=2),
        )
        self.assertEqual(
            state.check_or_call(),
            CheckingOrCalling(commentary=None, player_index=4, amount=0),
        )
        self.assertEqual(
            state.check_or_call(),
            CheckingOrCalling(commentary=None, player_index=5, amount=0),
        )
        self.assertEqual(
            state.check_or_call(),
            CheckingOrCalling(commentary=None, player_index=0, amount=1),
        )
        self.assertEqual(
            state.check_or_call(),
            CheckingOrCalling(commentary=None, player_index=1, amount=0),
        )
        self.assertEqual(
            state.check_or_call(),
            CheckingOrCalling(commentary=None, player_index=0, amount=0),
        )

    def test_nonstandard_folds(self) -> None:
        simplefilter('ignore')

        hh = HandHistory(
            variant='NT',
            ante_trimming_status=False,
            antes=[125, 125, 125, 125, 125, 125, 125, 125],
            blinds_or_straddles=[250, 500, 0, 0, 0, 0, 0, 0],
            min_bet=125,
            starting_stacks=[2198, 945, 852, 3348, 1687, 1262, 3657, 3966],
            actions=[
                'd dh p1 9h5c',
                'd dh p2 KsQh',
                'd dh p3 7sQd',
                'd dh p4 2dKc',
                'd dh p5 8c6d',
                'd dh p6 Td9s',
                'd dh p7 8hQs',
                'd dh p8 9cKh',
                'p3 cbr 645',
                'p4 cc',
                'p5 cbr 1288',
                'p6 cc',
                'p7 cc',
                'p8 cc',
                'p1 cc',
                'p2 cc',
                'p3 cc',
                'p4 cbr 3178',
                'p5 cc',
                'p7 f',
                'p8 cc',
                'p1 cc',
                'd db 2h6c4h',
                'p4 f',
                'p8 f',
                'p1 sm 9h5c',
                'p2 sm KsQh',
                'p3 sm 7sQd',
                'p5 sm 8c6d',
                'p6 sm Td9s',
                'd db Th',
                'd db 5d',
            ],
        )
        state = list(hh)[-1]

        self.assertEqual(sum(state.starting_stacks) - sum(state.stacks), 2210)

        resetwarnings()

    def test_folded_status(self) -> None:
        state = RhodeIslandHoldem.create_state(tuple(Automation))

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        self.assertFalse(state.folded_status)

        state = RhodeIslandHoldem.create_state(tuple(Automation))

        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.fold()
        self.assertTrue(state.folded_status)

        state = RhodeIslandHoldem.create_state(tuple(Automation))

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.fold()
        self.assertTrue(state.folded_status)

    def test_full_and_short_all_ins(self) -> None:
        automations = (
            Automation.ANTE_POSTING,
            Automation.BET_COLLECTION,
            Automation.BLIND_OR_STRADDLE_POSTING,
            Automation.CARD_BURNING,
            Automation.HOLE_DEALING,
            Automation.BOARD_DEALING,
        )
        state = NoLimitTexasHoldem.create_state(
            automations,
            True,
            0,
            (1, 2),
            2,
            (19, 200, 16, 200),
            4,
            mode=Mode.CASH_GAME,
        )

        state.complete_bet_or_raise_to(16)
        state.check_or_call()
        state.complete_bet_or_raise_to(19)
        state.check_or_call()
        self.assertEqual(state.actor_index, 3)
        self.assertFalse(state.can_complete_bet_or_raise_to())

        state = NoLimitTexasHoldem.create_state(
            automations,
            True,
            0,
            (1, 2),
            2,
            (19, 200, 200, 200),
            4,
            mode=Mode.CASH_GAME,
        )
        state.complete_bet_or_raise_to(16)
        state.check_or_call()
        state.complete_bet_or_raise_to(19)
        state.check_or_call()
        self.assertEqual(state.actor_index, 2)
        self.assertFalse(state.can_complete_bet_or_raise_to(), False)
        state.check_or_call()
        self.assertEqual(state.actor_index, 3)
        self.assertFalse(state.can_complete_bet_or_raise_to(), False)

    def test_can_win_now(self) -> None:
        automation = (
            Automation.ANTE_POSTING,
            Automation.BET_COLLECTION,
            Automation.BLIND_OR_STRADDLE_POSTING,
            Automation.RUNOUT_COUNT_SELECTION,
            Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
        )
        state = NoLimitTexasHoldem.create_state(
            automation,
            True,
            1,
            (1, 2),
            2,
            (76, 181, 300, 117, 5, 66, 27),
            7,
            mode=Mode.CASH_GAME,
        )

        state.deal_hole('QhTs')
        state.deal_hole('8h2s')
        state.deal_hole('AsKh')
        state.deal_hole('4s6d')
        state.deal_hole('Ah6c')
        state.deal_hole('TcQd')
        state.deal_hole('4dQc')

        state.complete_bet_or_raise_to(114)
        state.complete_bet_or_raise_to(116)
        state.fold()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.fold()

        state.burn_card('??')
        state.deal_board('7c2hTd')
        state.burn_card('??')
        state.deal_board('Kc')
        state.burn_card('??')
        state.deal_board('Qs')

        self.assertFalse(state.can_win_now(6))
        self.assertEqual(
            state.hand_killing_statuses,
            [False, False, False, True, False, False, True],
        )

        state.kill_hand()
        state.kill_hand()

        self.assertEqual(tuple(state.pot_amounts), (163, 195, 40, 121))

        state.push_chips()
        state.push_chips()
        state.push_chips()
        state.push_chips()
        state.pull_chips()
        state.pull_chips()
        state.pull_chips()

        self.assertFalse(state.status)

        # Players 0 and 5 tie for the 163- and 195-chip pots. Player 0
        # receives both odd chips.
        self.assertEqual(state.payoffs, [144, 4, -115, -117, -1, 112, -27])

    def test_leduc_holdem(self) -> None:
        state = LeducHoldem.create_state(tuple(Automation))

        self.assertEqual(state.deck, Deck.LEDUC_HOLDEM)

    def test_numeral211_holdem(self) -> None:
        state = Numeral211Holdem.create_state(tuple(Automation))

        self.assertEqual(state.deck, Deck.NUMERAL211_HOLDEM)

    def test_short_all_ins(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (1, 2),
            2,
            (1002, 152, 1002, 202),
            4,
        )

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.complete_bet_or_raise_to(100)
        state.complete_bet_or_raise_to(150)
        state.check_or_call()
        state.complete_bet_or_raise_to(200)
        self.assertTrue(state.can_complete_bet_or_raise_to(300))
        state.check_or_call()
        self.assertEqual(state.actor_index, 2)
        self.assertEqual(state.checking_or_calling_amount, 50)
        self.assertFalse(state.can_complete_bet_or_raise_to(300))

    def test_short_first_raise_does_not_reopen_for_acted_players(self) -> None:
        # The first raise of a street starts from a completion amount of 0, so
        # it used to count as full however small it was.
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (50, 100),
            100,
            (5000, 138, 5000),
            3,
        )

        state.check_or_call()
        state.check_or_call()
        state.complete_bet_or_raise_to(138)

        self.assertEqual(state.actor_index, 2)
        self.assertEqual(state.checking_or_calling_amount, 38)
        self.assertFalse(state.can_complete_bet_or_raise_to())
        self.assertRaises(ValueError, state.complete_bet_or_raise_to, 238)

        state.check_or_call()

        self.assertEqual(state.actor_index, 0)
        self.assertFalse(state.can_complete_bet_or_raise_to())

    def test_short_first_raise_still_reopens_for_unacted_players(
            self,
    ) -> None:
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (50, 100),
            100,
            (5000, 5000, 138, 5000),
            4,
        )

        state.complete_bet_or_raise_to(138)

        self.assertEqual(state.actor_index, 3)
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            238,
        )
        self.assertTrue(state.can_complete_bet_or_raise_to(238))

        state.check_or_call()

        self.assertEqual(state.actor_index, 0)
        self.assertTrue(state.can_complete_bet_or_raise_to(238))

        state.check_or_call()

        self.assertEqual(state.actor_index, 1)
        self.assertTrue(state.can_complete_bet_or_raise_to(238))

    def test_short_opening_bet_does_not_reopen_for_checkers(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (50, 100),
            100,
            (5000, 116, 5000),
            3,
        )

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.complete_bet_or_raise_to(16)
        state.check_or_call()

        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.checking_or_calling_amount, 16)
        self.assertFalse(state.can_complete_bet_or_raise_to())

    def test_tda_rule_47_example_3(self) -> None:
        # Blinds 2000-4000. A calls, B folds, C is all-in for 7500, the small
        # blind folds. A has acted and faces 3500, which is not a full raise,
        # so can only fold or call. The big blind has not acted and may raise
        # to 11500, and a raise by the big blind reopens the betting for A.
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (2000, 4000),
            4000,
            (100000, 100000, 100000, 100000, 7500),
            5,
        )

        state.check_or_call()
        state.fold()
        state.complete_bet_or_raise_to(7500)
        state.fold()

        self.assertEqual(state.actor_index, 1)
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            11500,
        )
        self.assertTrue(state.can_complete_bet_or_raise_to(11500))

        state.complete_bet_or_raise_to(11500)

        self.assertEqual(state.actor_index, 2)
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            15500,
        )
        self.assertTrue(state.can_complete_bet_or_raise_to(15500))

    def test_tda_rule_47_example_3_declined(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (2000, 4000),
            4000,
            (100000, 100000, 100000, 100000, 7500),
            5,
        )

        state.check_or_call()
        state.fold()
        state.complete_bet_or_raise_to(7500)
        state.fold()
        state.check_or_call()

        self.assertEqual(state.actor_index, 2)
        self.assertEqual(state.checking_or_calling_amount, 3500)
        self.assertFalse(state.can_complete_bet_or_raise_to())

    def test_cumulative_short_all_ins_reopen_after_a_short_first_raise(
            self,
    ) -> None:
        # TDA Rule 47 Example 1 on a street whose first raise is itself short:
        # 25 and 75 together make a full raise of 100.
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (50, 100),
            100,
            (5000, 225, 5000, 300, 5000),
            5,
        )

        for _ in range(5):
            state.check_or_call()

        state.complete_bet_or_raise_to(100)
        state.complete_bet_or_raise_to(125)
        state.check_or_call()
        state.complete_bet_or_raise_to(200)
        state.check_or_call()

        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.checking_or_calling_amount, 100)
        self.assertTrue(state.can_complete_bet_or_raise_to(300))

    def test_short_all_ins_that_add_up_to_a_full_raise_stay_reopened(
            self,
    ) -> None:
        # +84, +76 and +15 are all short, but a player who called 100 before
        # them faces 175, which is more than a full raise of 100.
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (50, 100),
            100,
            (196, 275, 5036, 184, 260, 1039),
            6,
        )

        state.check_or_call()
        state.complete_bet_or_raise_to(184)
        state.complete_bet_or_raise_to(260)
        state.check_or_call()
        state.check_or_call()
        state.complete_bet_or_raise_to(275)

        self.assertEqual(state.actor_index, 2)
        self.assertEqual(state.checking_or_calling_amount, 175)
        self.assertTrue(state.can_complete_bet_or_raise_to(375))

    def test_short_all_in_after_calling_a_short_first_raise(self) -> None:
        for game in (NoLimitTexasHoldem, PotLimitOmahaHoldem):
            with self.subTest(game=game):
                state = game.create_state(
                    tuple(Automation),
                    True,
                    0,
                    (50, 100),
                    100,
                    (251, 5000, 157, 5000, 5000),
                    5,
                )

                state.complete_bet_or_raise_to(157)
                state.check_or_call()
                state.fold()
                state.complete_bet_or_raise_to(251)
                state.check_or_call()

                self.assertEqual(state.actor_index, 3)
                self.assertEqual(state.checking_or_calling_amount, 94)
                self.assertIsNone(
                    state.min_completion_betting_or_raising_to_amount,
                )
                self.assertFalse(state.can_complete_bet_or_raise_to(351))

    def test_all_in_showdown_muck(self) -> None:
        for order in ((1, 2), (2, 1)):
            state = NoLimitTexasHoldem.create_state(
                (
                    Automation.ANTE_POSTING,
                    Automation.BET_COLLECTION,
                    Automation.BLIND_OR_STRADDLE_POSTING,
                    Automation.RUNOUT_COUNT_SELECTION,
                    Automation.HAND_KILLING,
                    Automation.CHIPS_PUSHING,
                    Automation.CHIPS_PULLING,
                ),
                True,
                0,
                (1, 2),
                2,
                (100, 30, 200),
                3,
                mode=Mode.CASH_GAME,
            )

            state.deal_hole('AcKc')
            state.deal_hole('QcJc')
            state.deal_hole('Tc9c')

            state.complete_bet_or_raise_to(50)
            state.check_or_call()
            state.check_or_call()
            state.burn_card('??')
            state.deal_board('AsKsQs')
            state.check_or_call()
            state.complete_bet_or_raise_to(20)
            state.fold()

            for i in order:
                state.show_or_muck_hole_cards(i == 2, i)

            self.assertTrue(state.can_burn_card())
            state.burn_card('??')
            self.assertTrue(state.can_deal_board())
            state.deal_board('2c')
            self.assertTrue(state.can_burn_card())
            state.burn_card('??')
            self.assertTrue(state.can_deal_board())
            state.deal_board('3d')
            self.assertFalse(state.status)
            self.assertEqual(state.stacks, [50, 0, 280])

    def test_half_bet_all_in(self) -> None:
        state = FixedLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (5, 10),
            10,
            20,
            (200, 25, 200, 200),
            4,
        )

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.complete_bet_or_raise_to(10)
        state.complete_bet_or_raise_to(15)
        state.check_or_call()
        state.check_or_call()
        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.checking_or_calling_amount, 5)
        self.assertTrue(state.can_complete_bet_or_raise_to())

        state = FixedLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (5, 10),
            10,
            20,
            (200, 24, 200, 200),
            4,
        )

        state.check_or_call()
        state.check_or_call()
        state.check_or_call()
        state.check_or_call()

        state.complete_bet_or_raise_to(10)
        state.complete_bet_or_raise_to(14)
        state.check_or_call()
        state.check_or_call()
        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.checking_or_calling_amount, 4)
        self.assertFalse(state.can_complete_bet_or_raise_to())

    def test_cumulative_short_all_ins(self) -> None:
        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (50, 100),
            100,
            (10000, 600, 10000, 420, 520),
            5,
        )

        state.complete_bet_or_raise_to(300)
        state.complete_bet_or_raise_to(420)
        state.complete_bet_or_raise_to(520)
        state.check_or_call()
        state.check_or_call()
        self.assertEqual(state.actor_index, 2)
        self.assertEqual(state.checking_or_calling_amount, 220)
        self.assertTrue(state.can_complete_bet_or_raise_to())

        state = NoLimitTexasHoldem.create_state(
            tuple(Automation),
            True,
            0,
            (50, 100),
            100,
            (10000, 600, 10000, 420, 520),
            5,
        )

        state.complete_bet_or_raise_to(300)
        state.complete_bet_or_raise_to(420)
        state.complete_bet_or_raise_to(520)
        state.check_or_call()
        state.complete_bet_or_raise_to(600)
        self.assertEqual(state.actor_index, 2)
        self.assertEqual(state.checking_or_calling_amount, 300)
        self.assertTrue(state.can_complete_bet_or_raise_to())
        self.assertEqual(
            state.min_completion_betting_or_raising_to_amount,
            800,
        )

        state.check_or_call()
        self.assertEqual(state.actor_index, 0)
        self.assertEqual(state.checking_or_calling_amount, 80)
        self.assertFalse(state.can_complete_bet_or_raise_to())

    def test_call_between_short_all_ins(self) -> None:
        for game in (NoLimitTexasHoldem, PotLimitOmahaHoldem):
            with self.subTest(game=game):
                state = game.create_state(
                    tuple(Automation),
                    True,
                    0,
                    (50, 100),
                    100,
                    (240, 5000, 160, 5000, 200, 220),
                    6,
                )

                state.complete_bet_or_raise_to(160)
                state.check_or_call()
                state.complete_bet_or_raise_to(200)
                state.complete_bet_or_raise_to(220)
                state.complete_bet_or_raise_to(240)
                state.check_or_call()

                # The first 60 was already included in this player's call.
                self.assertEqual(state.actor_index, 3)
                self.assertEqual(state.checking_or_calling_amount, 80)
                self.assertFalse(state.can_complete_bet_or_raise_to())
                self.assertRaises(ValueError, state.complete_bet_or_raise_to)


if __name__ == '__main__':
    main()  # pragma: no cover
