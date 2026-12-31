=========
Changelog
=========

All notable changes to this project will be documented in this file.

Version 0.7.10 (Planned)
------------------------

**Bugfixes**

- Hand history parsers now preserve the time zone in ``HandHistory.time_zone`` without emitting an unexpected-field warning.
- ``pokerkit.notation.parse_action()`` now preserves commentary on board dealing actions (``d db``).
- ``pokerkit.notation.HandHistory.from_pokerstars()`` now uses the full big blind for calls and raises when the big blind is all-in for less.
- ``pokerkit.notation.HandHistory.from_game_state()`` now keeps the ante trimming status of the state. It was always written as ``false``.
- ``pokerkit.notation.HandHistory.from_pokerstars()`` now reads the antes of tournament hands. It also accepts comma-separated thousands in chip amounts.
- Hand history parsers now distinguish short all-in antes from non-uniform antes when calculating pots.
- ``pokerkit.notation.HandHistory.from_pokerstars()`` now reads ``posts small & big blinds`` and counts missed small blinds as dead money. The dead part stays in the main pot even when a player goes all-in for less than the ante.

Version 0.7.9 (December 21, 2026)
---------------------------------

This update makes PokerKit follow the 2024 WSOP Tournament Rules, which are now tested in ``pokerkit/tests/test_rules.py``.

**Added**

- Added ``pokerkit.state.Opening.HIGH_HAND_THEN_HIGH_CARD`` (a tie for the high hand showing is broken by the high card by suit).
- Added ``pokerkit.games.SevenCardStud.high_card_tie_breaking_status``.
- Added unit tests for the 2024 WSOP Tournament Rules.
- Added pot-limit Omaha hold'em high/low-split eight or better low (PLO8) and Big O.

  - Added ``pokerkit.games.PotLimitOmahaHoldemHighLowSplitEightOrBetter``.
  - Added ``pokerkit.games.PotLimitBigOHoldemHighLowSplitEightOrBetter``.

- Added bomb pots, where every player posts an ante and the flop is dealt without pre-flop betting. Double-board bomb pots are created with ``starting_board_count=2``.

  - Added ``pokerkit.games.BombPot``.
  - Added ``pokerkit.games.NoLimitTexasHoldemBombPot``.
  - Added ``pokerkit.games.PotLimitOmahaHoldemBombPot``.
  - Added ``pokerkit.games.PotLimitOmahaHoldemHighLowSplitEightOrBetterBombPot``.
  - Added ``pokerkit.games.PotLimitBigOHoldemHighLowSplitEightOrBetterBombPot``.

- Added more variants played in WSOP events.

  - Added ``pokerkit.games.HeadsUpFixedLimitTexasHoldem`` (unlimited raises).
  - Added ``pokerkit.games.FixedLimitSevenCardStudHighLowSplitRegular``.
  - Added ``pokerkit.games.FixedLimitAceToFiveLowballTripleDraw``.
  - Added ``pokerkit.games.FixedLimitBadacey``.
  - Added ``pokerkit.games.NoLimitFiveCardSingleDraw``.

- Added PHH variant codes for the new games played in the WSOP broadcasts: ``PO/8`` (PLO8), ``P5O/8`` (Big O), and ``NTBP``, ``POBP``, ``POBP/8``, and ``P5OBP/8`` (their bomb pots). ``pokerkit.games.HeadsUpFixedLimitTexasHoldem`` is written as ``FT`` with no maximum number of completions, bets, or raises.
- Added ``pokerkit.notation.HandHistory.starting_board_count`` for multi-board hands such as double-board bomb pots. It is written only when there is more than one board.
- Added ``pokerkit.notation.HandHistory.max_completion_betting_or_raising_count``, the maximum number of completions, bets, or raises on every street, or none with ``inf`` (e.g. once a fixed-limit tournament is heads-up, Rule 100.b).
- Added opt-in betting rules for games played under rules other than PokerKit's, as keyword arguments of the states and games (all default to ``False``) and as optional PHH fields:

  - ``open_pair_big_betting_status``: in fixed-limit, any player may complete, bet, or raise by the big bet while a player in the hand shows a pair among their up cards, as on fourth street in seven card stud (2023 WSOP Live Action Rule 230).
  - ``full_blind_or_straddle_status``: the other players call or raise the full amount of a blind or straddle posted all-in for less (2023 WSOP Live Action Rule 150).
  - ``pot_limit_overbetting_status``: in pot-limit, bets and raises may exceed the pot, to record over-bets that stood because they were not corrected before significant action followed (WSOP Tournament Rules, Pot Limit).

