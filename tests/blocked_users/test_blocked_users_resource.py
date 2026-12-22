# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Tests for the blocked users REST API."""


def blocked_users_url(community):
    """Return the API URL of the community's blocked users."""
    return f"/communities/{community.id}/blocked-users"


def test_owner_blocks_lists_and_unblocks(
    client, headers, community, owner, spammer, db
):
    """The full flow through the API: block, list, unblock."""
    client = owner.login(client)
    url = blocked_users_url(community)

    response = client.post(
        url,
        headers=headers,
        json={"user": {"id": str(spammer.id)}, "note": "Spam links"},
    )
    assert response.status_code == 201
    assert response.json["user"]["id"] == str(spammer.id)
    assert response.json["user"]["username"] == "cheapseo99"
    assert response.json["user"]["full_name"] == "Best SEO Deals"
    assert response.json["note"] == "Spam links"

    response = client.get(url, headers=headers)
    assert response.status_code == 200
    assert response.json["hits"]["total"] == 1
    assert response.json["hits"]["hits"][0]["user"]["id"] == str(spammer.id)

    response = client.delete(f"{url}/{spammer.id}", headers=headers)
    assert response.status_code == 204

    response = client.get(url, headers=headers)
    assert response.json["hits"]["total"] == 0


def test_anonymous_user_cannot_list(client, headers, community, db):
    """Anonymous users can't see who is blocked."""
    response = client.get(blocked_users_url(community), headers=headers)

    assert response.status_code == 403


def test_member_cannot_block(client, headers, community, members, spammer, db):
    """Only owners can block. A manager gets 403."""
    client = members["manager"].login(client)

    response = client.post(
        blocked_users_url(community),
        headers=headers,
        json={"user": {"id": str(spammer.id)}},
    )

    assert response.status_code == 403


def test_blocking_twice_is_a_bad_request(
    client, headers, community, owner, spammer, db
):
    """Blocking a user who is already blocked returns 400."""
    client = owner.login(client)
    data = {"user": {"id": str(spammer.id)}}
    client.post(blocked_users_url(community), headers=headers, json=data)

    response = client.post(blocked_users_url(community), headers=headers, json=data)

    assert response.status_code == 400


def test_blocking_an_owner_is_a_bad_request(client, headers, community, owner, db):
    """Blocking an owner returns 400."""
    client = owner.login(client)

    response = client.post(
        blocked_users_url(community),
        headers=headers,
        json={"user": {"id": str(owner.id)}},
    )

    assert response.status_code == 400


def test_blocking_an_unknown_user_is_a_bad_request(
    client, headers, community, owner, db
):
    """Blocking a user ID that doesn't exist returns 400."""
    client = owner.login(client)

    response = client.post(
        blocked_users_url(community),
        headers=headers,
        json={"user": {"id": "999999"}},
    )

    assert response.status_code == 400


def test_blocking_without_a_user_is_a_bad_request(
    client, headers, community, owner, db
):
    """The user is required."""
    client = owner.login(client)

    response = client.post(
        blocked_users_url(community), headers=headers, json={"note": "Spam"}
    )

    assert response.status_code == 400


def test_unblocking_a_user_who_is_not_blocked_is_not_found(
    client, headers, community, owner, spammer, db
):
    """Unblocking a user who isn't blocked returns 404."""
    client = owner.login(client)

    response = client.delete(
        f"{blocked_users_url(community)}/{spammer.id}", headers=headers
    )

    assert response.status_code == 404


def test_list_accepts_the_ui_json_type(client, headers, community, owner, db):
    """The UI's HTTP client asks for the InvenioRDM JSON type. It must work."""
    client = owner.login(client)
    ui_headers = {**headers, "accept": "application/vnd.inveniordm.v1+json"}

    response = client.get(blocked_users_url(community), headers=ui_headers)

    assert response.status_code == 200


def get_flashed_messages(client):
    """Return the flashed messages stored in the client's session."""
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_blocking_shows_a_success_message(
    client, headers, community, owner, spammer, db
):
    """After blocking, the next page shows a success banner."""
    client = owner.login(client)

    client.post(
        blocked_users_url(community),
        headers=headers,
        json={"user": {"id": str(spammer.id)}},
    )

    assert get_flashed_messages(client) == [
        ("success", "Best SEO Deals is blocked from this community.")
    ]


def test_unblocking_shows_a_success_message(
    client, headers, community, owner, spammer, db
):
    """After unblocking, the next page shows a success banner."""
    client = owner.login(client)
    url = blocked_users_url(community)
    client.post(url, headers=headers, json={"user": {"id": str(spammer.id)}})
    with client.session_transaction() as session:
        session.pop("_flashes", None)

    client.delete(f"{url}/{spammer.id}", headers=headers)

    assert get_flashed_messages(client) == [("success", "Best SEO Deals is unblocked.")]
