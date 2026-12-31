""":mod:`pokerkit.tests.test_notation` implements unit tests for
notation related tools on PokerKit.
"""

from tomllib import loads
from unittest import TestCase, main
from warnings import catch_warnings, resetwarnings, simplefilter

from pokerkit.games import (
    FixedLimitTexasHoldem,
    NoLimitTexasHoldem,
)
from pokerkit.notation import HandHistory
from pokerkit.state import Automation, BoardDealing, HoleDealing


class HandHistoryTestCase(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        simplefilter('ignore')

    @classmethod
    def tearDownClass(cls) -> None:
        resetwarnings()

    def test_pokerstars_time_zone(self) -> None:
        with catch_warnings(action='error'):
            hh, = HandHistory.from_pokerstars(
                """PokerStars Hand #1: Hold'em No Limit ($1/$2 USD) \
- 2024/03/04 20:15:00 ET
Table 'Example' 2-max Seat #1 is the button
Seat 1: Alice ($200 in chips)
Seat 2: Bob ($200 in chips)
Alice: posts small blind $1
Bob: posts big blind $2
*** HOLE CARDS ***
Alice: folds
""",
                error_status=True,
            )

            self.assertEqual(hh.time_zone, 'ET')
            self.assertEqual(HandHistory.loads(hh.dumps()).time_zone, 'ET')

    def test_ante_trimming_status(self) -> None:
        for ante_trimming_status, stacks in (
                (True, [6, 6, 0]),
                (False, [8, 4, 0]),
        ):
            game = NoLimitTexasHoldem(
                (
                    Automation.ANTE_POSTING,
                    Automation.BET_COLLECTION,
                    Automation.BLIND_OR_STRADDLE_POSTING,
                    Automation.HOLE_CARDS_SHOWING_OR_MUCKING,
                    Automation.HAND_KILLING,
                    Automation.CHIPS_PUSHING,
                    Automation.CHIPS_PULLING,
                ),
                ante_trimming_status,
                3,
                (1, 2),
                2,
            )
            state = game((2, 5, 5), 3)

            state.deal_hole('AcAd')
            state.deal_hole('KcKd')
            state.deal_hole('QcQd')

            while state.actor_index is not None:
                state.check_or_call()

            state.burn_card('??')
            state.deal_board('2h3h7s')
            state.burn_card('??')
            state.deal_board('8s')
            state.burn_card('??')
            state.deal_board('9s')

            self.assertFalse(state.status)
            self.assertEqual(state.stacks, stacks)

            hh = HandHistory.from_game_state(game, state)

            self.assertEqual(hh.ante_trimming_status, ante_trimming_status)

            hh = HandHistory.loads(hh.dumps())

            self.assertEqual(tuple(hh)[-1].stacks, stacks)

    def test_user_fields(self) -> None:
        game = FixedLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (1, 2),
            2,
            4,
        )
        state = game(200, 5)

        state.deal_hole('????')
        state.deal_hole('????')
        state.deal_hole('????')
        state.deal_hole('????')
        state.deal_hole('????')
        state.fold()
        state.fold()
        state.fold()
        state.fold()

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(game, state)
        hh.user_defined_fields['key'] = 'value'
        hh.user_defined_fields['_key'] = '_value'

        self.assertEqual(loads(hh.dumps()).get('key'), 'value')
        self.assertEqual(loads(hh.dumps()).get('_key'), '_value')

        hh = HandHistory.loads(hh.dumps())

        self.assertEqual(hh.user_defined_fields.get('key'), 'value')
        self.assertEqual(hh.user_defined_fields.get('_key'), '_value')
        self.assertEqual(loads(hh.dumps()).get('key'), 'value')
        self.assertEqual(loads(hh.dumps()).get('_key'), '_value')

    def test_to_acpc_protocol_full(self) -> None:
        game: FixedLimitTexasHoldem | NoLimitTexasHoldem = (
            FixedLimitTexasHoldem(
                (
                    Automation.ANTE_POSTING,
                    Automation.BET_COLLECTION,
                    Automation.BLIND_OR_STRADDLE_POSTING,
                    Automation.HAND_KILLING,
                    Automation.CHIPS_PUSHING,
                    Automation.CHIPS_PULLING,
                ),
                True,
                0,
                (50, 100),
                100,
                200,
            )
        )
        state = game(20000, 2)

        state.deal_hole('TdAs')
        state.deal_hole('????')
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('2c8c3h')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('9c')
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Kh')
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.show_or_muck_hole_cards('8hTc')
        state.show_or_muck_hole_cards('TdAs')

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 0)),
            [
                ('S->', 'MATCHSTATE:0:0::TdAs|\r\n'),
                ('S->', 'MATCHSTATE:0:0:r:TdAs|\r\n'),
                ('<-C', 'MATCHSTATE:0:0:r:TdAs|:r\r\n'),
                ('S->', 'MATCHSTATE:0:0:rr:TdAs|\r\n'),
                ('S->', 'MATCHSTATE:0:0:rrc/:TdAs|/2c8c3h\r\n'),
                ('<-C', 'MATCHSTATE:0:0:rrc/:TdAs|/2c8c3h:r\r\n'),
                ('S->', 'MATCHSTATE:0:0:rrc/r:TdAs|/2c8c3h\r\n'),
                ('S->', 'MATCHSTATE:0:0:rrc/rc/:TdAs|/2c8c3h/9c\r\n'),
                ('<-C', 'MATCHSTATE:0:0:rrc/rc/:TdAs|/2c8c3h/9c:c\r\n'),
                ('S->', 'MATCHSTATE:0:0:rrc/rc/c:TdAs|/2c8c3h/9c\r\n'),
                ('S->', 'MATCHSTATE:0:0:rrc/rc/cr:TdAs|/2c8c3h/9c\r\n'),
                ('<-C', 'MATCHSTATE:0:0:rrc/rc/cr:TdAs|/2c8c3h/9c:c\r\n'),
                ('S->', 'MATCHSTATE:0:0:rrc/rc/crc/:TdAs|/2c8c3h/9c/Kh\r\n'),
                ('<-C', 'MATCHSTATE:0:0:rrc/rc/crc/:TdAs|/2c8c3h/9c/Kh:c\r\n'),
                ('S->', 'MATCHSTATE:0:0:rrc/rc/crc/c:TdAs|/2c8c3h/9c/Kh\r\n'),
                ('S->', 'MATCHSTATE:0:0:rrc/rc/crc/cr:TdAs|/2c8c3h/9c/Kh\r\n'),
                (
                    '<-C',
                    'MATCHSTATE:0:0:rrc/rc/crc/cr:TdAs|/2c8c3h/9c/Kh:c\r\n',
                ),
                (
                    'S->',
                    'MATCHSTATE:0:0:rrc/rc/crc/crc:TdAs|8hTc/2c8c3h/9c/Kh\r\n',
                ),
            ],
        )

        game = FixedLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (50, 100),
            100,
            200,
        )
        state = game(20000, 2)

        state.deal_hole('????')
        state.deal_hole('Qd7c')
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('2h8h5c')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Th')
        state.complete_bet_or_raise_to()
        state.fold()

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(1, 1)),
            [
                ('S->', 'MATCHSTATE:1:1::|Qd7c\r\n'),
                ('<-C', 'MATCHSTATE:1:1::|Qd7c:r\r\n'),
                ('S->', 'MATCHSTATE:1:1:r:|Qd7c\r\n'),
                ('S->', 'MATCHSTATE:1:1:rr:|Qd7c\r\n'),
                ('<-C', 'MATCHSTATE:1:1:rr:|Qd7c:c\r\n'),
                ('S->', 'MATCHSTATE:1:1:rrc/:|Qd7c/2h8h5c\r\n'),
                ('S->', 'MATCHSTATE:1:1:rrc/r:|Qd7c/2h8h5c\r\n'),
                ('<-C', 'MATCHSTATE:1:1:rrc/r:|Qd7c/2h8h5c:c\r\n'),
                ('S->', 'MATCHSTATE:1:1:rrc/rc/:|Qd7c/2h8h5c/Th\r\n'),
                ('S->', 'MATCHSTATE:1:1:rrc/rc/r:|Qd7c/2h8h5c/Th\r\n'),
                ('<-C', 'MATCHSTATE:1:1:rrc/rc/r:|Qd7c/2h8h5c/Th:f\r\n'),
                ('S->', 'MATCHSTATE:1:1:rrc/rc/rf:|Qd7c/2h8h5c/Th\r\n'),
            ],
        )

        game = FixedLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (50, 100),
            100,
            200,
        )
        state = game(20000, 2)

        state.deal_hole('9d7s')
        state.deal_hole('????')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('5d2cJc')
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('3d')
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.fold()

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 2)),
            [
                ('S->', 'MATCHSTATE:0:2::9d7s|\r\n'),
                ('S->', 'MATCHSTATE:0:2:r:9d7s|\r\n'),
                ('<-C', 'MATCHSTATE:0:2:r:9d7s|:c\r\n'),
                ('S->', 'MATCHSTATE:0:2:rc/:9d7s|/5d2cJc\r\n'),
                ('<-C', 'MATCHSTATE:0:2:rc/:9d7s|/5d2cJc:c\r\n'),
                ('S->', 'MATCHSTATE:0:2:rc/c:9d7s|/5d2cJc\r\n'),
                ('S->', 'MATCHSTATE:0:2:rc/cc/:9d7s|/5d2cJc/3d\r\n'),
                ('<-C', 'MATCHSTATE:0:2:rc/cc/:9d7s|/5d2cJc/3d:c\r\n'),
                ('S->', 'MATCHSTATE:0:2:rc/cc/c:9d7s|/5d2cJc/3d\r\n'),
                ('S->', 'MATCHSTATE:0:2:rc/cc/cr:9d7s|/5d2cJc/3d\r\n'),
                ('<-C', 'MATCHSTATE:0:2:rc/cc/cr:9d7s|/5d2cJc/3d:f\r\n'),
                ('S->', 'MATCHSTATE:0:2:rc/cc/crf:9d7s|/5d2cJc/3d\r\n'),
            ],
        )

        game = NoLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (50, 100),
            100,
        )
        state = game(20000, 2)

        state.deal_hole('9s8h')
        state.deal_hole('????')
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('8c8d5c')
        state.complete_bet_or_raise_to(150)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('6s')
        state.complete_bet_or_raise_to(250)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('2d')
        state.complete_bet_or_raise_to(750)
        state.check_or_call()
        state.show_or_muck_hole_cards('9s8h')
        state.show_or_muck_hole_cards('9c6h')

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 30)),
            [
                ('S->', 'MATCHSTATE:0:30::9s8h|\r\n'),
                ('S->', 'MATCHSTATE:0:30:c:9s8h|\r\n'),
                ('<-C', 'MATCHSTATE:0:30:c:9s8h|:c\r\n'),
                ('S->', 'MATCHSTATE:0:30:cc/:9s8h|/8c8d5c\r\n'),
                ('<-C', 'MATCHSTATE:0:30:cc/:9s8h|/8c8d5c:r250\r\n'),
                ('S->', 'MATCHSTATE:0:30:cc/r250:9s8h|/8c8d5c\r\n'),
                ('S->', 'MATCHSTATE:0:30:cc/r250c/:9s8h|/8c8d5c/6s\r\n'),
                ('<-C', 'MATCHSTATE:0:30:cc/r250c/:9s8h|/8c8d5c/6s:r500\r\n'),
                ('S->', 'MATCHSTATE:0:30:cc/r250c/r500:9s8h|/8c8d5c/6s\r\n'),
                (
                    'S->',
                    'MATCHSTATE:0:30:cc/r250c/r500c/:9s8h|/8c8d5c/6s/2d\r\n',
                ),
                (
                    '<-C',
                    (
                        'MATCHSTATE'
                        ':0'
                        ':30'
                        ':cc/r250c/r500c/'
                        ':9s8h|/8c8d5c/6s/2d:r1250'
                        '\r\n'
                    ),
                ),
                (
                    'S->',
                    (
                        'MATCHSTATE'
                        ':0'
                        ':30'
                        ':cc/r250c/r500c/r1250'
                        ':9s8h|/8c8d5c/6s/2d'
                        '\r\n'
                    ),
                ),
                (
                    'S->',
                    (
                        'MATCHSTATE'
                        ':0'
                        ':30'
                        ':cc/r250c/r500c/r1250c'
                        ':9s8h|9c6h/8c8d5c/6s/2d'
                        '\r\n'
                    ),
                ),
            ],
        )

        game = NoLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (50, 100),
            100,
        )
        state = game(20000, 2)

        state.deal_hole('????')
        state.deal_hole('JdTc')
        state.complete_bet_or_raise_to(300)
        state.complete_bet_or_raise_to(900)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('6dJc9c')
        state.complete_bet_or_raise_to(900)
        state.complete_bet_or_raise_to(2700)
        state.complete_bet_or_raise_to(8100)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Kh')
        state.complete_bet_or_raise_to(11000)
        state.check_or_call()
        state.show_or_muck_hole_cards('KsJs')
        state.show_or_muck_hole_cards('JdTc')
        state.burn_card('??')
        state.deal_board('Qc')

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(1, 31)),
            [
                ('S->', 'MATCHSTATE:1:31::|JdTc\r\n'),
                ('<-C', 'MATCHSTATE:1:31::|JdTc:r300\r\n'),
                ('S->', 'MATCHSTATE:1:31:r300:|JdTc\r\n'),
                ('S->', 'MATCHSTATE:1:31:r300r900:|JdTc\r\n'),
                ('<-C', 'MATCHSTATE:1:31:r300r900:|JdTc:c\r\n'),
                ('S->', 'MATCHSTATE:1:31:r300r900c/:|JdTc/6dJc9c\r\n'),
                ('S->', 'MATCHSTATE:1:31:r300r900c/r1800:|JdTc/6dJc9c\r\n'),
                (
                    '<-C',
                    'MATCHSTATE:1:31:r300r900c/r1800:|JdTc/6dJc9c:r3600\r\n',
                ),
                (
                    'S->',
                    'MATCHSTATE:1:31:r300r900c/r1800r3600:|JdTc/6dJc9c\r\n',
                ),
                (
                    'S->',
                    (
                        'MATCHSTATE'
                        ':1'
                        ':31'
                        ':r300r900c/r1800r3600r9000'
                        ':|JdTc/6dJc9c'
                        '\r\n'
                    ),
                ),
                (
                    '<-C',
                    (
                        'MATCHSTATE'
                        ':1'
                        ':31'
                        ':r300r900c/r1800r3600r9000'
                        ':|JdTc/6dJc9c:c'
                        '\r\n'
                    ),
                ),
                (
                    'S->',
                    (
                        'MATCHSTATE'
                        ':1'
                        ':31'
                        ':r300r900c/r1800r3600r9000c/'
                        ':|JdTc/6dJc9c/Kh'
                        '\r\n'
                    ),
                ),
                (
                    'S->',
                    (
                        'MATCHSTATE'
                        ':1'
                        ':31'
                        ':r300r900c/r1800r3600r9000c/r20000'
                        ':|JdTc/6dJc9c/Kh'
                        '\r\n'
                    ),
                ),
                (
                    '<-C',
                    (
                        'MATCHSTATE'
                        ':1'
                        ':31'
                        ':r300r900c/r1800r3600r9000c/r20000'
                        ':|JdTc/6dJc9c/Kh:c'
                        '\r\n'
                    ),
                ),
                (
                    'S->',
                    (
                        'MATCHSTATE'
                        ':1'
                        ':31'
                        ':r300r900c/r1800r3600r9000c/r20000c/'
                        ':KsJs|JdTc/6dJc9c/Kh/Qc'
                        '\r\n'
                    ),
                ),
            ],
        )

        game = FixedLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (50, 100),
            100,
            200,
        )
        state = game(20000, 3)

        state.deal_hole('????')
        state.deal_hole('????')
        state.deal_hole('AsTs')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('4cJh8h')
        state.complete_bet_or_raise_to()
        state.fold()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Kd')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('8c')
        state.complete_bet_or_raise_to()
        state.fold()

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(2, 55)),
            [
                ('S->', 'MATCHSTATE:2:55::||AsTs\r\n'),
                ('<-C', 'MATCHSTATE:2:55::||AsTs:r\r\n'),
                ('S->', 'MATCHSTATE:2:55:r:||AsTs\r\n'),
                ('S->', 'MATCHSTATE:2:55:rc:||AsTs\r\n'),
                ('S->', 'MATCHSTATE:2:55:rcc/:||AsTs/4cJh8h\r\n'),
                ('S->', 'MATCHSTATE:2:55:rcc/r:||AsTs/4cJh8h\r\n'),
                ('S->', 'MATCHSTATE:2:55:rcc/rf:||AsTs/4cJh8h\r\n'),
                ('<-C', 'MATCHSTATE:2:55:rcc/rf:||AsTs/4cJh8h:c\r\n'),
                ('S->', 'MATCHSTATE:2:55:rcc/rfc/:||AsTs/4cJh8h/Kd\r\n'),
                ('S->', 'MATCHSTATE:2:55:rcc/rfc/r:||AsTs/4cJh8h/Kd\r\n'),
                ('<-C', 'MATCHSTATE:2:55:rcc/rfc/r:||AsTs/4cJh8h/Kd:c\r\n'),
                ('S->', 'MATCHSTATE:2:55:rcc/rfc/rc/:||AsTs/4cJh8h/Kd/8c\r\n'),
                (
                    'S->',
                    'MATCHSTATE:2:55:rcc/rfc/rc/r:||AsTs/4cJh8h/Kd/8c\r\n',
                ),
                (
                    '<-C',
                    'MATCHSTATE:2:55:rcc/rfc/rc/r:||AsTs/4cJh8h/Kd/8c:f\r\n',
                ),
                (
                    'S->',
                    'MATCHSTATE:2:55:rcc/rfc/rc/rf:||AsTs/4cJh8h/Kd/8c\r\n',
                ),
            ],
        )

        game = FixedLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (50, 100),
            100,
            200,
        )
        state = game(20000, 3)

        state.deal_hole('Ad6h')
        state.deal_hole('????')
        state.deal_hole('????')
        state.check_or_call()
        state.complete_bet_or_raise_to()
        state.fold()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('TsKd7h')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Kh')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('6d')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.show_or_muck_hole_cards('Ad6h')
        state.show_or_muck_hole_cards('Td2h')

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 90)),
            [
                ('S->', 'MATCHSTATE:0:90::Ad6h||\r\n'),
                ('S->', 'MATCHSTATE:0:90:c:Ad6h||\r\n'),
                ('<-C', 'MATCHSTATE:0:90:c:Ad6h||:r\r\n'),
                ('S->', 'MATCHSTATE:0:90:cr:Ad6h||\r\n'),
                ('S->', 'MATCHSTATE:0:90:crf:Ad6h||\r\n'),
                ('S->', 'MATCHSTATE:0:90:crfc/:Ad6h||/TsKd7h\r\n'),
                ('<-C', 'MATCHSTATE:0:90:crfc/:Ad6h||/TsKd7h:r\r\n'),
                ('S->', 'MATCHSTATE:0:90:crfc/r:Ad6h||/TsKd7h\r\n'),
                ('S->', 'MATCHSTATE:0:90:crfc/rc/:Ad6h||/TsKd7h/Kh\r\n'),
                ('<-C', 'MATCHSTATE:0:90:crfc/rc/:Ad6h||/TsKd7h/Kh:r\r\n'),
                ('S->', 'MATCHSTATE:0:90:crfc/rc/r:Ad6h||/TsKd7h/Kh\r\n'),
                ('S->', 'MATCHSTATE:0:90:crfc/rc/rc/:Ad6h||/TsKd7h/Kh/6d\r\n'),
                (
                    '<-C',
                    'MATCHSTATE:0:90:crfc/rc/rc/:Ad6h||/TsKd7h/Kh/6d:r\r\n',
                ),
                (
                    'S->',
                    'MATCHSTATE:0:90:crfc/rc/rc/r:Ad6h||/TsKd7h/Kh/6d\r\n',
                ),
                (
                    'S->',
                    (
                        'MATCHSTATE'
                        ':0'
                        ':90'
                        ':crfc/rc/rc/rc'
                        ':Ad6h||Td2h/TsKd7h/Kh/6d'
                        '\r\n'
                    ),
                ),
            ],
        )

    def test_to_acpc_protocol_partial(self) -> None:
        interactions = [
            ('S->', 'MATCHSTATE:0:0::TdAs|\r\n'),
            ('S->', 'MATCHSTATE:0:0:r:TdAs|\r\n'),
            ('<-C', 'MATCHSTATE:0:0:r:TdAs|:r\r\n'),
            ('S->', 'MATCHSTATE:0:0:rr:TdAs|\r\n'),
            ('S->', 'MATCHSTATE:0:0:rrc/:TdAs|/2c8c3h\r\n'),
            ('<-C', 'MATCHSTATE:0:0:rrc/:TdAs|/2c8c3h:r\r\n'),
            ('S->', 'MATCHSTATE:0:0:rrc/r:TdAs|/2c8c3h\r\n'),
            ('S->', 'MATCHSTATE:0:0:rrc/rc/:TdAs|/2c8c3h/9c\r\n'),
            ('<-C', 'MATCHSTATE:0:0:rrc/rc/:TdAs|/2c8c3h/9c:c\r\n'),
            ('S->', 'MATCHSTATE:0:0:rrc/rc/c:TdAs|/2c8c3h/9c\r\n'),
            ('S->', 'MATCHSTATE:0:0:rrc/rc/cr:TdAs|/2c8c3h/9c\r\n'),
            ('<-C', 'MATCHSTATE:0:0:rrc/rc/cr:TdAs|/2c8c3h/9c:c\r\n'),
            ('S->', 'MATCHSTATE:0:0:rrc/rc/crc/:TdAs|/2c8c3h/9c/Kh\r\n'),
            ('<-C', 'MATCHSTATE:0:0:rrc/rc/crc/:TdAs|/2c8c3h/9c/Kh:c\r\n'),
            ('S->', 'MATCHSTATE:0:0:rrc/rc/crc/c:TdAs|/2c8c3h/9c/Kh\r\n'),
            ('S->', 'MATCHSTATE:0:0:rrc/rc/crc/cr:TdAs|/2c8c3h/9c/Kh\r\n'),
            ('<-C', 'MATCHSTATE:0:0:rrc/rc/crc/cr:TdAs|/2c8c3h/9c/Kh:c\r\n'),
            (
                'S->',
                'MATCHSTATE:0:0:rrc/rc/crc/crc:TdAs|8hTc/2c8c3h/9c/Kh\r\n',
            ),
        ]
        game = FixedLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
                Automation.HAND_KILLING,
                Automation.CHIPS_PUSHING,
                Automation.CHIPS_PULLING,
            ),
            True,
            0,
            (50, 100),
            100,
            200,
        )
        state = game(20000, 2)

        state.deal_hole('TdAs')
        state.deal_hole('????')
        state.complete_bet_or_raise_to()
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('2c8c3h')
        state.complete_bet_or_raise_to()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('9c')
        state.check_or_call()
        state.complete_bet_or_raise_to()

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 0)),
            interactions[:-7],
        )

        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Kh')

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 0)),
            interactions[:-5],
        )

        state.check_or_call()

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 0)),
            interactions[:-3],
        )

        state.complete_bet_or_raise_to()

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 0)),
            interactions[:-2],
        )

        state.check_or_call()
        state.show_or_muck_hole_cards('8hTc')
        state.show_or_muck_hole_cards('TdAs')

        hh = HandHistory.from_game_state(game, state)

        self.assertEqual(
            list(hh.to_acpc_protocol(0, 0)),
            interactions,
        )

    def test_to_pluribus_protocol(self) -> None:
        game = NoLimitTexasHoldem(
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
            (50, 100),
            100,
        )
        state = game(10000, 6)

        state.deal_hole('8d5h')
        state.deal_hole('6sTs')
        state.deal_hole('4d9h')
        state.deal_hole('7c7d')
        state.deal_hole('4sQc')
        state.deal_hole('KhKc')
        state.fold()
        state.complete_bet_or_raise_to(225)
        state.fold()
        state.complete_bet_or_raise_to(700)
        state.fold()
        state.fold()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('4c2s7h')
        state.check_or_call()
        state.complete_bet_or_raise_to(555)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Js')
        state.check_or_call()
        state.complete_bet_or_raise_to(1750)
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('2h')
        state.check_or_call()
        state.complete_bet_or_raise_to(6995)
        state.check_or_call()

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(
            game,
            state,
            players=[
                'Hattori',
                'MrBlue',
                'Pluribus',
                'Budd',
                'MrWhite',
                'MrOrange',
            ],
        )

        self.assertEqual(
            hh.to_pluribus_protocol(33),
            (
                'STATE'
                ':33'
                ':fr225fr700ffc/cr1255c/cr3005c/cr10000c'
                ':8d5h|6sTs|4d9h|7c7d|4sQc|KhKc/4c2s7h/Js/2h'
                ':-50|-100|0|10150|0|-10000'
                ':Hattori|MrBlue|Pluribus|Budd|MrWhite|MrOrange'
            ),
        )

        game = NoLimitTexasHoldem(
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
            (50, 100),
            100,
        )
        state = game(10000, 6)

        state.deal_hole('4sAd')
        state.deal_hole('3h6d')
        state.deal_hole('9hJd')
        state.deal_hole('7s7d')
        state.deal_hole('KhTd')
        state.deal_hole('Tc4d')
        state.fold()
        state.complete_bet_or_raise_to(200)
        state.fold()
        state.fold()
        state.fold()
        state.fold()

        self.assertFalse(state.status)

        hh = HandHistory.from_game_state(
            game,
            state,
            players=[
                'MrOrange',
                'Hattori',
                'MrBlue',
                'Pluribus',
                'Budd',
                'MrWhite',
            ],
        )

        self.assertEqual(
            hh.to_pluribus_protocol(38),
            (
                'STATE'
                ':38'
                ':fr200ffff'
                ':4sAd|3h6d|9hJd|7s7d|KhTd|Tc4d'
                ':-50|-100|0|150|0|0'
                ':MrOrange|Hattori|MrBlue|Pluribus|Budd|MrWhite'
            ),
        )

    def test_from_pokerstars_short_big_blind(self) -> None:
        # The big blind can only post 40. The other players still
        # have to call 150 or raise to at least 300.
        for action, call, amount in (
                ('calls 150', 75, 150),
                ('raises 150 to 300', 225, 300),
        ):
            with self.subTest(action=action):
                hh, = HandHistory.from_pokerstars(
                    f"""PokerStars Hand #1: Tournament #2, $10+$1 USD \
Hold'em No Limit - Level V (75/150)
Table '2 1' 9-max Seat #1 is the button
Seat 1: Alice (2000 in chips)
Seat 2: Bob (2500 in chips)
Seat 3: Carol (40 in chips)
Bob: posts small blind 75
Carol: posts big blind 40 and is all-in
*** HOLE CARDS ***
Alice: {action}
Bob: calls {call}
*** FLOP *** [Ah 7c 2d]
Bob: checks
Alice: checks
*** TURN *** [Ah 7c 2d] [8s]
Bob: checks
Alice: checks
*** RIVER *** [Ah 7c 2d 8s] [9s]
Bob: checks
Alice: checks
*** SHOW DOWN ***
Alice: shows [As Ac] (three of a kind, Aces)
Bob: shows [Kc Kd] (a pair of Kings)
Carol: shows [Qc Qd] (a pair of Queens)
""",
                    error_status=True,
                )

                self.assertEqual(hh.min_bet, 150)
                self.assertEqual(hh.blinds_or_straddles, [75, 150, 0])
                self.assertTrue(hh.full_blind_or_straddle_status)
                self.assertEqual(
                    tuple(HandHistory.loads(hh.dumps()))[-1].stacks,
                    [2500 - amount, 0, 2040 + amount],
                )

    def test_dealing_commentary(self) -> None:
        hh = HandHistory.loads(
            '''
variant = 'NT'
ante_trimming_status = true
antes = [0, 0]
blinds_or_straddles = [1, 2]
min_bet = 2
starting_stacks = [200, 200]
actions = [
  'd dh p1 AcAs # pocket aces',
  'd dh p2 7h6h',
  'p2 cc',
  'p1 cc',
  'd db Jc3d5c # flop',
  'p1 cc',
  'p2 cc',
]
''',
        )
        operations = tuple(hh)[-1].operations
        hole_dealings = [
            operation for operation in operations
            if isinstance(operation, HoleDealing)
        ]
        board_dealings = [
            operation for operation in operations
            if isinstance(operation, BoardDealing)
        ]

        self.assertEqual(hole_dealings[0].commentary, 'pocket aces')
        self.assertEqual(len(board_dealings), 1)
        self.assertEqual(board_dealings[0].commentary, 'flop')

    def test_from_game_state_dealing_commentary(self) -> None:
        game = NoLimitTexasHoldem(
            (
                Automation.ANTE_POSTING,
                Automation.BET_COLLECTION,
                Automation.BLIND_OR_STRADDLE_POSTING,
            ),
            True,
            0,
            (1, 2),
            2,
        )
        state = game(200, 2)

        state.deal_hole('Ac', 0)
        ace = state.deal_hole('As', 0, commentary='second ace')
        state.deal_hole('7h', 1)
        state.deal_hole('6h', 1)
        state.check_or_call()
        state.check_or_call()
        state.burn_card('??')
        state.deal_board('Jc')
        middle = state.deal_board('3d', commentary='middle card')
        state.deal_board('5c')

        for compress in (False, True):
            with self.subTest(compression_status=compress):
                hh = HandHistory.from_game_state(game, state, compress)
                plain = ['d dh p2 7h6h'] if compress else [
                    'd dh p2 7h',
                    'd dh p2 6h',
                ]

                self.assertEqual(
                    hh.actions,
                    [
                        'd dh p1 Ac',
                        'd dh p1 As # second ace',
                        *plain,
                        'p2 cc',
                        'p1 cc',
                        'd db Jc',
                        'd db 3d # middle card',
                        'd db 5c',
                    ],
                )

                replay = tuple(HandHistory.loads(hh.dumps()))[-1]

                self.assertEqual(
                    [op for op in replay.operations if op.commentary],
                    [ace, middle],
                )

    def test_from_pokerstars_antes(self) -> None:
        # An all-in for the whole stack, after the ante.
        hh, = HandHistory.from_pokerstars(
            """PokerStars Hand #1: Tournament #2, $2.00+$2.00+$0.40 USD \
Hold'em No Limit - Level XVIII (300/600) - 2016/07/29 16:25:05 ET
Table '2 40' 9-max Seat #3 is the button
Seat 1: Alice (22844 in chips)
Seat 2: Bob (8240 in chips)
Seat 3: Carol (8185 in chips)
Seat 4: Dan (17912 in chips)
Seat 5: Erin (50289 in chips)
Alice: posts the ante 90
Bob: posts the ante 90
Carol: posts the ante 90
Dan: posts the ante 90
Erin: posts the ante 90
Dan: posts small blind 300
Erin: posts big blind 600
*** HOLE CARDS ***
Dealt to Bob [Jd Ac]
Alice: raises 600 to 1200
Bob: raises 6950 to 8150 and is all-in
Carol: folds
Dan: folds
Erin: folds
Alice: calls 6950
*** FLOP *** [7h 2h 5s]
*** TURN *** [7h 2h 5s] [5d]
*** RIVER *** [7h 2h 5s 5d] [4d]
*** SHOW DOWN ***
Alice: shows [Qd Ah] (a pair of Fives)
Bob: shows [Jd Ac] (a pair of Fives - lower kicker)
Alice collected 17650 from pot
*** SUMMARY ***
Total pot 17650 | Rake 0
""",
            error_status=True,
        )

        self.assertEqual(
            hh.players,
            ['Dan', 'Erin', 'Alice', 'Bob', 'Carol'],
        )
        self.assertEqual(hh.antes, [90] * 5)
        self.assertTrue(hh.ante_trimming_status)
        self.assertEqual(
            tuple(hh)[-1].stacks,
            [17522, 49599, 22844 - 8240 + 17650, 0, 8095],
        )

    def test_from_pokerstars_short_ante(self) -> None:
        # The last chips of Alice are less than the ante. She may only
        # win that much of the antes of the others.
        hh, = HandHistory.from_pokerstars(
            """PokerStars Hand #1: Tournament #2, $10+$1 USD \
Hold'em No Limit - Level V (75/150) - 2024/03/04 20:15:00 ET
Table '2 1' 9-max Seat #1 is the button
Seat 1: Alice (15 in chips)
Seat 2: Bob (2500 in chips)
Seat 3: Carol (4000 in chips)
Alice: posts the ante 15 and is all-in
Bob: posts the ante 20
Carol: posts the ante 20
Bob: posts small blind 75
Carol: posts big blind 150
*** HOLE CARDS ***
Bob: calls 75
Carol: checks
*** FLOP *** [Ah 7c 2d]
Bob: checks
Carol: checks
*** TURN *** [Ah 7c 2d] [8s]
Bob: checks
Carol: checks
*** RIVER *** [Ah 7c 2d 8s] [9s]
Bob: checks
Carol: checks
*** SHOW DOWN ***
Bob: shows [Kc Kd] (a pair of Kings)
Carol: shows [Qc Qd] (a pair of Queens)
Bob collected 310 from side pot
Alice: shows [As Ac] (three of a kind, Aces)
Alice collected 45 from main pot
*** SUMMARY ***
Total pot 355 Main pot 45. Side pot 310. | Rake 0
""",
            error_status=True,
        )

        self.assertEqual(hh.players, ['Bob', 'Carol', 'Alice'])
        self.assertEqual(hh.antes, [20, 20, 15])
        self.assertTrue(hh.ante_trimming_status)
        self.assertEqual(tuple(hh)[-1].stacks, [2640, 3830, 45])

    def test_from_pokerstars_non_uniform_antes(self) -> None:
        # Bob's larger ante stays in the pot when he folds.
        hh, = HandHistory.from_pokerstars(
            """PokerStars Hand #1: Tournament #2, $10+$1 USD \
Hold'em No Limit - Level IX (1,500/3,000)
Table '2 1' 9-max Seat #1 is the button
Seat 1: Alice (20,000 in chips)
Seat 2: Bob (20,000 in chips)
Seat 3: Carol (20,000 in chips)
Alice: posts the ante 1,000
Bob: posts the ante 2,000
Carol: posts the ante 1,000
Bob: posts small blind 1,500
Carol: posts big blind 3,000
*** HOLE CARDS ***
Alice: raises 3,000 to 6,000
Bob: folds
Carol: folds
""",
            error_status=True,
        )

        self.assertEqual(hh.antes, [2000, 1000, 1000])
        self.assertFalse(hh.ante_trimming_status)
        self.assertIn('p3 cbr 6000', hh.actions)
        self.assertEqual(tuple(hh)[-1].stacks, [16500, 16000, 27500])

    def test_from_pokerstars_small_and_big_blinds(self) -> None:
        # Carol missed both blinds. The big blind is a live bet, so she
        # may check. The small blind is dead.
        hh, = HandHistory.from_pokerstars(
            """PokerStars Hand #1: Hold'em No Limit ($1/$2 USD)
Table 'Pegasus' 6-max Seat #1 is the button
Seat 1: Dan ($200 in chips)
Seat 2: Alice ($200 in chips)
Seat 3: Bob ($200 in chips)
Seat 4: Carol ($200 in chips)
Alice: posts small blind $1
Bob: posts big blind $2
Carol: posts small & big blinds $3
*** HOLE CARDS ***
Carol: checks
Dan: calls $2
Alice: calls $1
Bob: checks
*** FLOP *** [3s Jd 4c]
Alice: bets $6
Bob: folds
Carol: folds
Dan: folds
Uncalled bet ($6) returned to Alice
Alice collected $9 from pot
*** SUMMARY ***
Total pot $9 | Rake $0
""",
            error_status=True,
        )

        self.assertEqual(hh.players, ['Alice', 'Bob', 'Carol', 'Dan'])
        self.assertEqual(hh.antes, [0, 0, 1, 0])
        self.assertEqual(hh.blinds_or_straddles, [1, 2, -2, 0])
        self.assertNotIn('ante_trimming_limit', hh.dumps())

        for hh in hh, HandHistory.loads(hh.dumps()):
            self.assertEqual(tuple(hh)[-1].stacks, [207, 198, 197, 198])

    def test_from_pokerstars_dead_small_blind(self) -> None:
        # Carol missed only the small blind. It is dead, so her all-in
        # is worth 398 and not 400.
        hh, = HandHistory.from_pokerstars(
            """PokerStars Hand #1: Hold'em No Limit ($2/$5 USD)
Table 'Sculptor' 6-max Seat #1 is the button
Seat 1: Dan ($387 in chips)
Seat 2: Alice ($140 in chips)
Seat 3: Bob ($552 in chips)
Seat 4: Carol ($400 in chips)
Alice: posts small blind $2
Bob: posts big blind $5
Carol: posts small blind $2
*** HOLE CARDS ***
Carol: raises $15 to $20
Dan: folds
Alice: folds
Bob: raises $532 to $552 and is all-in
Carol: calls $378 and is all-in
Uncalled bet ($154) returned to Bob
*** FLOP *** [5h Kd 7d]
*** TURN *** [5h Kd 7d] [Th]
*** RIVER *** [5h Kd 7d Th] [2h]
*** SHOW DOWN ***
Bob: shows [Jd Jh] (a pair of Jacks)
Carol: shows [Kh Ah] (a flush, Ace high)
Carol collected $800 from pot
*** SUMMARY ***
Total pot $800 | Rake $0
""",
            error_status=True,
        )

        self.assertEqual(hh.players, ['Alice', 'Bob', 'Carol', 'Dan'])
        self.assertEqual(hh.antes, [0, 0, 2, 0])
        self.assertEqual(hh.blinds_or_straddles, [2, 5, 0, 0])

        for hh in hh, HandHistory.loads(hh.dumps()):
            self.assertEqual(tuple(hh)[-1].stacks, [138, 154, 800, 387])

    def test_from_pokerstars_reordered_blinds(self) -> None:
        # Alice is the live small blind even when Bob's post comes first.
        hh, = HandHistory.from_pokerstars(
            """PokerStars Hand #1: Hold'em No Limit ($1/$2 USD)
Table 'Pegasus' 6-max Seat #1 is the button
Seat 1: Dan ($200 in chips)
Seat 2: Alice ($200 in chips)
Seat 3: Bob ($200 in chips)
Bob: posts big blind $2
Alice: posts small blind $1
*** HOLE CARDS ***
Dan: folds
Alice: folds
""",
            error_status=True,
        )

        self.assertEqual(hh.antes, [0, 0, 0])
        self.assertEqual(hh.blinds_or_straddles, [1, 2, 0])
        self.assertEqual(tuple(hh)[-1].stacks, [199, 201, 200])

    def test_from_pokerstars_quoted_blind_post(self) -> None:
        hh, = HandHistory.from_pokerstars(
            """PokerStars Hand #1: Hold'em No Limit ($1/$2 USD)
Table 'Pegasus' 2-max Seat #1 is the button
Seat 1: Alice ($200 in chips)
Seat 2: Bob ($200 in chips)
Alice: posts small blind $1
Bob: posts big blind $2
*** HOLE CARDS ***
Alice said, "Carol: posts small & big blinds $3"
Alice: folds
""",
            error_status=True,
        )

        self.assertEqual(hh.players, ['Bob', 'Alice'])
        self.assertEqual(hh.antes, [0, 0])
        self.assertEqual(tuple(hh)[-1].stacks, [201, 199])

    def test_from_pokerstars_short_ante_with_dead_blind(self) -> None:
        # Dan can win one chip from each ante plus Carol's dead blind.
        for post, action in (
                ('small blind $5', 'calls $10'),
                ('small & big blinds $15', 'checks'),
        ):
            with self.subTest(post=post):
                hh, = HandHistory.from_pokerstars(
                    f"""PokerStars Hand #1: Hold'em No Limit ($5/$10 USD)
Table 'Pegasus' 6-max Seat #1 is the button
Seat 1: Dan ($1 in chips)
Seat 2: Alice ($200 in chips)
Seat 3: Bob ($200 in chips)
Seat 4: Carol ($200 in chips)
Alice: posts the ante $2
Bob: posts the ante $2
Carol: posts the ante $2
Dan: posts the ante $1 and is all-in
Alice: posts small blind $5
Bob: posts big blind $10
Carol: posts {post}
*** HOLE CARDS ***
Carol: {action}
Alice: calls $5
Bob: checks
*** FLOP *** [Ah 7c 2d]
Alice: checks
Bob: checks
Carol: checks
*** TURN *** [Ah 7c 2d] [8s]
Alice: checks
Bob: checks
Carol: checks
*** RIVER *** [Ah 7c 2d 8s] [9s]
Alice: checks
Bob: checks
Carol: checks
*** SHOW DOWN ***
Alice: shows [Kc Kd] (a pair of Kings)
Bob: shows [Qc Qd] (a pair of Queens)
Carol: shows [Jc Jd] (a pair of Jacks)
Dan: shows [As Ac] (three of a kind, Aces)
Alice collected $33 from side pot
Dan collected $9 from main pot
""",
                    error_status=True,
                )

                self.assertEqual(hh.antes, [2, 2, 7, 1])

                for replay in hh, HandHistory.loads(hh.dumps()):
                    self.assertEqual(replay.ante_trimming_limit, 2)
                    self.assertEqual(
                        tuple(replay)[-1].stacks,
                        [221, 188, 183, 9],
                    )


if __name__ == '__main__':
    main()  # pragma: no cover
