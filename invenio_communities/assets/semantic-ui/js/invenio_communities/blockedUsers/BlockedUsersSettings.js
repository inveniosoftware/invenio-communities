/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { i18next } from "@translations/invenio_communities/i18next";
import { DateTime } from "luxon";
import PropTypes from "prop-types";
import { useCallback, useEffect, useState } from "react";
import { Button, Grid, Header, Loader, Message, Table } from "semantic-ui-react";
import { BlockedUsersApi } from "../api/BlockedUsersApi";
import { BlockUserModal } from "./BlockUserModal";
import { UnblockUserModal } from "./UnblockUserModal";
import { getDisplayName, getErrorMessage } from "./utils";

/**
 * Format the date a user was blocked, for example "22 Dec 2026".
 */
function formatBlockedDate(isoDate) {
  return DateTime.fromISO(isoDate).toLocaleString(DateTime.DATE_MED);
}

const BlockedUserRow = ({ blockedUser, onUnblockClick }) => {
  const user = blockedUser.user;
  const blockedBy = blockedUser.blocked_by;

  let blockedByName = i18next.t("System");
  if (blockedBy) {
    blockedByName = getDisplayName(blockedBy);
  }

  return (
    <Table.Row>
      <Table.Cell>
        <b>{getDisplayName(user)}</b>
        <div className="text-muted">{user.username}</div>
      </Table.Cell>
      <Table.Cell>{blockedByName}</Table.Cell>
      <Table.Cell>{formatBlockedDate(blockedUser.created)}</Table.Cell>
      <Table.Cell>{blockedUser.note}</Table.Cell>
      <Table.Cell textAlign="right">
        <Button
          basic
          size="small"
          content={i18next.t("Unblock")}
          onClick={() => onUnblockClick(user)}
        />
      </Table.Cell>
    </Table.Row>
  );
};

BlockedUserRow.propTypes = {
  blockedUser: PropTypes.object.isRequired,
  onUnblockClick: PropTypes.func.isRequired,
};

/**
 * Settings page that lists the users blocked from a community.
 */
export const BlockedUsersSettings = ({ community }) => {
  const [blockedUsers, setBlockedUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [blockModalOpen, setBlockModalOpen] = useState(false);
  const [userToUnblock, setUserToUnblock] = useState(null);

  const loadBlockedUsers = useCallback(async () => {
    setLoading(true);
    try {
      const api = new BlockedUsersApi(community.id);
      const response = await api.list();
      setBlockedUsers(response.data.hits.hits);
      setError(null);
    } catch (listError) {
      setError(getErrorMessage(listError));
    } finally {
      setLoading(false);
    }
  }, [community.id]);

  useEffect(() => {
    loadBlockedUsers();
  }, [loadBlockedUsers]);

  const reloadPage = () => window.location.reload();

  return (
    <>
      <Grid>
        <Grid.Row>
          <Grid.Column mobile={16} tablet={11} computer={11}>
            <Header as="h2" size="medium">
              {i18next.t("Blocked users")}
            </Header>
            <p className="text-muted">
              {i18next.t(
                "Blocked users can't submit records to this community or ask to join it. They aren't told they are blocked."
              )}
            </p>
          </Grid.Column>
          <Grid.Column mobile={16} tablet={5} computer={5} textAlign="right">
            <Button
              primary
              icon="ban"
              labelPosition="left"
              content={i18next.t("Block a user")}
              onClick={() => setBlockModalOpen(true)}
            />
          </Grid.Column>
        </Grid.Row>
      </Grid>

      {error && <Message negative>{error}</Message>}

      {loading && <Loader active inline="centered" />}

      {!loading && blockedUsers.length === 0 && (
        <Message>{i18next.t("No users are blocked from this community.")}</Message>
      )}

      {!loading && blockedUsers.length > 0 && (
        <Table>
          <Table.Header>
            <Table.Row>
              <Table.HeaderCell>{i18next.t("User")}</Table.HeaderCell>
              <Table.HeaderCell>{i18next.t("Blocked by")}</Table.HeaderCell>
              <Table.HeaderCell>{i18next.t("Date")}</Table.HeaderCell>
              <Table.HeaderCell>{i18next.t("Note")}</Table.HeaderCell>
              <Table.HeaderCell />
            </Table.Row>
          </Table.Header>
          <Table.Body>
            {blockedUsers.map((blockedUser) => (
              <BlockedUserRow
                key={blockedUser.user.id}
                blockedUser={blockedUser}
                onUnblockClick={setUserToUnblock}
              />
            ))}
          </Table.Body>
        </Table>
      )}

      {blockModalOpen && (
        <BlockUserModal
          community={community}
          open={blockModalOpen}
          onClose={() => setBlockModalOpen(false)}
          onBlocked={reloadPage}
        />
      )}

      {userToUnblock && (
        <UnblockUserModal
          community={community}
          user={userToUnblock}
          open={!!userToUnblock}
          onClose={() => setUserToUnblock(null)}
          onUnblocked={reloadPage}
        />
      )}
    </>
  );
};

BlockedUsersSettings.propTypes = {
  community: PropTypes.shape({
    id: PropTypes.string.isRequired,
    title: PropTypes.string.isRequired,
  }).isRequired,
};
