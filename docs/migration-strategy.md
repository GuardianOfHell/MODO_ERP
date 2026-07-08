# Стратегія міграції

## Принцип

Міграція — окремий ETL-процес: extract → normalize → validate → dry run →
reconcile → production import. Не імпортувати “як є” без mapping і журналу.

## Формати

Початково підтримувати Odoo-native CSV/XLSX imports. Майбутній
`ua_migration_tools` має додати staging models, repeatable mappings, error log
і idempotent loaders; він не повинен бути dependency основних модулів.

## Черговість

1. companies, users і dictionaries;
2. partners: type, ЄДРПОУ/ІПН, addresses, contacts;
3. product categories, UoM, products, internal codes;
4. warehouses і locations;
5. opening stock через контрольовані inventory adjustments;
6. open documents/operations;
7. historical data лише за окремою цінністю та retention вимогами.

## Validation

- encoding UTF-8, normalized whitespace/phones/emails;
- required fields, digit formats, duplicate ЄДРПОУ/ІПН;
- unique external migration key;
- valid UoM/category/tax mappings;
- totals and row counts before/after;
- stock quantity reconciliation by product/location;
- rejected-row CSV із reason, source key і batch ID;
- sign-off process owner/accountant.

## 1C/BAS

Не обіцяти універсальний converter. Конфігурації, custom directories,
registries, UUIDs і accounting semantics відрізняються. Для кожного клієнта:

- inventory source configuration and extensions;
- agree scope/cutover date;
- export to documented neutral tables;
- map references and documents;
- run multiple rehearsals;
- freeze source, final delta, reconcile, approve;
- зберегти read-only archive source за legal policy.

Повні проводки, податки, зарплата і historical accounting не входять у MVP та
потребують українського accounting/legal audit.

