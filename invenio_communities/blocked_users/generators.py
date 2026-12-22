# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Permission generator that keeps blocked users out of a community."""

from flask import current_app
from flask_principal import UserNeed
from invenio_records_permissions.generators import Generator

from .models import CommunityBlockedUser


def find_community_id(record=None, community_id=None):
    """Return the community ID from the permission arguments.

    ``record`` is a community record, or a community search hit (a dict) when
    the UI serializer checks permissions.
    """
    record_id = getattr(record, "id", None)
    if record_id is not None:
        return record_id

    if community_id is not None:
        return community_id

    if isinstance(record, dict):
        return record.get("id")

    return None


class BlockedFromCommunity(Generator):
    """Takes the permission away from users blocked from the community.

    It gives no permission to anyone. It only removes it from blocked users,
    and only when ``COMMUNITIES_BLOCKED_USERS_ENABLED`` is on.
    """

    def needs(self, **kwargs):
        """Give no needs."""
        return []

    def excludes(self, record=None, community_id=None, **kwargs):
        """Exclude each blocked user of the community."""
        if not current_app.config.get("COMMUNITIES_BLOCKED_USERS_ENABLED"):
            return []

        community_id = find_community_id(record, community_id)
        if community_id is None:
            return []

        blocked_user_ids = CommunityBlockedUser.get_blocked_user_ids(community_id)
        return [UserNeed(user_id) for user_id in blocked_user_ids]
