import pytest

from src.board import Board
from src.constants import EMPTY, CROSS, CIRCLE
from src.symmetry import D4, orbit, canonical, transformer

# A board without any symmetry: all eight views are different.
ASYMMETRIC = Board((
    CROSS, CIRCLE, EMPTY,
    CROSS, EMPTY, EMPTY,
    EMPTY, EMPTY, CIRCLE
))

# A board with a win for X in the top row.
WON_BY_CROSS = Board((
    CROSS, CROSS, CROSS,
    CIRCLE, CIRCLE, EMPTY,
    EMPTY, EMPTY, EMPTY
))


def test_rotating_four_times_returns_the_original_board():
    board = ASYMMETRIC
    for _ in range(4):
        board = board.rotate()
    assert board == ASYMMETRIC


def test_reflecting_twice_returns_the_original_board():
    assert ASYMMETRIC.reflect().reflect() == ASYMMETRIC


def test_rotate_moves_the_top_left_corner_to_the_top_right_corner():
    board = Board().set(0, CROSS)
    assert board.rotate() == Board().set(2, CROSS)


def test_orbit_sizes():
    assert len(orbit(Board())) == 1
    assert len(orbit(Board().set(4, CROSS))) == 1
    assert len(orbit(Board().set(0, CROSS))) == 4
    assert len(orbit(ASYMMETRIC)) == 8


def test_every_board_in_an_orbit_has_the_same_canonical_board():
    key = canonical(ASYMMETRIC)
    for board in orbit(ASYMMETRIC):
        assert canonical(board) == key


def test_canonical_board_belongs_to_the_orbit():
    assert canonical(ASYMMETRIC) in orbit(ASYMMETRIC)


def test_each_transformation_keeps_the_winner():
    for f in D4:
        assert f(WON_BY_CROSS).winner() == CROSS
        assert f(ASYMMETRIC).winner() == EMPTY


def test_transformer_finds_a_symmetry_that_maps_one_board_to_the_other():
    for f in D4:
        target = f(ASYMMETRIC)
        g = transformer(ASYMMETRIC, target)
        assert g(ASYMMETRIC) == target


def test_transformer_rejects_boards_from_different_orbits():
    with pytest.raises(ValueError):
        transformer(Board().set(0, CROSS), Board().set(4, CROSS))


def test_transformed_choice_stays_legal_on_the_actual_board():
    actual = Board().set(0, CROSS)
    key = canonical(actual)
    to_actual = transformer(key, actual)
    for empty_field in key.empty_fields():
        choice = key.set(empty_field, CIRCLE)
        result = to_actual(choice)
        changed = [i for i in range(9) if result.board[i] != actual.board[i]]
        assert len(changed) == 1
        assert actual.board[changed[0]] == EMPTY
        assert result.board[changed[0]] == CIRCLE
