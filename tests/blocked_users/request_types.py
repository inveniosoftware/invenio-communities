# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Request type used only in the blocked users tests."""

from invenio_requests.customizations import RequestType


class UserToCommunityRequest(RequestType):
    """A request from a user to a community, like a record submission."""

    type_id = "test-user-to-community"
    name = "Test user to community"

    creator_can_be_none = False
    topic_can_be_none = True
    allowed_creator_ref_types = ["user"]
    allowed_receiver_ref_types = ["community"]
    allowed_topic_ref_types = []
