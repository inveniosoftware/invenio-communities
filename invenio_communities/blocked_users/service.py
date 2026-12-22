# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Service to block users from sending requests to a community."""

from invenio_access.permissions import system_user_id
from invenio_accounts.models import User
from invenio_db.uow import ModelCommitOp, ModelDeleteOp, unit_of_work
from invenio_records_resources.services import Service, ServiceSchemaWrapper

from ..communities.records.api import Community
from ..members.records.models import MemberModel
from ..proxies import current_roles
from .errors import (
    CannotBlockOwnerError,
    UserAlreadyBlockedError,
    UserNotBlockedError,
    UserNotFoundError,
)
from .models import CommunityBlockedUser


class BlockedUsersService(Service):
    """Block and unblock users from a community.

    A blocked user can't submit records to the community or ask to join it.
    """

    @property
    def schema(self):
        """Return the blocked user schema."""
        return ServiceSchemaWrapper(self, schema=self.config.schema)

    def search(self, identity, community_id):
        """List the users blocked from a community."""
        community = Community.pid.resolve(community_id)
        self.require_permission(identity, "manage_blocked_users", record=community)

        blocked_users = CommunityBlockedUser.list_for_community(community.id)

        return self.config.result_list_cls(
            self, identity, blocked_users, schema=self.schema
        )

    @unit_of_work()
    def block(self, identity, community_id, data, uow=None):
        """Block a user from a community.

        Example of ``data``: ``{"user": {"id": "12"}, "note": "Spam links"}``.
        """
        community = Community.pid.resolve(community_id)
        self.require_permission(identity, "manage_blocked_users", record=community)

        valid_data, _ = self.schema.load(
            data, context={"identity": identity}, raise_errors=True
        )
        user = self._get_user(valid_data["user"]["id"])

        if self._is_owner(community, user):
            raise CannotBlockOwnerError()

        existing_block = CommunityBlockedUser.get(community.id, user.id)
        if existing_block is not None:
            raise UserAlreadyBlockedError()

        blocked_user = CommunityBlockedUser(
            community_id=community.id,
            user_id=user.id,
            blocked_by_id=self._get_blocking_user_id(identity),
            note=valid_data["note"],
        )
        uow.register(ModelCommitOp(blocked_user))

        return self.config.result_item_cls(
            self, identity, blocked_user, schema=self.schema
        )

    @unit_of_work()
    def unblock(self, identity, community_id, user_id, uow=None):
        """Unblock a user, so they can submit and send requests again.

        Returns the block that was removed.
        """
        community = Community.pid.resolve(community_id)
        self.require_permission(identity, "manage_blocked_users", record=community)

        blocked_user = CommunityBlockedUser.get(community.id, user_id)
        if blocked_user is None:
            raise UserNotBlockedError()

        removed_block = self.config.result_item_cls(
            self, identity, blocked_user, schema=self.schema
        )
        removed_block.dump_now()
        uow.register(ModelDeleteOp(blocked_user))
        return removed_block

    def _get_user(self, user_id):
        """Return the user to block, or raise if they don't exist."""
        user = User.query.filter_by(id=user_id).one_or_none()
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def _is_owner(self, community, user):
        """Return True if the user is an owner of the community."""
        owner_membership = MemberModel.query.filter_by(
            community_id=community.id,
            user_id=user.id,
            role=current_roles.owner_role.name,
            active=True,
        ).first()
        return owner_membership is not None

    def _get_blocking_user_id(self, identity):
        """Return the ID of the user who blocks, or None for the system."""
        if identity.id == system_user_id:
            return None
        return identity.id