**Changed**

- Fixed-limit games allow one bet and four raises on each betting round (Rule 100.b). ``pokerkit.games.FixedLimitPokerMixin.max_completion_betting_or_raising_count`` is now ``5``, and the posted blinds or straddles count as the opening bet of the first betting round. A completion of the bring-in still counts as the bet, not a raise.
- Non-standard folds are allowed (with a warning) in tournaments, as they are binding (Rule 84).
- In tournaments, all-in hands may not be mucked (Rule 70).
- The only live hand remaining in a pot is awarded the pot instead of being mucked, even if not shown (Rule 72).
- In stud games, the odd chip goes to the high card by suit in the best five-card hand (Rule 73).
- If identical hands win both the high and the low, the pot is split as evenly as possible (Rule 73).
- In ``pokerkit.games.FixedLimitSevenCardStud``, a tie for the high hand showing is broken by the high card by suit.
- If the bring-in is all-in for less than the bring-in, the other players must enter for at least the full bring-in.
- When the deck runs out during a draw, the discards from the current draw are not reshuffled into the deck (unless there are no other cards left).

**Bugfixes**

- In no-limit and pot-limit games, a short opening bet or first raise no longer reopens betting for players who already checked or called (2024 WSOP Tournament Rule 96).
- Burn the chips (with a warning) instead of raising an ``AssertionError`` when every player eligible for a side pot has folded.
- When non-standard folds leave a single player who is all-in for less than a folded player's bet, collect the player's bet so that they are awarded the pot they are eligible for, instead of having it burned.
- Fix an ``AssertionError`` when a player mucks at an all-in showdown held before the runout and only one live hand remains. The rest of the board is dealt as usual.
- Keep the main pot and side pots separate when a hand is mucked or killed at showdown so that each pot awards its own odd chips (Rules 73 and 74).
- Fix ``pokerkit.notation.HandHistory.from_ipoker_network()`` parsing the winnings of every player as ``0``.
- Fix ``pokerkit.notation.HandHistory.from_pokerstars()`` and ``pokerkit.notation.HandHistory.from_full_tilt_poker()`` parsing the winnings of winners in the blinds or on the button, and of every winner at a showdown, as ``0``.
- ``pokerkit.notation.HandHistory.from_game_state`` no longer merges the cards of different boards (or runouts) into one board dealing action, which could not be parsed back.
- Fix ``pokerkit.analysis.calculate_icm()`` returning zero for every player when there are more payouts than players. The payouts beyond the number of players are ignored.
- Fix ``pokerkit.analysis.calculate_icm()`` returning zero for every player, or raising a ``ZeroDivisionError``, when a player without chips must finish in a paid place. The players without chips finish behind the others, in a uniformly random order.
- In no-limit and pot-limit games, determine whether short all-ins reopen betting for each player by counting only the increases since that player last acted (2023 WSOP Live Action Rule 173).

Version 0.7.8 (November 20, 2026)
---------------------------------

This update includes some bug fixes.

**Bugfixes**

- Prohibit invalid cases of raising when not allowed, facing short all-ins (no-/pot-limit only).
- Prohibit invalid cases of raising when not allowed, facing half-bet all-ins (fixed-limit only).
- Make ``FixedLimitOmahaHoldemHighLowSplitEightOrBetter`` inherit ``FixedLimitPokerMixin`` instead of ``PotLimitPokerMixin``.
- Fix incorrect hi-lo side-pot logic involving ineligible hands.

Version 0.7.7 (October 12, 2026)
--------------------------------

**Added**

- Added Leduc hold'em.

  - Added ``pokerkit.utilities.Deck.LEDUC_HOLDEM``.
  - Added ``pokerkit.lookups.LeducHoldemLookup``.
  - Added ``pokerkit.hands.LeducHoldemHand``.
  - Added ``pokerkit.games.LeducHoldem``.

- Added Numeral211 Hold'em.

  - Added ``pokerkit.utilities.RankOrder.NUMERAL211_HOLDEM``.
  - Added ``pokerkit.utilities.Deck.NUMERAL211_HOLDEM``.
  - Added ``pokerkit.lookups.Numeral211HoldemLookup``.
  - Added ``pokerkit.hands.Numeral211HoldemHand``.
  - Added ``pokerkit.games.Numeral211Holdem``.

**Changed**

- Renamed ``pokerkit.utilities.RankOrder.ROYAL_POKER`` to ``pokerkit.utilities.RankOrder.ROYAL_HOLDEM``.
- Renamed ``pokerkit.utilities.Deck.ROYAL_POKER`` to ``pokerkit.utilities.Deck.ROYAL_HOLDEM``.

