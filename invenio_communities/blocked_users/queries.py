# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Search queries about users blocked from a community."""

from flask import current_app
from invenio_search.engine import dsl

from .models import CommunityBlockedUser


def requests_from_blocked_users_query(community_id):
    """Return a search query that matches requests sent by blocked users.

    Returns None when blocking is off or nobody is blocked. For example:
    ``Q("terms", **{"created_by.user": ["12", "57"]})``.
    """
    if not current_app.config.get("COMMUNITIES_BLOCKED_USERS_ENABLED"):
        return None

    blocked_user_ids = CommunityBlockedUser.get_blocked_user_ids(community_id)
    if not blocked_user_ids:
        return None

    blocked_user_ids_as_text = [str(user_id) for user_id in blocked_user_ids]
    return dsl.Q("terms", **{"created_by.user": blocked_user_ids_as_text})
