/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { i18next } from "@translations/invenio_communities/i18next";

/**
 * Return a message to show for a failed API call.
 *
 * For example: "Owners of the community can't be blocked from it."
 */
export function getErrorMessage(error) {
  const responseMessage = error?.response?.data?.message;
  if (responseMessage) {
    return responseMessage;
  }
  return i18next.t("Something went wrong. Please try again.");
}

/**
 * Return the name to show for a user: the full name, or else the username.
 */
export function getDisplayName(user) {
  if (user.full_name) {
    return user.full_name;
  }
  return user.username;
}
