/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { i18next } from "@translations/invenio_communities/i18next";
import { useEffect, useState } from "react";
import { Icon, Label } from "semantic-ui-react";

const labelStyle = {
  backgroundColor: "#fdecea",
  color: "#9f3a38",
  border: "1px solid #e0b4b4",
  fontWeight: 700,
  whiteSpace: "nowrap",
  boxShadow: "0 1px 3px rgba(159, 58, 56, 0.25)",
  transition: "transform 250ms ease-out, opacity 250ms ease-out",
};

/**
 * Light red "Blocked" tag shown next to a user's name.
 *
 * It starts small and grows to its size when it appears, so the owner
 * notices it right after blocking.
 */
export const BlockedLabel = () => {
  const [isShown, setIsShown] = useState(false);

  useEffect(() => {
    const frame = window.requestAnimationFrame(() => setIsShown(true));
    return () => window.cancelAnimationFrame(frame);
  }, []);

  let animationStyle = { transform: "scale(0.6)", opacity: 0 };
  if (isShown) {
    animationStyle = { transform: "scale(1)", opacity: 1 };
  }

  return (
    <Label size="small" className="ml-10" style={{ ...labelStyle, ...animationStyle }}>
      <Icon name="ban" />
      {i18next.t("Blocked")}
    </Label>
  );
};
