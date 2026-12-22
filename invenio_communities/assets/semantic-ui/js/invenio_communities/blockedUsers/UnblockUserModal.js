/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { i18next } from "@translations/invenio_communities/i18next";
import PropTypes from "prop-types";
import { useState } from "react";
import { Button, Message, Modal } from "semantic-ui-react";
import { BlockedUsersApi } from "../api/BlockedUsersApi";
import { getDisplayName, getErrorMessage } from "./utils";

/**
 * Confirmation to unblock a user.
 */
export const UnblockUserModal = ({ community, user, open, onClose, onUnblocked }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const unblockUser = async () => {
    setLoading(true);
    setError(null);
    try {
      const api = new BlockedUsersApi(community.id);
      await api.unblock(user.id);
      onUnblocked(user);
    } catch (unblockError) {
      setError(getErrorMessage(unblockError));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal open={open} onClose={onClose} size="tiny" role="dialog">
      <Modal.Header>
        {i18next.t("Unblock {{name}}?", { name: getDisplayName(user) })}
      </Modal.Header>
      <Modal.Content>
        <p>
          {i18next.t(
            "They will be able to submit records and ask to join this community again."
          )}
        </p>
        {error && <Message negative>{error}</Message>}
      </Modal.Content>
      <Modal.Actions>
        <Button content={i18next.t("Cancel")} onClick={onClose} />
        <Button
          primary
          content={i18next.t("Unblock")}
          loading={loading}
          disabled={loading}
          onClick={unblockUser}
        />
      </Modal.Actions>
    </Modal>
  );
};

UnblockUserModal.propTypes = {
  community: PropTypes.shape({ id: PropTypes.string.isRequired }).isRequired,
  user: PropTypes.shape({
    id: PropTypes.string.isRequired,
    username: PropTypes.string,
  }).isRequired,
  open: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
  onUnblocked: PropTypes.func.isRequired,
};