**Bugfixes**

- Fix hand equity calculations in situations where the high hand scoops the pot when there is no low qualifier.
- Prohibit invalid cases of raising when not allowed, facing short all-ins.

Version 0.7.6 (September 17, 2026)
----------------------------------

This update includes some bug fixes.

**Bugfixes**

- Better full/short all-in bet/raise detection.
- Fixed false positives for ``pokerkit.state.State.can_win_now``.

**Changed**

- Renamed ``pokerkit.state.State.consecutive_all_in_completion_betting_or_raising_amounts`` to ``pokerkit.state.State.consecutive_short_all_in_amounts``.

Version 0.7.5 (August 22, 2026)
-------------------------------

This update includes an important bug fix.

**Bugfixes**

- A-2-3-4-5 is no longer erroneously evaluated as a straight by ``pokerkit.hands.StandardLowHand``, i.e., standard low (deuce-to-seven) hand rankings.

**Added**

- Add ``pokerkit.lookup.Standard2Lookup``, which is almost identical to standard lookup except that straights do not wrap (i.e., A-2-3-4-5 is not a straight).

Version 0.7.4 (May 22, 2026)
----------------------------

**Changed**

- Min bet/raise amount no longer considers the effective stack (arguably more correct).
- Remove unnecessary type annotations of enum members.

Version 0.7.3 (January 15, 2026)
--------------------------------

**Changed**

- Update PokerStars parser format to accept bounty logs.

Version 0.7.2 (January 9, 2026)
-------------------------------

**Changed**

- Update PokerStars parser format to accept tournament logs.

Version 0.7.1 (January 2, 2026)
-------------------------------

**Changed**

- Update PokerStars parser format to accept the latest logs.

Version 0.7.0 (December 7, 2025)
--------------------------------

This version release introduces **backward incompatible changes**. Please read the below content carefully!

**Changed**

- Rename ``pokerkit.state.State.stander_pat_or_discarder_index`` to ``pokerkit.state.State.stand_patter_or_discarder_index``.

**Added**

- New pre-defined variants:

  - Added ``pokerkit.games.KuhnPoker``.
  - Added ``pokerkit.games.RhodeIslandHoldem``.
  - Added ``pokerkit.games.RoyalHoldemMixin``.
  - Added ``pokerkit.games.RoyalRhodeIslandHoldem``.

- New hand types:

  - Added ``pokerkit.hands.RhodeIslandHoldemHand``.
  - Added ``pokerkit.lookups.RhodeIslandHoldemLookup``.

- New helper attributes:

  - Added ``pokerkit.state.State.folded_status``.
  - Added ``pokerkit.state.State.total_pushed_amount``.

Version 0.6.5 (November 16, 2025)
---------------------------------

**Bugfixes**

- ``ZeroDivisionError`` when non-standard folds are performed in all-in pots (cash-game mode only).
- Incorrect opener index in heads-up when blinds are ``[0, 2]``.

**Changed**

- Add trailing period ``'.'`` to some warning messages.
- Enforce correct card burning/dealing sequence in bomb pots and Courchevel: hole dealing -> card burning -> board dealing.

Version 0.6.4 (October 27, 2025)
--------------------------------

**Changed**

- Set default ``deal_count`` parameter for ``pokerkit.state.State.get_dealable_cards`` to ``0`` to prevent confusion since previous default of ``None`` denoted arbitrary number of dealings which also fetches the reserved cards. This caused some confusion among users.
- Add ``warning_status`` parameter for ``pokerkit.state.State.get_dealable_cards`` to silence newly added warnings when passing ``None`` as ``deal_count``.
- Warn when users pass ``None`` as ``deal_count`` parameter to ``pokerkit.state.State.get_dealable_cards``.
- Update PokerStars winnings pattern to make it compatible with newer hand histories.

Version 0.6.3 (March 28, 2025)
------------------------------

**Changed**

- Implement another exception to Rule 96 of the 2024 WSOP Tournament Rules. The rule states that "An all-in wager of less than a full raise does not reopen the betting to a Participant who has already acted." However, it is reasonable to interpret this rule as saying that a full raise turns all non-all-in players into participants who have not yet acted. For more information, please take a look at the corresponding unit test method of this rule.

Version 0.6.2 (March 9, 2025)
-----------------------------

**Added**

