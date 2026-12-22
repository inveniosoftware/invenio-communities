# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Database model for users blocked from a community."""

from invenio_accounts.models import User
from invenio_db import db
from sqlalchemy_utils.types import UUIDType


class CommunityBlockedUser(db.Model, db.Timestamp):
    """A user blocked from sending requests to a community.

    Deleting the community or the user deletes the block. Deleting the owner
    who blocked keeps the block, without saying who made it.
    """

    __tablename__ = "communities_blocked_users"

    __table_args__ = (db.UniqueConstraint("community_id", "user_id"),)

    id = db.Column(db.Integer, primary_key=True)

    community_id = db.Column(
        UUIDType,
        db.ForeignKey("communities_metadata.id", ondelete="CASCADE"),
        nullable=False,
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(User.id, ondelete="CASCADE"),
        nullable=False,
    )

    blocked_by_id = db.Column(
        db.Integer,
        db.ForeignKey(User.id, ondelete="SET NULL"),
        nullable=True,
    )

    note = db.Column(db.Text, nullable=True)

    user = db.relationship(User, foreign_keys=[user_id])

    blocked_by = db.relationship(User, foreign_keys=[blocked_by_id])

    @classmethod
    def get(cls, community_id, user_id):
        """Return the block of a user in a community, or None."""
        query = cls.query.filter_by(community_id=community_id, user_id=user_id)
        return query.one_or_none()

    @classmethod
    def list_for_community(cls, community_id):
        """Return the blocks of a community, newest first."""
        query = cls.query.filter_by(community_id=community_id)
        return query.order_by(cls.created.desc()).all()

    @classmethod
    def get_blocked_user_ids(cls, community_id):
        """Return the IDs of the users blocked from a community.

        For example: ``[12, 57]``.
        """
        query = db.session.query(cls.user_id).filter_by(community_id=community_id)
        return [row.user_id for row in query]
