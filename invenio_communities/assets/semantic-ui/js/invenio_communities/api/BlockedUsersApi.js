/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { http } from "react-invenio-forms";

/**
 * API client for the users blocked from one community.
 */
export class BlockedUsersApi {
  constructor(communityId) {
    this.communityId = communityId;
  }

  get endpoint() {
    return `/api/communities/${this.communityId}/blocked-users`;
  }

  list = async () => {
    return await http.get(this.endpoint);
  };

  block = async (userId, note) => {
    const payload = { user: { id: String(userId) } };
    if (note) {
      payload.note = note;
    }
    return await http.post(this.endpoint, payload);
  };

  unblock = async (userId) => {
    return await http.delete(`${this.endpoint}/${userId}`);
  };
}
