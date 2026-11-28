"""Unit tests for every valid and invalid stage transition."""

import pytest

from app.errors import InvalidStageTransitionError
from app.models.enums import UserStage
from app.services.stages import (
    STAGE_ORDER,
    assert_transition_allowed,
    next_stage,
    stage_index,
)


@pytest.mark.parametrize(
    ("current", "expected"),
    [
        (UserStage.ACTIVATED, UserStage.FIRST_USE),
        (UserStage.FIRST_USE, UserStage.ACTIVE),
    ],
)
def test_valid_next_stage(current: UserStage, expected: UserStage) -> None:
    assert next_stage(current) == expected
    assert_transition_allowed(current, expected)


def test_invite_accept_transition_still_allowed() -> None:
    assert_transition_allowed(UserStage.INVITED, UserStage.ACTIVATED)


def test_cannot_advance_from_invited_via_next_stage() -> None:
    with pytest.raises(InvalidStageTransitionError):
        next_stage(UserStage.INVITED)


def test_cannot_advance_past_active() -> None:
    with pytest.raises(InvalidStageTransitionError):
        next_stage(UserStage.ACTIVE)


@pytest.mark.parametrize("current", list(STAGE_ORDER))
@pytest.mark.parametrize("target", list(STAGE_ORDER))
def test_invalid_transitions_rejected(current: UserStage, target: UserStage) -> None:
    expected_index = STAGE_ORDER.index(current) + 1
    is_valid = (
        expected_index < len(STAGE_ORDER) and STAGE_ORDER[expected_index] == target
    )
    if is_valid:
        assert_transition_allowed(current, target)
        return
    with pytest.raises(InvalidStageTransitionError):
        assert_transition_allowed(current, target)


def test_stage_index_sorts_in_lifecycle_order_not_alphabetically() -> None:
    shuffled = [
        UserStage.ACTIVE,
        UserStage.INVITED,
        UserStage.FIRST_USE,
        UserStage.ACTIVATED,
    ]
    assert sorted(shuffled, key=stage_index) == list(STAGE_ORDER)
    # The old sort key (stage.value) puts "active" before "first_use".
    assert sorted(shuffled, key=lambda stage: stage.value) != list(STAGE_ORDER)
