/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { createRoot } from "react-dom/client";
import { BlockedUsersSettings } from "./BlockedUsersSettings";

const domContainer = document.getElementById("blocked-users-app");
const community = JSON.parse(domContainer.dataset.community);

const root = createRoot(domContainer);
root.render(<BlockedUsersSettings community={community} />);
