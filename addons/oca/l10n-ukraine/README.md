# OCA Ukrainian localization mount

This directory is intentionally empty except for this note. The official
`OCA/l10n-ukraine` 18.0 branch currently contains no installable localization
addons, so it is not cloned or required by the MVP.

Before adding any OCA addon:

1. verify the exact `18.0` branch and addon maturity;
2. inspect the addon's `__manifest__.py` dependencies and license;
3. pin a reviewed commit;
4. test installation, upgrade and uninstall on a staging database;
5. document AGPL or other license obligations.

The platform must remain runnable when this directory has no addons.

