# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Tests that a blocked user can't submit records or ask to join."""

import pytest
from invenio_records_resources.services.errors import PermissionDeniedError

from invenio_communities.proxies import current_communities


def can_submit_record(identity, community_id, community_record):
    """Check the permission the upload form and rdm-records use."""
    policy_cls = current_communities.service.config.permission_policy_cls
    permission = policy_cls(
        "submit_record",
        community_id=community_id,
        record=community_record,
    )
    return permission.allows(identity)


def test_blocked_user_cannot_submit_records(
    blocked_users_service, community, owner, spammer, db
):
    """Before the block the user can submit, after it they can't."""
    community_record = community._record
    assert can_submit_record(spammer.identity, community.id, community_record)

    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    assert not can_submit_record(spammer.identity, community.id, community_record)


def test_blocked_user_cannot_submit_when_record_is_a_search_hit(
    blocked_users_service, community, owner, spammer, db
):
    """The UI serializer passes a dict instead of a record. Same result."""
    community_hit = community.to_dict()
    assert can_submit_record(spammer.identity, community.id, community_hit)

    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    assert not can_submit_record(spammer.identity, community.id, community_hit)


def test_other_users_can_still_submit(
    blocked_users_service, community, owner, spammer, any_user, db
):
    """Blocking one user doesn't affect anyone else."""
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    assert can_submit_record(any_user.identity, community.id, community._record)


def test_unblocked_user_can_submit_again(
    blocked_users_service, community, owner, spammer, db
):
    """After unblocking, the user can submit again."""
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )
    blocked_users_service.unblock(owner.identity, community.id, str(spammer.id))

    assert can_submit_record(spammer.identity, community.id, community._record)


def test_block_is_ignored_when_feature_is_off(
    blocked_users_service, community, owner, spammer, blocking_disabled, app, db
):
    """A block saved earlier has no effect while the flag is off."""
    app.config["COMMUNITIES_BLOCKED_USERS_ENABLED"] = True
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )
    app.config["COMMUNITIES_BLOCKED_USERS_ENABLED"] = False

    assert can_submit_record(spammer.identity, community.id, community._record)


def test_blocked_member_cannot_submit_records(
    blocked_users_service, community, owner, create_member, spammer, db
):
    """A blocked member keeps the membership but can't submit."""
    create_member(community._record.id, spammer.id, role="reader")
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    assert not can_submit_record(spammer.identity, community.id, community._record)


def test_blocked_user_cannot_request_membership(
    blocked_users_service,
    community_open_to_membership_requests,
    member_service,
    owner,
    spammer,
    db,
):
    """A blocked user can't ask to join the community."""
    community = community_open_to_membership_requests
    blocked_users_service.block(
        owner.identity, community.id, {"user": {"id": str(spammer.id)}}
    )

    with pytest.raises(PermissionDeniedError):
        member_service.request_membership(
            spammer.identity, community.id, {"message": "Let me in"}
        )