- No-limit royal hold'em pre-defined variant ``pokerkit.games.NoLimitRoyalHoldem``.
- Royal poker deck ``pokerkit.utilities.Deck.ROYAL_POKER``.
- Royal poker rank ordering ``pokerkit.utilities.RankOrder.ROYAL_POKER``.

Version 0.6.1 (January 20, 2025)
--------------------------------

**Changed**

- Implement Rule 96 and 96a (its exception) of the 2024 WSOP Tournament Rules which states the following: "In no-limit and pot-limit, all raises must be equal to or greater than the size of the previous bet or raise on that betting round. An all-in wager of less than a full raise does not reopen the betting to a Participant who has already acted." The exception to this rule is triggered when "two or more consecutive all-in wagers that exceed the minimum allowable bet or raise." I would like to thank `Phenom Poker <https://www.phenompoker.com/>`_ for reporting this issue.

Version 0.6.0 (January 17, 2025)
--------------------------------

This version release introduces backward incompatible changes. Please read the below content carefully!

**Added**

- Parsing hands from logs of online poker rooms/research environments. The testing has been limited to old data and is known to fail to parse certain hands. Please open an issue if you find incompatibilities. I would be happy to support them.

  - Absolute Poker: ``pokerkit.notation.HandHistory.from_absolute_poker()`` via ``pokerkit.notation.AbsolutePokerParser``.
  - Full Tilt Poker: ``pokerkit.notation.HandHistory.from_full_tilt_poker()`` via ``pokerkit.notation.FullTiltPokerParser``.
  - iPoker Network: ``pokerkit.notation.HandHistory.from_ipoker_network()`` via ``pokerkit.notation.IPokerNetworkParser``.
  - Ongame Network: ``pokerkit.notation.HandHistory.from_ongame_network()`` via ``pokerkit.notation.OngameNetworkParser``.
  - PartyPoker: ``pokerkit.notation.HandHistory.from_partypoker()`` via ``pokerkit.notation.PartyPokerParser``.
  - PokerStars: ``pokerkit.notation.HandHistory.from_pokerstars()`` via ``pokerkit.notation.PokerStarsParser``.
  - Annual Computer Poker Competition: ``pokerkit.notation.HandHistory.from_acpc_protocol()`` via ``pokerkit.notation.ACPCProtocolParser``.

- Base classes for hand history log parser using regular expressions like ``pokerkit.notation.Parser`` and ``pokerkit.notation.REParser``.

- ``pokerkit.utilities.Card.UNKNOWN`` static variable as a constant for a card with unknown rank and suit.
- Pending additions of the PHH specification are also added in ``pokerkit.notation.HandHistory``. Namely, the new fields ``pokerkit.notation.HandHistory.venue``, ``pokerkit.notation.HandHistory.time_zone_abbreviation``, ``pokerkit.notation.HandHistory.winnings``, and ``pokerkit.notation.HandHistory.currency_symbol``.
- A helper unmatchable regular expression pattern ``pokerkit.utilities.UNMATCHABLE_PATTERN``.
- Helper methods ``pokerkit.utilities.rotated``, ``pokerkit.utilities.parse_time``, and ``pokerkit.utilities.parse_month``.

**Changed**

