/*
 * SPDX-FileCopyrightText: 2026 CERN.
 * SPDX-License-Identifier: MIT
 */

import { useEffect, useState } from "react";

/**
 * Return the page element with this ID, once another React app renders it.
 *
 * The request page sidebar is rendered by invenio-requests, after this code
 * starts. We watch the page until the element exists, and keep watching in
 * case that app renders it again.
 */
export function useElementById(elementId) {
  const [element, setElement] = useState(() => document.getElementById(elementId));

  useEffect(() => {
    const observer = new MutationObserver(() => {
      setElement(document.getElementById(elementId));
    });
    observer.observe(document.body, { childList: true, subtree: true });
    return () => observer.disconnect();
  }, [elementId]);

  return element;
}
