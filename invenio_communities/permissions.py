# SPDX-FileCopyrightText: 2016-2024 CERN.
# SPDX-FileCopyrightText: 2021 Graz University of Technology.
# SPDX-FileCopyrightText: 2021 TU Wien.
# SPDX-FileCopyrightText: 2022 Northwestern University.
# SPDX-FileCopyrightText: 2026 CESNET, z.s.p.o.
# SPDX-License-Identifier: MIT

"""Community permissions."""

from invenio_administration.generators import Administration
from invenio_records_permissions.generators import (
    AnyUser,
    AuthenticatedUser,
    Disable,
    IfConfig,
    SameAs,
    SystemProcess,
)
from invenio_records_permissions.policies import BasePermissionPolicy
from invenio_users_resources.services.generators import GroupsEnabled
from invenio_users_resources.services.permissions import UserManager

from .blocked_users.generators import BlockedFromCommunity
from .generators import (
    AllowedMemberTypes,
    AuthenticatedUserButNotCommunityMember,
    CommunityCurators,
    CommunityManagers,
    CommunityManagersForRole,
    CommunityMembers,
    CommunityOwners,
    CommunitySelfMember,
    IfCommunityAllowsMembershipRequests,
    IfCommunityDeleted,
    IfRecordSubmissionPolicyClosed,
    IfRestricted,
    ReviewPolicy,
)


# Permission Policy
class CommunityPermissionPolicy(BasePermissionPolicy):
    """Permissions for Community CRUD operations."""

    # Community
    can_create = [AuthenticatedUser(), SystemProcess()]

    can_read = [
        IfRestricted("visibility", then_=[CommunityMembers()], else_=[AnyUser()]),
        SystemProcess(),
    ]

    # Used for search filtering of deleted records
    # cannot be implemented inside can_read - otherwise permission will
    # kick in before tombstone renders
    can_read_deleted = [
        IfCommunityDeleted(
            then_=[UserManager, SystemProcess()], else_=SameAs("can_read")
        )
    ]

    can_update = [CommunityOwners(), SystemProcess()]

    can_delete = SameAs("can_update")

    can_purge = SameAs("can_update")

    can_manage_collections = [
        IfConfig(
            "COMMUNITIES_COLLECTIONS_ENABLED",
            then_=SameAs("can_update") + [CommunityManagers()],
            else_=[Disable()],
        )
    ]

    can_rename = SameAs("can_update")

    can_manage_access = [
        IfConfig("COMMUNITIES_ALLOW_RESTRICTED", then_=SameAs("can_update"), else_=[]),
    ]

    can_create_restricted = [
        IfConfig("COMMUNITIES_ALLOW_RESTRICTED", then_=SameAs("can_create"), else_=[]),
    ]

    can_search = [AnyUser(), SystemProcess()]

    can_search_user_communities = [AuthenticatedUser(), SystemProcess()]

    can_search_requests = [CommunityManagers(), CommunityCurators(), SystemProcess()]

    can_submit_record = [
        IfRecordSubmissionPolicyClosed(
            then_=[CommunityMembers()],
            else_=[
                IfRestricted(
                    "visibility",
                    then_=[CommunityMembers()],
                    else_=[AuthenticatedUser()],
                ),
            ],
        ),
        SystemProcess(),
        BlockedFromCommunity(),
    ]

    # who can include a record directly, without a review
    can_include_directly = [
        ReviewPolicy(
            closed_=[Disable()],
            open_=[CommunityCurators()],
            members_=[CommunityMembers()],
        ),
        SystemProcess(),
    ]

    # Members related permissions
    can_members_add = [
        CommunityManagersForRole(),
        AllowedMemberTypes("group"),
        GroupsEnabled("group"),
        SystemProcess(),
    ]
    can_members_manage = [
        CommunityManagers(),
        SystemProcess(),
    ]
    can_members_update = [  # Ability to update a single membership
        CommunityManagersForRole(),
        CommunitySelfMember(),
        SystemProcess(),
    ]
    can_members_bulk_update = [  # Ability to use membership update api
        CommunityMembers(),
        SystemProcess(),
    ]
    can_members_delete = SameAs("can_members_update")
    can_members_bulk_delete = SameAs("can_members_bulk_update")
    can_members_search = [
        CommunityMembers(),
        SystemProcess(),
    ]
    can_members_search_public = [
        IfRestricted(
            "visibility",
            then_=[CommunityMembers()],
            else_=[
                IfRestricted(
                    "members_visibility",
                    then_=[CommunityMembers()],
                    else_=[AnyUser()],
                ),
            ],
        ),
        SystemProcess(),
    ]
    can_members_invite = [
        CommunityManagersForRole(),
        AllowedMemberTypes("user", "email"),
        SystemProcess(),
    ]
    can_invite_owners = [CommunityOwners(), SystemProcess()]
    can_search_invites = [CommunityManagers(), SystemProcess()]
    # request_membership permission is based on configuration, community settings and
    # identity. At end of the day, it's convenient for this permission to answer
    # if allowed by also checking if possible at all. In other words, even a superuser
    # is disallowed if the app config or community setting turned the feature off.
    can_request_membership = [
        IfCommunityAllowsMembershipRequests(
            # TODO: Refactor to add NotCommunityCandidate()
            then_=[AuthenticatedUserButNotCommunityMember()],
            else_=[Disable()],
        ),
        BlockedFromCommunity(),
    ]

    # Blocking users from sending requests to the community
    can_manage_blocked_users = [
        IfConfig(
            "COMMUNITIES_BLOCKED_USERS_ENABLED",
            then_=[CommunityOwners(), SystemProcess()],
            else_=[Disable()],
        )
    ]

    # For search, it might have been useful to let any non-UI cases, but that is too
    # finicky
    can_search_membership_requests = [
        IfCommunityAllowsMembershipRequests(
            then_=[CommunityManagers(), SystemProcess()], else_=[Disable()]
        )
    ]

    # Abilities for featured communities
    can_featured_search = [AnyUser(), SystemProcess()]

    featured_managers = [Administration(), SystemProcess()]

    can_featured_list = SameAs("featured_managers")
    can_featured_create = SameAs("featured_managers")
    can_featured_update = SameAs("featured_managers")
    can_featured_delete = SameAs("featured_managers")

    # Used to hide at the moment the `is_verified` field. It should be set to
    # correct permissions based on which the field will be exposed only to moderators
    can_moderate = [SystemProcess()]

    # Permissions to crud community theming
    can_set_theme = [SystemProcess()]
    can_delete_theme = SameAs("can_set_theme")

    # Permissions to set if communities can have children
    can_manage_children = [SystemProcess()]

    # Permission for assigning a parent community
    can_manage_parent = [Administration(), SystemProcess()]


def can_perform_action(community, context):
    """Check if the given action is available on the request."""
    action = context.get("action")
    identity = context.get("identity")
    permission_policy_cls = context.get("permission_policy_cls")
    permission = permission_policy_cls(action, community=community)
    return permission.allows(identity)
