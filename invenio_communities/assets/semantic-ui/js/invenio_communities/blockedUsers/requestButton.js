/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { createRoot } from "react-dom/client";
import { BlockUserButton } from "./BlockUserButton";

const domContainer = document.getElementById("community-block-user");

if (domContainer) {
  const community = JSON.parse(domContainer.dataset.community);
  const user = JSON.parse(domContainer.dataset.user);

  const root = createRoot(domContainer);
  root.render(<BlockUserButton community={community} user={user} />);
}
