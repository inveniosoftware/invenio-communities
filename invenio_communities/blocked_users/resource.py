# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""REST API for users blocked from a community."""

import marshmallow as ma
from flask import flash, g
from flask_resources import (
    HTTPJSONException,
    JSONDeserializer,
    JSONSerializer,
    RequestBodyParser,
    Resource,
    ResourceConfig,
    ResponseHandler,
    create_error_handler,
    resource_requestctx,
    response_handler,
    route,
)
from invenio_i18n import gettext as _
from invenio_records_resources.resources.errors import ErrorHandlersMixin
from invenio_records_resources.resources.records.resource import (
    request_data,
    request_view_args,
)
from invenio_records_resources.services.base.config import ConfiguratorMixin

from .errors import (
    CannotBlockOwnerError,
    UserAlreadyBlockedError,
    UserNotBlockedError,
    UserNotFoundError,
)


def get_display_name(user):
    """Return the full name of a dumped user, or else the username.

    For example: "Best SEO Deals".
    """
    if user.get("full_name"):
        return user["full_name"]
    return user.get("username")


def bad_request(error):
    """Return a 400 response with the error message."""
    return HTTPJSONException(code=400, description=str(error))


def not_found(error):
    """Return a 404 response with the error message."""
    return HTTPJSONException(code=404, description=str(error))


class BlockedUsersResourceConfig(ResourceConfig, ConfiguratorMixin):
    """Blocked users resource configuration."""

    blueprint_name = "community_blocked_users"
    url_prefix = ""
    routes = {
        "list": "/communities/<pid_value>/blocked-users",
        "item": "/communities/<pid_value>/blocked-users/<user_id>",
    }
    request_view_args = {
        "pid_value": ma.fields.UUID(),
        "user_id": ma.fields.Int(),
    }
    request_body_parsers = {"application/json": RequestBodyParser(JSONDeserializer())}
    default_content_type = "application/json"
    response_handlers = {
        "application/json": ResponseHandler(JSONSerializer()),
        "application/vnd.inveniordm.v1+json": ResponseHandler(JSONSerializer()),
    }
    default_accept_mimetype = "application/json"
    error_handlers = {
        UserNotFoundError: create_error_handler(bad_request),
        UserAlreadyBlockedError: create_error_handler(bad_request),
        CannotBlockOwnerError: create_error_handler(bad_request),
        UserNotBlockedError: create_error_handler(not_found),
    }


class BlockedUsersResource(ErrorHandlersMixin, Resource):
    """List, block and unblock users of a community."""

    def __init__(self, config, service):
        """Initialise the resource."""
        super().__init__(config)
        self.service = service

    def create_url_rules(self):
        """Create the URL rules."""
        routes = self.config.routes
        return [
            route("GET", routes["list"], self.search),
            route("POST", routes["list"], self.block),
            route("DELETE", routes["item"], self.unblock),
        ]

    @request_view_args
    @response_handler(many=True)
    def search(self):
        """List the users blocked from the community."""
        result = self.service.search(
            g.identity, resource_requestctx.view_args["pid_value"]
        )
        return result.to_dict(), 200

    @request_view_args
    @request_data
    @response_handler()
    def block(self):
        """Block a user from the community."""
        result = self.service.block(
            g.identity,
            resource_requestctx.view_args["pid_value"],
            resource_requestctx.data or {},
        )
        blocked = result.to_dict()

        name = get_display_name(blocked["user"])
        flash(_("%(name)s is blocked from this community.", name=name), "success")

        return blocked, 201

    @request_view_args
    def unblock(self):
        """Unblock a user."""
        result = self.service.unblock(
            g.identity,
            resource_requestctx.view_args["pid_value"],
            resource_requestctx.view_args["user_id"],
        )
        unblocked = result.to_dict()

        name = get_display_name(unblocked["user"])
        flash(_("%(name)s is unblocked.", name=name), "success")

        return "", 204
