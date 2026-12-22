# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Service results for users blocked from a community."""

from invenio_records_resources.services.base.results import (
    ServiceItemResult,
    ServiceListResult,
)


class BlockedUserItem(ServiceItemResult):
    """One blocked user."""

    def __init__(self, service, identity, blocked_user, schema):
        """Initialise the result."""
        self._service = service
        self._identity = identity
        self._blocked_user = blocked_user
        self._schema = schema
        self._data = None

    def dump_now(self):
        """Dump the block now, while its database row can still be read."""
        self._data = self._schema.dump(
            self._blocked_user, context={"identity": self._identity}
        )

    def to_dict(self):
        """Return the block as a dictionary."""
        if self._data is None:
            self.dump_now()
        return self._data


class BlockedUserList(ServiceListResult):
    """All blocked users of a community."""

    def __init__(self, service, identity, blocked_users, schema):
        """Initialise the result."""
        self._service = service
        self._identity = identity
        self._blocked_users = blocked_users
        self._schema = schema

    @property
    def total(self):
        """Return the number of blocked users."""
        return len(self._blocked_users)

    @property
    def hits(self):
        """Yield each blocked user as a dictionary."""
        for blocked_user in self._blocked_users:
            yield self._schema.dump(blocked_user, context={"identity": self._identity})

    def to_dict(self):
        """Return the list as a dictionary.

        For example: ``{"hits": {"hits": [...], "total": 1}}``.
        """
        return {"hits": {"hits": list(self.hits), "total": self.total}}
