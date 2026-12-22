/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { i18next } from "@translations/invenio_communities/i18next";
import debounce from "lodash/debounce";
import PropTypes from "prop-types";
import { useMemo, useState } from "react";
import { Dropdown } from "semantic-ui-react";
import { UsersApi } from "../api/UsersApi";

/**
 * Turn a user from the users API into a dropdown option.
 */
function userToOption(user) {
  const fullName = user.profile?.full_name;
  const username = user.username;

  let text = username;
  if (fullName) {
    text = `${fullName} (${username})`;
  }

  return {
    key: user.id,
    value: user.id,
    text: text,
    user: { id: user.id, username: username, full_name: fullName },
  };
}

/**
 * Search field to pick the user to block.
 */
export const UserSearchDropdown = ({ onSelect }) => {
  const [options, setOptions] = useState([]);
  const [loading, setLoading] = useState(false);

  const searchUsers = useMemo(() => {
    const usersApi = new UsersApi();

    return debounce(async (query) => {
      if (query.length < 2) {
        return;
      }
      setLoading(true);
      try {
        const response = await usersApi.suggestUsers(query);
        const users = response.data.hits.hits;
        setOptions(users.map(userToOption));
      } finally {
        setLoading(false);
      }
    }, 300);
  }, []);

  const handleChange = (event, { value }) => {
    const selectedOption = options.find((option) => option.value === value);
    onSelect(selectedOption.user);
  };

  return (
    <Dropdown
      id="blocked-user-search"
      fluid
      search
      selection
      loading={loading}
      options={options}
      placeholder={i18next.t("Search by name or username")}
      noResultsMessage={i18next.t("No users found.")}
      onSearchChange={(event, { searchQuery }) => searchUsers(searchQuery)}
      onChange={handleChange}
    />
  );
};

UserSearchDropdown.propTypes = {
  onSelect: PropTypes.func.isRequired,
};
