# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Errors for blocking users from a community."""

from invenio_i18n import gettext as _

from ..errors import CommunityError


class UserNotFoundError(CommunityError):
    """The user to block doesn't exist."""

    def __init__(self, user_id):
        """Initialise error."""
        super().__init__(_("User %(user_id)s does not exist.", user_id=user_id))


class UserAlreadyBlockedError(CommunityError):
    """The user is already blocked from the community."""

    def __init__(self):
        """Initialise error."""
        super().__init__(_("This user is already blocked from the community."))


class UserNotBlockedError(CommunityError):
    """The user isn't blocked from the community."""

    def __init__(self):
        """Initialise error."""
        super().__init__(_("This user is not blocked from the community."))


class CannotBlockOwnerError(CommunityError):
    """Owners of the community can't be blocked from it."""

    def __init__(self):
        """Initialise error."""
        super().__init__(_("Owners of the community can't be blocked from it."))
