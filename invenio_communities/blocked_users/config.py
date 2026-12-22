# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Service configuration for users blocked from a community."""

from invenio_records_resources.services.base.config import (
    ConfiguratorMixin,
    FromConfig,
    ServiceConfig,
)

from ..permissions import CommunityPermissionPolicy
from .results import BlockedUserItem, BlockedUserList
from .schema import BlockedUserSchema


class BlockedUsersServiceConfig(ServiceConfig, ConfiguratorMixin):
    """Blocked users service configuration."""

    service_id = "community-blocked-users"

    permission_policy_cls = FromConfig(
        "COMMUNITIES_PERMISSION_POLICY", default=CommunityPermissionPolicy
    )

    schema = BlockedUserSchema

    result_item_cls = BlockedUserItem

    result_list_cls = BlockedUserList