- ``pokerkit.state.ChipsPushing``'s ``board_index`` and ``hand_index`` attributes will be ``None`` when the hands terminate due to every player except one folding. Previously, ``-1`` was used to denote as such.
- Automatic repair of broken hand histories during iteration.
- Allow non-standard folds (i.e. folding even when you don't need to) in a cash-game mode.
- Allow showing the hole cards of the last remaining player after everyone folds around.
- Allow only showing a part of a player's hand.

  - Only available in the cash-game mode.
  - A player may want to keep cards face-down (even in all-in situations or final showdown).
  - Simply pass in something like ``??As`` or an empty iterable to ``pokerkit.state.State.show_or_muck_hole_cards()``.

    - If an empty iterable is passed in or all passed cards are unknown (i.e. ``??``), all hole cards of the current showdown player will stay face down.
    - If known cards are among the passed cards, the known cards will become face-up while all others will stay face-down.

- ``pokerkit.utilities.Card`` instances are truthy or falsy depending on the Boolean value of ``pokerkit.utilities.Card.unknown_status``.
- Pending additions of the PHH specification is also added in ``pokerkit.notation.HandHistory``. Namely, the widening of types for ``pokerkit.notation.HandHistory.hand`` and ``pokerkit.notation.HandHistory.table``.
- Commas are handled ``pokerkit.utilities.Card.parse`` and ``pokerkit.utilities.parse_value``.
- ``"10"`` is now a valid way to express the rank of 10 for cards in ``pokerkit.utilities.Card.parse``.
- ``pokerkit.utilities.parse_value`` returns ``decimal.Decimal`` for decimal values instead of ``float``, as it used to. If integral, it returns ``int`` as it used to.
- Cleaned up docstrings or fixed docstring inaccuracies.
- Fix inaccurate error messages.
- Fix error raised during equity calculation when no valid hand can be formed.

**Removed**

- The previously deprecated ``pokerkit.notation.HandHistory.iter_state_actions()``. This was deprecated and renamed to ``pokerkit.notation.HandHistory.state_actions`` in Version 0.5.4.

Version 0.5.4 (September 7, 2024)
---------------------------------

**Added**

- Post bet support.

  - Post bets are a type of forced bet which a player who just seated must pay to play right away instead of waiting for the button to pass.
  - To denote a post bet, it must be passed alongside ``raw_blinds_or_straddles`` variable during state construction.

    - For example, say UTG+1 wants to put a post-bet in a 6-max game. Then, ``[1, 2, 0, -2, 0, 0]`` or, equivalently, ``{0: 1, 1: 2, 3: -2}``.

- ``pokerkit.notation.HandHistory.state_actions`` is a new alias for ``pokerkit.notation.HandHistory.iter_state_actions()``.

**Deprecated**

- ``pokerkit.notation.HandHistory.iter_state_actions()`` due to poor naming. It is superceded by ``pokerkit.notation.HandHistory.state_actions`` which behaves identically. This method will be removed in PokerKit Version 0.6.

Version 0.5.3 (September 1, 2024)
---------------------------------

**Changed**

- Fix incorrect implementation of ``pokerkit.hands.StandardBadugi.from_game``.

Version 0.5.2 (June 13, 2024)
-----------------------------

**Changed**

- Allow ``numbers.Number`` like ``decimal.Decimal`` to be used as chip values. While documented as allowed, usage of non-``int`` or non-``float`` used to result in error.
- The main pot is pushed first, followed by side pots (reverse was true previously).
- Chips pushing operation is more fine-grained in that each operation pushes a portion of the main/side pot should there be multiple boards or hand types.
- Removed ``pokerkit.state.ChipsPushing.raked_amount`` attribute.
- Removed ``pokerkit.state.ChipsPushing.unraked_amount`` property.

**Added**

- Added ``pokerkit.state.ChipsPushing.pot_index``, ``pokerkit.state.ChipsPushing.board_index``, and ``pokerkit.state.ChipsPushing.hand_type_index`` attributes to provide information on what portion of the pot was pushed.
- Added ICM calculation ``pokerkit.analysis.calculate_icm`` function.

Version 0.5.1 (May 24, 2024)
----------------------------

**Added**

- Add standard error property ``pokerkit.analysis.Statistics.payoff_stderr`` to statistics.

Version 0.5.0 (April 25, 2024)
------------------------------

This version release introduces a number of backward incompatible changes. Please read the below content carefully!

**Summary of changes**

- Minor cleanup that **may** break older code.
- Option to choose cash-game vs. tournament (default) mode (defaults to tournament mode).

  - Unlike in tourneys, in cash-games, players can select the number of runouts during all-in situations.

- Option to choose the number of runouts during all-in situations (disabled in tournament mode).

  - In theory, people choose number of runouts before they show their hands. But, this isn't always followed. It is also unclear who must select the number of runouts first. As such, after all-in, when showdown takes place, 

- Multi-board games.
- More degree of freedom in hole dealing/showdown order.
- Docstring and documentation overhaul.
- Unknown starting stacks can be expressed with ``math.inf``.
- More flexible raking system.

**Changed**

- The parameters ``divmod``, and ``rake`` for relevant poker game/state initialization methods are now keyword-only arguments. Before, one could supply them as positional arguments but this is no longer allowed!
- ``pokerkit.state.State.board_cards`` (previously ``list[Card]``) is now of type ``list[list[Card]]``.

  - For example, if an all-in happens on the flop (AsKsQs) and is run twice (JsTs, JhTh), ``state.board_cards == [[As], [Ks], [Qs], [Js, Jh], [Ts, Th]]``. Or, when double board omaha is played, something like ``state.board_cards == [[??, ??], [??, ??], [??, ??]]`` will develop after the flop.
  - The function signatures for ``pokerkit.state.State.get_hand``, ``pokerkit.state.State.get_up_hand``, and ``pokerkit.state.State.get_up_hands`` now also requires the ``board_index`` to be supplied.
  - The properties/method ``pokerkit.state.State.reserved_cards``, ``pokerkit.state.State.cards_in_play``, ``pokerkit.state.State.cards_not_in_play``, and ``pokerkit.state.State.get_dealable_cards(deal_count: int)`` now return ``Iterator[Card]`` instead of ``tuple[Card, ...]``.
  - The method triplets for the hole dealing and showdown operation ``pokerkit.state.State.verify_hole_dealing()``, ``pokerkit.state.State.can_deal_hole()``, ``pokerkit.state.State.deal_hole()``, ``pokerkit.state.State.verify_hole_cards_showing_or_mucking()``, ``pokerkit.state.State.can_show_or_muck_hole_cards()``, and ``pokerkit.state.State.show_or_muck_hole_cards()`` also accepts an optional positional argument ``player_index`` to control the dealee, or the showdown performer. The verifiers also returns a player dealt if the dealee is not specified.

- The card-burning-related methods ``pokerkit.state.State.verify_card_burning``, ``pokerkit.state.State.can_burn_card``, and ``pokerkit.state.State.burn_card`` also accept a singleton card iterable.
- The ``pokerkit.state.State.all_in_show_status`` was renamed to ``pokerkit.state.State.all_in_status``.
- Renamed ``pokerkit.state.ChipsPushing.rake`` to ``pokerkit.state.ChipsPushing.raked_amount``.
- The attribute ``pokerkit.state.Pot.amount`` is now a property and no longer a parameter during initialization.

**Added**

- New enum class ``pokerkit.state.State.Mode`` for setting tournament/cash-game mode while initializing poker states.

  - Tournament mode: ``pokerkit.state.Mode.TOURNAMENT`` 
  - Cash-game mode: ``pokerkit.state.Mode.CASH_GAME``

    - In all-in situations, players have a chance to choose the number of runouts during showdown.

- New parameter ``mode`` in relevant poker game/state initialization methods. It defaults to tournament mode.
- New parameter ``starting_board_count`` in relevant poker game/state initialization methods. It defaults to ``1``. This allow multiple boards to be dealt if wished.
- New automation ``pokerkit.state.State.Automation.RUNOUT_COUNT_SELECTION`` which instructs PokerKit to carry out only one run-out.
- New ``pokerkit.state.RunoutCountSelection`` operation.

  - Arguments: ``runout_count`` and ``player_index`` who gives out the selection.
  - Querier: ``pokerkit.state.State.can_select_runout_count(player_index: int | None = None, runout_count: int | None = None)``.
  - Validator: ``pokerkit.state.State.verify_runout_count_selection(player_index: int | None = None, runout_count: int | None = None)``.
  - Operator: ``pokerkit.state.State.select_runout_count(player_index: int | None = None, runout_count: int | None = None, *, commentary: str | None = None)``.
  - People who can select run count: ``pokerkit.state.State.runout_count_selector_indices``.
  - If ``runout_count`` are in disagreement among active players, only ``1`` runout is performed.
  - When multiple runs are selected, the state will be incompatible with the PHH file format, as it stands.

- New attributes ``pokerkit.state.State.street_return_index`` and ``pokerkit.state.State.street_return_count`` that internally keeps track what street to return to and how many times to do so during multiple runouts.
- New attribute ``pokerkit.state.State.runout_count`` that shows the players' preferences on the number of runouts. It maybe ``None`` in which case the runout selection was skipped due to the state being of tournament mode or all players showed no preference by passing in ``None`` (or leaving empty) for the ``runout_count`` argument during the corresponding method call of ``pokerkit.state.select_runout_count()``.
- New attributes ``pokerkit.state.State.board_count`` and ``pokerkit.state.State.board_indices`` on the number of boards and the range of its indices. The number of boards is at least ``1`` but may be more due to multiple runouts or the variant being played.
- New method ``pokerkit.state.State.get_board_cards(board_index: int)`` on getting the ``board_index``'th board.

  - The maximum number of boards is either equal to the number of boards of the variant or (in case of multiple runouts) the product of it and the number of runouts.

- New attribute ``pokerkit.state.State.runout_count_selector_statuses`` that keeps track of who can select the number of runouts.
- New attribute ``pokerkit.state.State.runout_count_selection_flag`` that keeps track of whether the runout count selection has been carried out.
- In ``pokerkit.utilities.rake``, added parameters ``state``, ``cap``, and ``no_flop_no_drop``, and ``rake`` is now renamed as ``percentage`` and is a keyword parameter.
- New attributes ``pokerkit.state.Pot.raked_amount`` and ``pokerkit.state.Pot.unraked_amount`` that gives the raked and the unraked amounts of the pot.
- New property ``pokerkit.state.ChipsPushing.unraked_amount``.
- New attribute ``pokerkit.state.payoffs`` for keeping track of payoffs (rewards).

Version 0.4.17 (April 9, 2024)
------------------------------

**Changed**

- Make error/warning messages more descriptive.

**Added**

- Censored hole cards ``pokerkit.state.State.get_censored_hole_cards()``.
- Turn index ``pokerkit.state.State.turn_index``.

Version 0.4.16 (April 5, 2024)
------------------------------

**Added**

- Restore action notation ``pn sm -`` for showing hole cards.

Version 0.4.15 (March 29, 2024)
-------------------------------

**Added**

- Raise error for ACPC protocol converter when hole cards unknown.
- PHH to Pluribus protocol converter.

Version 0.4.14 (March 25, 2024)
-------------------------------

**Added**

- Analysis module

  - Range parser ``pokerkit.analysis.parse_range`` (e.g. ``"AKs,T8o-KJo,6h5h,A2+"``).
  - Equity calculator ``pokerkit.analysis.calculate_equities``.
  - Hand strength calculator ``pokerkit.analysis.calculate_hand_strength``.
  - Player statistics ``pokerkit.analysis.Statistics``.

Version 0.4.13 (March 23, 2024)
-------------------------------

**Changed**

- Renamed ``pokerkit.state.State.all_in_show_status`` to  ``pokerkit.state.State.all_in_status``.

**Added**

- ``pokerkit.state.State.reserved_cards``
- ``pokerkit.state.State.cards_in_play``
- ``pokerkit.state.State.cards_not_in_play``

Version 0.4.12 (March 21, 2024)
-------------------------------

**Removed**

- Remove non-compliant action notation ``pn sm -`` for showing hole cards.

**Added**

- Commentary for state actions.
- User-defined field support for PHH.
- PHH to ACPC protocol converter

Version 0.4.11 (March 15, 2024)
-------------------------------

**Added**

- Deuce-to-seven badugi hand lookup/evaluator.

Version 0.4.10 (February 11, 2024)
----------------------------------

**Added**

- ``pokerkit.state.State.pot_amounts`` for iterating through main/side pot amounts.

**Changed**

- Forbid showdown without specifying cards if unknown hole cards are dealt.

Version 0.4.9 (January 28, 2024)
--------------------------------

**Changed**

- New field ``rake`` for ``pokerkit.notation.HandHistory`` when constructing games/states.

Version 0.4.8 (January 22, 2024)
--------------------------------

**Changed**

- New action notation ``pn sm -`` for showing hole cards.
- ``pokerkit.notation.HandHistory.iter_state_actions`` for iterating through states with actions.

Version 0.4.7 (January 20, 2024)
--------------------------------

**Changed**

- If there are multiple pots (main + side), ``pokerkit.state.State.push_chips`` must be called multiple times.
- Custom automations are passed through the constructor for ``pokerkit.notation.HandHistory``.
- Support rakes.

Version 0.4.6 (January 8, 2024)
-------------------------------

**Changed**

- Collapse pots (main + side) that have the same players in the ``pokerkit.state.State.pots`` property.
- Allow default automations to be overridden in ``pokerkit.notation.HandHistory.create_game`` and ``pokerkit.notation.HandHistory.create_game``.

Version 0.4.5 (January 4, 2024)
-------------------------------

**Changed**

- Fix incorrect type annotation for class attribute ``optional_field_names`` in ``optional_field_names`` in``pokerkit.notation.HandHistory``.
- Operation queries also catch ``UserWarning``.

Version 0.4.4 (January 1, 2024)
-------------------------------

**Added**

- Add class attributes ``game_field_names`` and ``ignored_field_names`` to ``pokerkit.notation.HandHistory``.

**Changed**

- Remove class attributes ``game_field_names`` and ``ignored_field_names`` from ``pokerkit.notation.HandHistory``

Version 0.4.3 (December 17, 2023)
---------------------------------

**Added**

- The new .phh optional fields: ``time_zone``

Version 0.4.2 (December 15, 2023)
---------------------------------

**Added**

- New .phh optional fields: ``time``, ``time_limit``, ``time_banks``, ``level``.

Version 0.4.1 (December 13, 2023)
---------------------------------

**Added**

- New .phh optional fields: ``url``, ``city``, ``region``, ``postal_code``,
  ``country``.

**Changed**

- ``ante_trimming_status`` is now an optional field for .phh files.

Version 0.4.0 (December 11, 2023)
---------------------------------

**Changed**

- When not enough cards to deal everybody's hole cards, a board dealing is done.
- Showdown can specify what cards the player showed.
- More generous state operations when it comes to cards. Some things that were errors are now warnings.
- When all-in, cards are shown via ``show_or_muck_hole_cards``.
- ``None`` is no longer ``ValuesLike`` or ``CardsLike``.

**Added**

- Cards with unknown rank or suit.
- ``float`` compatibility (without static typing support).
- Poker action notation support.
- Poker hand history file format (.phh) support.

Version 0.3.2 (December 4, 2023)
--------------------------------

**Changed**

- When saving state configuration, ``player_count`` is not saved.

Version 0.3.1 (December 4, 2023)
--------------------------------

**Added**

- Allow state configuration to be saved.

Version 0.3.0 (October 7, 2023)
-------------------------------

**Changed**

- Call ``unittest.main`` in unit test files when executed as ``__main__``.
- Move the ``automations`` parameter to be the first parameter of ``pokerkit.state.State``.

Version 0.2.1 (September 27, 2023)
----------------------------------

**Changed**

- Make ``pokerkit.state.Operation`` available as ``pokerkit.Operation`` by importing it in ``pokerkit.__init__``.

Version 0.2.0 (September 10, 2023)
----------------------------------

**Changed**

- Limit the maximum number of completions, bets, or raises to 4 in the pre-configured Fixed-limit deuce-to-seven triple draw and Fixed-limit badugi variants.
- Flip antes just like blinds during heads-up play (in the case of big blind antes).
- Also reshuffle all discarded cards (including from the current draw round) along with mucked and burned cards when the deck runs out. Previously, discarded cards from the same draw round was excluded.
- Rename ``pokerkit.state.State.verify_card_availability_making`` to ``pokerkit.state.State.verify_cards_availability_making``.

**Added**

- Add more unit tests and doctests to achieve 99% code coverage.

Version 0.1.1 (August 29, 2023)
-------------------------------

**Bugfixes**

- Fix ``AssertionError`` being raised in certain scenarios after discards are made when the state was configured to automatically deal with hole cards.

**Changed**

- When the dealer deals hole cards after standing pat or discarding, an explicit ``ValueError`` is raised unless every player has stood pat or discarded.

Version 0.1.0 (August 27, 2023)
-------------------------------

**Added**

- ``pokerkit.state.Operation`` abstract base class for all operation classes.
- ``pokerkit.utilities.shuffled`` helper function.
- ``pokerkit.state.State.discarded_cards`` to keep track of discarded cards.
- ``pokerkit.state.State.street_count`` property.
- ``pokerkit.state.State.street_indices`` property.

**Changed**

- ``pokerkit.state.State`` now also accepts ``pokerkit.utilities.ValuesLike`` instances as arguments for various parameters.
- ``pokerkit.state.State`` requires ``player_count`` argument to be passed during initialization.
- Various operation classes such as ``pokerkit.state.State.AntePosting`` moved to ``pokerkit.state`` and is no longer a nested class of ``pokerkit.state.State``.
- Renamed ``pokerkit.lookups.RegularLowLookup`` to ``pokerkit.lookups.RegularLookup`` for enhanced consistency.
- Renamed ``pokerkit.state.State.burned_cards`` to ``pokerkit.state.State.burn_cards``.
- Renamed ``pokerkit.state.State.verify_card_availabilities`` to ``pokerkit.state.State.verify_card_availability_making``.
- Changed the property ``pokerkit.state.State.available_cards`` to method ``pokerkit.state.State.get_available_cards``.
- Cards can be dealt from the mucked cards or burn cards if the deck is empty.
- Warning is printed if cards are dealt from burn cards without any good reason.

Version 0.0.2 (August 17, 2023)
-------------------------------

**Added**

- Introduce ``pokerkit.utilities.CardsLike`` and ``pokerkit.utilities.ValuesLike`` type aliases to simplify type annotations of various methods.

Version 0.0.1 (August 7, 2023)
------------------------------

**Changed**

- Modify the methods that only accept an iterable of ``Card`` so they can accept any card-like object.
- Make the protected attributes of the instances of the ``Hand`` type and its descendants public.
- Move ``pokerkit.state.State._clean_cards`` and ``pokerkit.games.Game._clean_values`` to ``pokerkit.utilities``.

Version 0.0.0 (August 2, 2023)
------------------------------

**Initial Release**
