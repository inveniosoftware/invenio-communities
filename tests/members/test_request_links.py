# -*- coding: utf-8 -*-
#
# Copyright (C) 2026 CERN.
#
# Invenio-Communities is free software; you can redistribute it and/or modify
# it under the terms of the MIT License; see LICENSE file for more details.

"""Tests for the links of invitation and membership request types."""

from types import SimpleNamespace

import pytest
from invenio_records_resources.services.base import links as links_module
from invenio_requests.services.events.config import request_event_anchor
from invenio_requests.services.links import RequestTypeDependentEndpointLink

from invenio_communities.members.services import request as request_module
from invenio_communities.members.services.request import (
    CommunityInvitation,
    MembershipRequestRequestType,
)


@pytest.fixture()
def fake_urls(monkeypatch):
    """Expose the endpoint and anchor received by the URL builder."""

    def _url_for(endpoint, *, _method=None, _anchor=None, **values):
        url = f"https://example.org/{endpoint}/{values['request_pid_value']}"
        return f"{url}#{_anchor}" if _anchor else url

    monkeypatch.setattr(links_module, "invenio_url_for", _url_for)
    monkeypatch.setattr(
        request_module, "get_cached_community_slug", lambda community_id: "my-comm"
    )


def _context(created_by_current_user):
    """Context as given to the links of a request type."""
    creator = "42" if created_by_current_user else "7"
    request = SimpleNamespace(
        id="req-1",
        created_by=SimpleNamespace(reference_dict={"user": creator}),
        topic=SimpleNamespace(reference_dict={"community": "community-id"}),
    )
    return {"request": request, "identity": SimpleNamespace(id=42)}


def _self_html(request_type, event, created_by_current_user):
    link = RequestTypeDependentEndpointLink(
        key="self_html",
        request_retriever=lambda obj, vars: vars.get("request"),
        request_type_retriever=lambda obj, vars: request_type,
        request_event_retriever=lambda obj, vars: obj,
        anchor=request_event_anchor,
    )
    return link.expand(event, _context(created_by_current_user))


@pytest.mark.parametrize(
    "request_type", [CommunityInvitation, MembershipRequestRequestType]
)
@pytest.mark.parametrize("created_by_current_user", [True, False])
def test_comment_link_has_anchor(fake_urls, request_type, created_by_current_user):
    """The link of a comment must point to the comment itself."""
    event = SimpleNamespace(id="ev-1", parent_id=None)
    url = _self_html(request_type, event, created_by_current_user)
    assert url.endswith("/req-1#commentevent-ev-1")


@pytest.mark.parametrize(
    "request_type", [CommunityInvitation, MembershipRequestRequestType]
)
def test_reply_link_has_anchor(fake_urls, request_type):
    """The link of a reply must include the id of its parent comment."""
    event = SimpleNamespace(id="ev-1", parent_id="parent-1")
    url = _self_html(request_type, event, False)
    assert url.endswith("/req-1#commentevent-parent-1_ev-1")


@pytest.mark.parametrize(
    "request_type", [CommunityInvitation, MembershipRequestRequestType]
)
def test_request_link_has_no_anchor(fake_urls, request_type):
    """The link of the request itself must not get an anchor."""
    link = RequestTypeDependentEndpointLink(
        key="self_html",
        request_retriever=lambda obj, vars: vars.get("request"),
        request_type_retriever=lambda obj, vars: request_type,
    )
    url = link.expand(SimpleNamespace(id="req-1"), _context(False))
    assert "#" not in url
