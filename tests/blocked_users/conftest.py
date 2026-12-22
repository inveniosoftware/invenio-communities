# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Pytest configuration for blocked users tests."""

from datetime import datetime, timezone

import pytest
from invenio_access.permissions import system_identity
from invenio_requests.proxies import current_requests_service

from invenio_communities.proxies import current_communities

from .request_types import UserToCommunityRequest


@pytest.fixture(scope="module")
def extra_entry_points(extra_entry_points):
    """Add a request type from a user to a community."""
    entry_points = dict(extra_entry_points)
    entry_points["invenio_requests.types"] = [
        "test_user_to_community = tests.blocked_users.request_types:UserToCommunityRequest",  # noqa
    ]
    return entry_points


@pytest.fixture(scope="module")
def app_config(app_config):
    """Turn on blocking users from communities."""
    app_config["COMMUNITIES_BLOCKED_USERS_ENABLED"] = True
    return app_config


@pytest.fixture(scope="module")
def blocked_users_service(app):
    """Service to block and unblock users."""
    return current_communities.blocked_users_service


@pytest.fixture()
def spammer(create_user):
    """A user who sends spam requests to communities."""
    return create_user(
        {
            "email": "spammer@example.org",
            "username": "cheapseo99",
            "user_profile": {"full_name": "Best SEO Deals"},
        }
    )


@pytest.fixture()
def blocking_disabled(app):
    """Turn off blocking users for one test."""
    app.config["COMMUNITIES_BLOCKED_USERS_ENABLED"] = False
    yield
    app.config["COMMUNITIES_BLOCKED_USERS_ENABLED"] = True


@pytest.fixture()
def fresh_community(community_service, owner, minimal_community, location):
    """A new community for each test, so search results don't mix."""
    data = dict(minimal_community)
    timestamp = str(datetime.now(timezone.utc).timestamp()).replace(".", "-")
    data["slug"] = f"fresh-{timestamp}"
    community = community_service.create(owner.identity, data)
    owner.refresh()
    return community


@pytest.fixture()
def send_request():
    """Factory that sends a request from a user to a community."""

    def _send_request(user, community):
        request = current_requests_service.create(
            system_identity,
            {"title": f"Request from {user.email}"},
            UserToCommunityRequest,
            receiver=community._record,
            creator=user.user,
        )
        current_requests_service.execute_action(user.identity, request.id, "submit")
        current_requests_service.record_cls.index.refresh()
        return request

    return _send_request
