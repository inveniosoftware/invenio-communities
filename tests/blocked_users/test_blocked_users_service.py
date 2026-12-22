# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Tests for the blocked users service."""

import pytest
from invenio_access.permissions import system_identity
from invenio_records_resources.services.errors import PermissionDeniedError

from invenio_communities import config
from invenio_communities.blocked_users.errors import (
    CannotBlockOwnerError,
    UserAlreadyBlockedError,
    UserNotBlockedError,
    UserNotFoundError,
)


def test_blocking_is_off_by_default():
    """Other Invenio instances get the feature only if they turn it on."""
    assert config.COMMUNITIES_BLOCKED_USERS_ENABLED is False


def test_owner_blocks_a_user(blocked_users_service, community, owner, spammer, db):
    """An owner blocks a user, with a note for other owners."""
    result = blocked_users_service.block(
        owner.identity,
        community.id,
        {"user": {"id": str(spammer.id)}, "note": "Spam links in 3 requests"},
    )

    blocked = result.to_dict()
    assert blocked["user"]["id"] == str(spammer.id)
    assert blocked["user"]["username"] == "cheapseo99"
    assert blocked["blocked_by"]["id"] == str(owner.id)
    assert blocked["note"] == "Spam links in 3 requests"
    assert "created" in blocked


def test_note_is_optional(blocked_users_service, community, owner, spammer, db):
    """A block without a note has an empty note."""
    result = blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    assert result.to_dict()["note"] is None


def test_owner_lists_blocked_users(
    blocked_users_service, community, owner, spammer, db
):
    """The list shows every blocked user of the community."""
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    result = blocked_users_service.search(owner.identity, community.id)

    assert result.total == 1
    hits = list(result.hits)
    assert hits[0]["user"]["id"] == str(spammer.id)


def test_list_is_empty_without_blocks(blocked_users_service, community, owner, db):
    """A community without blocks has an empty list."""
    result = blocked_users_service.search(owner.identity, community.id)

    assert result.total == 0


def test_owner_unblocks_a_user(blocked_users_service, community, owner, spammer, db):
    """After unblocking, the user is no longer in the list."""
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    blocked_users_service.unblock(owner.identity, community.id, str(spammer.id))

    result = blocked_users_service.search(owner.identity, community.id)
    assert result.total == 0


def test_system_can_block(blocked_users_service, community, spammer, db):
    """The system identity can block, for example from a script."""
    result = blocked_users_service.block(
        system_identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    assert result.to_dict()["blocked_by"] is None


@pytest.mark.parametrize("role", ["manager", "curator", "reader"])
def test_other_members_cannot_block(
    blocked_users_service, community, members, spammer, role, db
):
    """Only owners can block, list and unblock."""
    identity = members[role].identity

    with pytest.raises(PermissionDeniedError):
        blocked_users_service.block(
            identity, community.id, {"user": {"id": str(spammer.id)}}
        )
    with pytest.raises(PermissionDeniedError):
        blocked_users_service.search(identity, community.id)
    with pytest.raises(PermissionDeniedError):
        blocked_users_service.unblock(identity, community.id, str(spammer.id))


def test_user_outside_the_community_cannot_block(
    blocked_users_service, community, any_user, spammer, db
):
    """A user who is not a member can't block."""
    with pytest.raises(PermissionDeniedError):
        blocked_users_service.block(
            any_user.identity, community.id, {"user": {"id": str(spammer.id)}}
        )


def test_owner_cannot_block_when_feature_is_off(
    blocked_users_service, community, owner, spammer, blocking_disabled, db
):
    """With the config flag off, nobody can use blocking."""
    with pytest.raises(PermissionDeniedError):
        blocked_users_service.block(
            owner.identity, community.id, {"user": {"id": str(spammer.id)}}
        )
    with pytest.raises(PermissionDeniedError):
        blocked_users_service.search(owner.identity, community.id)


def test_cannot_block_the_same_user_twice(
    blocked_users_service, community, owner, spammer, db
):
    """Blocking a user who is already blocked fails."""
    data = {"user": {"id": str(spammer.id)}}
    blocked_users_service.block(owner.identity, community.id, data)

    with pytest.raises(UserAlreadyBlockedError):
        blocked_users_service.block(owner.identity, community.id, data)


def test_cannot_unblock_a_user_who_is_not_blocked(
    blocked_users_service, community, owner, spammer, db
):
    """Unblocking a user who isn't blocked fails."""
    with pytest.raises(UserNotBlockedError):
        blocked_users_service.unblock(owner.identity, community.id, str(spammer.id))


def test_cannot_block_an_unknown_user(blocked_users_service, community, owner, db):
    """Blocking a user ID that doesn't exist fails."""
    with pytest.raises(UserNotFoundError):
        blocked_users_service.block(
            owner.identity, community.id, {"user": {"id": "999999"}}
        )


def test_owner_cannot_block_themselves(blocked_users_service, community, owner, db):
    """An owner can't block themselves."""
    with pytest.raises(CannotBlockOwnerError):
        blocked_users_service.block(
            owner.identity, community.id, {"user": {"id": str(owner.id)}}
        )


def test_owner_cannot_block_another_owner(
    blocked_users_service, community, owner, create_member, spammer, db
):
    """An owner can't block another owner of the same community."""
    create_member(community._record.id, spammer.id, role="owner")

    with pytest.raises(CannotBlockOwnerError):
        blocked_users_service.block(
            owner.identity, community.id, {"user": {"id": str(spammer.id)}}
        )


def test_owner_can_block_a_member(
    blocked_users_service, community, owner, create_member, spammer, db
):
    """Members can be blocked. Their membership stays."""
    create_member(community._record.id, spammer.id, role="reader")

    result = blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    assert result.to_dict()["user"]["id"] == str(spammer.id)


def test_block_is_per_community(
    blocked_users_service,
    community,
    community_open_to_membership_requests,
    owner,
    spammer,
    db,
):
    """A block in one community doesn't show in another community."""
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    other_community_id = community_open_to_membership_requests.id
    result = blocked_users_service.search(owner.identity, other_community_id)
    assert result.total == 0


def test_unblock_returns_the_removed_block(
    blocked_users_service, community, owner, spammer, db
):
    """The result still works after the row is deleted and the session expires."""
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    result = blocked_users_service.unblock(
        owner.identity, community.id, str(spammer.id)
    )
    db.session.expire_all()

    assert result.to_dict()["user"]["username"] == "cheapseo99"
