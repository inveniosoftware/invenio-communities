/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { i18next } from "@translations/invenio_communities/i18next";
import PropTypes from "prop-types";
import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { Button } from "semantic-ui-react";
import { BlockedUsersApi } from "../api/BlockedUsersApi";
import { BlockedLabel } from "./BlockedLabel";
import { BlockUserModal } from "./BlockUserModal";
import { UnblockUserModal } from "./UnblockUserModal";
import { useElementById } from "./useElementById";

/**
 * Check if the current user can manage blocks, and if `user` is blocked.
 *
 * Only owners can list the blocked users, so a failed list means the
 * current user isn't an owner and sees nothing.
 */
async function loadBlockState(community, user) {
  const api = new BlockedUsersApi(community.id);
  try {
    const response = await api.list();
    const blockedUsers = response.data.hits.hits;
    const isBlocked = blockedUsers.some((blocked) => blocked.user.id === user.id);
    return { canManage: true, isBlocked: isBlocked };
  } catch (error) {
    return { canManage: false, isBlocked: false };
  }
}

/**
 * Shows the "Blocked" tag next to the creator's name in the request sidebar.
 */
const CreatorBlockedLabel = () => {
  const creatorElement = useElementById("request-creator");
  if (!creatorElement) {
    return null;
  }
  return createPortal(<BlockedLabel />, creatorElement);
};

/**
 * "Block user" button next to the request actions, for owners only.
 *
 * After blocking or unblocking, the page reloads and shows the success
 * message from the server. A blocked creator gets a "Blocked" tag next to
 * their name, and the button becomes "Unblock user".
 */
export const BlockUserButton = ({ community, user }) => {
  const [canManage, setCanManage] = useState(false);
  const [isBlocked, setIsBlocked] = useState(false);
  const [blockModalOpen, setBlockModalOpen] = useState(false);
  const [unblockModalOpen, setUnblockModalOpen] = useState(false);

  useEffect(() => {
    loadBlockState(community, user).then((state) => {
      setCanManage(state.canManage);
      setIsBlocked(state.isBlocked);
    });
  }, [community, user]);

  if (!canManage) {
    return null;
  }

  const reloadPage = () => window.location.reload();

  return (
    <>
      {isBlocked && <CreatorBlockedLabel />}

      {isBlocked && (
        <Button
          basic
          size="medium"
          icon="undo"
          labelPosition="left"
          content={i18next.t("Unblock user")}
          onClick={() => setUnblockModalOpen(true)}
        />
      )}

      {!isBlocked && (
        <Button
          basic
          size="medium"
          icon="ban"
          labelPosition="left"
          content={i18next.t("Block user")}
          onClick={() => setBlockModalOpen(true)}
        />
      )}

      <BlockUserModal
        community={community}
        user={user}
        open={blockModalOpen}
        onClose={() => setBlockModalOpen(false)}
        onBlocked={reloadPage}
      />
      <UnblockUserModal
        community={community}
        user={user}
        open={unblockModalOpen}
        onClose={() => setUnblockModalOpen(false)}
        onUnblocked={reloadPage}
      />
    </>
  );
};

BlockUserButton.propTypes = {
  community: PropTypes.shape({
    id: PropTypes.string.isRequired,
    title: PropTypes.string.isRequired,
  }).isRequired,
  user: PropTypes.shape({
    id: PropTypes.string.isRequired,
    username: PropTypes.string,
    full_name: PropTypes.string,
  }).isRequired,
};
