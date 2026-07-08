# Planned modules

## ua_sales

Future sales contour. It will depend on `ua_core_base` and `sale_management`,
with no reverse dependency from core.

## ua_reports

Reports should be split or bridged by their source business modules instead of
pulling every contour into one dependency graph.

## ua_integration_api

API scope, authentication, rate limits and data ownership must be designed
before a manifest is introduced.

## ua_migration_tools

Migration tooling scope is tracked in `docs/migration-strategy.md`.

## ua_client_branding

Client branding must remain optional and must not alter Odoo core or misuse
third-party trademarks.
