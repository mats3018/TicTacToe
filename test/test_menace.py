from src.board import Board
from src.constants import (EMPTY, CROSS, CIRCLE, INITIAL_WEIGHT,
                           REWARD_WIN, REWARD_DRAW, PENALTY_LOSS)
from src.game import Game
from src.menace import Menace
from src.symmetry import canonical


def test_new_menace_has_one_matchbox_per_canonical_position():
    menace = Menace(CROSS)
    assert len(menace.state_space) == 765
    assert menace.history == []


def test_every_move_starts_with_the_initial_weight():
    menace = Menace(CROSS)
    for next_moves in menace.state_space.values():
        for move in next_moves:
            assert move.weight == INITIAL_WEIGHT


def test_terminal_positions_have_no_next_moves():
    menace = Menace(CROSS)
    won = Board((CROSS, CROSS, CROSS, CIRCLE, CIRCLE, EMPTY, EMPTY, EMPTY, EMPTY))
    assert menace.state_space[canonical(won)] == []


def test_symmetric_boards_share_one_matchbox():
    menace = Menace(CROSS)
    corner = Board().set(0, CROSS)
    other_corner = Board().set(8, CROSS)
    box1 = menace.state_space[canonical(corner)]
    box2 = menace.state_space[canonical(other_corner)]
    assert box1 is box2


def test_move_is_legal_on_a_non_canonical_board():
    menace = Menace(CIRCLE)
    board = Board().set(0, CROSS)
    for _ in range(20):
        result = menace.move(board)
        assert result.board[0] == CROSS
        assert result.board.count(CIRCLE) == 1
        assert result.board.count(EMPTY) == 7


def test_move_records_the_canonical_choice_in_the_history():
    menace = Menace(CIRCLE)
    board = Board().set(0, CROSS)
    menace.move(board)
    assert len(menace.history) == 1
    box = menace.state_space[canonical(board)]
    assert any(menace.history[0] is move for move in box)


def test_learn_after_a_win_draw_and_loss():
    menace = Menace(CROSS)
    menace.move(Board())
    chosen = menace.history[0]

    menace.learn(CROSS)
    assert chosen.weight == INITIAL_WEIGHT + REWARD_WIN
    assert menace.history == []

    menace.history.append(chosen)
    menace.learn(EMPTY)
    assert chosen.weight == INITIAL_WEIGHT + REWARD_WIN + REWARD_DRAW

    menace.history.append(chosen)
    menace.learn(CIRCLE)
    assert chosen.weight == INITIAL_WEIGHT + REWARD_WIN + REWARD_DRAW + PENALTY_LOSS


def test_weight_never_drops_below_one():
    menace = Menace(CROSS)
    menace.move(Board())
    chosen = menace.history[0]
    for _ in range(10):
        menace.history.append(chosen)
        menace.learn(CIRCLE)
    assert chosen.weight == 1


def test_two_menace_players_can_finish_a_game():
    menace_x = Menace(CROSS)
    menace_o = Menace(CIRCLE)
    game = Game(menace_x, menace_o)
    while not game.game_over():
        game.turn()
    moves_played = 9 - game.board.board.count(EMPTY)
    assert len(menace_x.history) + len(menace_o.history) == moves_played
