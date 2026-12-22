# SPDX-FileCopyrightText: 2016-2026 CERN.
# SPDX-FileCopyrightText: 2026 KTH Royal Institute of Technology.
# SPDX-License-Identifier: MIT

"""JS/CSS bundles for communities.

You include one of the bundles in a page like the example below (using
`comunities` bundle as an example):

```html
{{ webpack['communities.js']}}
```

"""

from invenio_assets.webpack import WebpackThemeBundle

communities = WebpackThemeBundle(
    __name__,
    "assets",
    default="semantic-ui",
    themes={
        "semantic-ui": dict(
            entry={
                "invenio-communities-header": "./js/invenio_communities/community/header/index.js",
                "invenio-communities-new": "./js/invenio_communities/community/new.js",
                "invenio-communities-privileges": "./js/invenio_communities/settings/privileges/index.js",
                "invenio-communities-profile": "./js/invenio_communities/settings/profile/index.js",
                "invenio-communities-submission-policy": "./js/invenio_communities/settings/submissionPolicy/index.js",
                "invenio-communities-settings-pages": "./js/invenio_communities/settings/pages/index.js",
                "invenio-communities-requests": "./js/invenio_communities/requests/index.js",
                "invenio-communities-frontpage": "./js/invenio_communities/community/frontpage.js",
                "invenio-communities-search": "./js/invenio_communities/community/search.js",
                "invenio-communities-members": "./js/invenio_communities/members/members/member_view/index.js",
                "invenio-communities-members-manager": "./js/invenio_communities/members/members/manager_view/index.js",
                "invenio-communities-members-public": "./js/invenio_communities/members/members/public_view/index.js",
                "invenio-communities-invitations": "./js/invenio_communities/members/invitations/index.js",
                "invenio-communities-membership-requests": "./js/invenio_communities/members/membership_requests/index.js",
                "invenio-communities-carousel": "./js/invenio_communities/community/communitiesCarousel/index.js",
                "invenio-communities-admin-search": "./js/invenio_communities/administration/search.js",
                "invenio-communities-featured": "./js/invenio_communities/community/featuredCommunities/index.js",
                "invenio-communities-admin-featured": "./js/invenio_communities/administration/details.js",
                "invenio-communities-subcommunities": "./js/invenio_communities/subcommunity/search.js",
                "invenio-communities-subcommunities-new": "./js/invenio_communities/subcommunity/new.js",
                "invenio-communities-blocked-users": "./js/invenio_communities/blockedUsers/settings.js",
                "invenio-communities-block-user-button": "./js/invenio_communities/blockedUsers/requestButton.js",
            },
            dependencies={
                "@semantic-ui-react/css-patch": "^1.0.0",
                "react-invenio-forms": "^5.0.0",
                "axios": "^1.7.7",
                "formik": "^2.4.9",
                "i18next": "^27.1.1",
                "@hugerte/hugerte-react": "^2.0.2",
                "i18next-browser-languagedetector": "^8.3.0",
                "lodash": "^4.17.0",
                "luxon": "^1.23.0",
                "path": "^0.12.0",
                "prop-types": "^15.7.0",
                "qs": "^6.9.0",
                "react": "^18.3.1",
                "react-dom": "^18.3.1",
                "react-i18next": "^18.0.1",
                "react-redux": "^7.2.0",
                "react-searchkit": "^4.0.0",
                "redux": "^4.0.0",
                "redux-thunk": "^2.3.0",
                "semantic-ui-css": "^2.5.0",
                "semantic-ui-react": "^3.0.0-beta.2",
                "hugerte": "^1.0.10",
                "yup": "^0.32.11",
            },
            aliases={
                # Define Semantic-UI theme configuration needed by
                # Invenio-Theme in order to build Semantic UI (in theme.js
                # entry point). theme.config itself is provided by
                # cookiecutter-invenio-rdm.
                "@js/invenio_communities": "js/invenio_communities",
                "@translations/invenio_communities": "translations/invenio_communities",
            },
        ),
    },
)
