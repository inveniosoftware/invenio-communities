# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Tests that the Requests tab hides requests from blocked users."""


def request_titles(result):
    """Return the titles of the requests in a search result."""
    hits = result.to_dict()["hits"]["hits"]
    return sorted(hit["title"] for hit in hits)


def test_requests_tab_hides_requests_from_blocked_users(
    blocked_users_service,
    community_service,
    fresh_community,
    owner,
    spammer,
    any_user,
    send_request,
    db,
):
    """Once a user is blocked, their requests disappear from the list."""
    send_request(spammer, fresh_community)
    send_request(any_user, fresh_community)
    blocked_users_service.block(
        owner.identity, fresh_community.id, {"user": {"id": str(spammer.id)}}
    )

    result = community_service.search_community_requests(
        owner.identity, fresh_community.id, exclude_blocked_users=True
    )

    assert request_titles(result) == [f"Request from {any_user.email}"]


def test_other_searches_still_see_requests_from_blocked_users(
    blocked_users_service,
    community_service,
    fresh_community,
    owner,
    spammer,
    send_request,
    db,
):
    """Without the option, for example in the deletion check, nothing is hidden."""
    send_request(spammer, fresh_community)
    blocked_users_service.block(
        owner.identity, fresh_community.id, {"user": {"id": str(spammer.id)}}
    )

    result = community_service.search_community_requests(
        owner.identity, fresh_community.id
    )

    assert request_titles(result) == ["Request from spammer@example.org"]


def test_nothing_is_hidden_when_feature_is_off(
    blocked_users_service,
    community_service,
    fresh_community,
    owner,
    spammer,
    send_request,
    app,
    db,
):
    """A block saved earlier doesn't hide anything while the flag is off."""
    send_request(spammer, fresh_community)
    blocked_users_service.block(
        owner.identity, fresh_community.id, {"user": {"id": str(spammer.id)}}
    )
    app.config["COMMUNITIES_BLOCKED_USERS_ENABLED"] = False

    try:
        result = community_service.search_community_requests(
            owner.identity, fresh_community.id, exclude_blocked_users=True
        )
    finally:
        app.config["COMMUNITIES_BLOCKED_USERS_ENABLED"] = True

    assert request_titles(result) == ["Request from spammer@example.org"]


def test_requests_api_hides_requests_from_blocked_users(
    client,
    headers,
    blocked_users_service,
    fresh_community,
    owner,
    spammer,
    any_user,
    send_request,
    db,
):
    """The Requests tab uses the API, which hides requests from blocked users."""
    send_request(spammer, fresh_community)
    send_request(any_user, fresh_community)
    blocked_users_service.block(
        owner.identity, fresh_community.id, {"user": {"id": str(spammer.id)}}
    )
    client = owner.login(client)

    response = client.get(
        f"/communities/{fresh_community.id}/requests", headers=headers
    )

    assert response.status_code == 200
    titles = [hit["title"] for hit in response.json["hits"]["hits"]]
    assert titles == [f"Request from {any_user.email}"]
