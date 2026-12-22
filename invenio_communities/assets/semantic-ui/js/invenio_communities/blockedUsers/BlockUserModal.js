/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { i18next } from "@translations/invenio_communities/i18next";
import PropTypes from "prop-types";
import { useState } from "react";
import { Button, Form, Message, Modal } from "semantic-ui-react";
import { BlockedUsersApi } from "../api/BlockedUsersApi";
import { UserSearchDropdown } from "./UserSearchDropdown";
import { getDisplayName, getErrorMessage } from "./utils";

/**
 * Confirmation to block a user from a community.
 *
 * When `user` is given (from a request page), the modal blocks that user.
 * Without it (from the settings page), the owner first searches for a user.
 */
export const BlockUserModal = ({ community, user, open, onClose, onBlocked }) => {
  const [selectedUser, setSelectedUser] = useState(user);
  const [note, setNote] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const closeModal = () => {
    setError(null);
    setNote("");
    onClose();
  };

  const blockUser = async () => {
    setLoading(true);
    setError(null);
    try {
      const api = new BlockedUsersApi(community.id);
      await api.block(selectedUser.id, note);
      setNote("");
      onBlocked(selectedUser);
    } catch (blockError) {
      setError(getErrorMessage(blockError));
    } finally {
      setLoading(false);
    }
  };

  let headerText = i18next.t("Block a user");
  if (user) {
    headerText = i18next.t("Block {{name}} from {{community}}?", {
      name: getDisplayName(user),
      community: community.title,
    });
  }

  return (
    <Modal open={open} onClose={closeModal} size="small" role="dialog">
      <Modal.Header>{headerText}</Modal.Header>
      <Modal.Content>
        <Form>
          {!user && (
            <Form.Field required>
              <label htmlFor="blocked-user-search">{i18next.t("User")}</label>
              <UserSearchDropdown onSelect={setSelectedUser} />
            </Form.Field>
          )}
          <p>{i18next.t("They will no longer be able to:")}</p>
          <ul>
            <li>{i18next.t("submit records to this community")}</li>
            <li>{i18next.t("ask to join this community")}</li>
          </ul>
          <Message info size="small">
            {i18next.t(
              "We don't notify them. Their open requests and records already in the community stay. You can unblock them any time in Settings › Blocked users."
            )}
          </Message>
          <Form.TextArea
            id="blocked-user-note"
            label={i18next.t("Note for other owners (optional)")}
            value={note}
            rows={2}
            onChange={(event, { value }) => setNote(value)}
          />
          {selectedUser && !user && (
            <p>
              {i18next.t("You are blocking {{name}}.", {
                name: getDisplayName(selectedUser),
              })}
            </p>
          )}
        </Form>
        {error && <Message negative>{error}</Message>}
      </Modal.Content>
      <Modal.Actions>
        <Button content={i18next.t("Cancel")} onClick={closeModal} />
        <Button
          negative
          icon="ban"
          labelPosition="left"
          content={i18next.t("Block user")}
          loading={loading}
          disabled={!selectedUser || loading}
          onClick={blockUser}
        />
      </Modal.Actions>
    </Modal>
  );
};

BlockUserModal.propTypes = {
  community: PropTypes.shape({
    id: PropTypes.string.isRequired,
    title: PropTypes.string.isRequired,
  }).isRequired,
  user: PropTypes.shape({
    id: PropTypes.string.isRequired,
    username: PropTypes.string,
    full_name: PropTypes.string,
  }),
  open: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
  onBlocked: PropTypes.func.isRequired,
};

BlockUserModal.defaultProps = {
  user: null,
};
