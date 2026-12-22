# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Schema for users blocked from a community."""

from marshmallow import Schema, fields
from marshmallow.validate import Length
from marshmallow_utils.fields import SanitizedUnicode


class BlockedUserReferenceSchema(Schema):
    """A user in a block: the blocked user, or the owner who blocked.

    Dumped from a ``User`` model, for example:
    ``{"id": "12", "username": "cheapseo99", "full_name": "Best SEO Deals"}``.
    """

    id = fields.String(required=True)
    username = fields.String(dump_only=True)
    full_name = fields.Method("get_full_name", dump_only=True)

    def get_full_name(self, user):
        """Return the full name from the user profile, if any."""
        profile = user.user_profile or {}
        return profile.get("full_name")


class BlockedUserSchema(Schema):
    """A user blocked from a community.

    Loads ``{"user": {"id": "12"}, "note": "Spam links"}``.
    """

    user = fields.Nested(BlockedUserReferenceSchema, required=True)
    note = SanitizedUnicode(
        load_default=None, allow_none=True, validate=Length(max=2000)
    )
    blocked_by = fields.Nested(
        BlockedUserReferenceSchema, dump_only=True, allow_none=True
    )
    created = fields.DateTime(dump_only=True)
