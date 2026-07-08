# Правила розробки модулів

## Naming і структура

Custom business addons: `ua_<bounded_context>`. Bridge:
`ua_<context_a>_<context_b>_bridge`. Technical names, Python і comments —
англійською; user-facing labels та demo — українською.

Мінімальна структура:

```text
module/
  __init__.py
  __manifest__.py
  models/__init__.py
  security/security.xml
  security/ir.model.access.csv
  views/
  data/
  demo/
  i18n/uk_UA.po
  tests/
  README.md
```

## Manifest

Завжди задавати `name`, `summary`, semantic Odoo version, `category`, `author`,
`license`, `depends`, `data`, `demo`, `installable`, `application`,
`auto_install`. Depends — тільки прямі imports, inherited models/views та
required XML IDs.

Optional contour не може бути dependency core module. `auto_install=False` за
замовчуванням. License перевіряється для кожної external dependency.

## Моделі

- використовувати standard Odoo model, якщо він уже володіє процесом;
- не дублювати stock moves, reservations, partners або attachments;
- додавати `company_id`, indexes і tracking лише за бізнес-потребою;
- SQL view models — `_auto=False`, read-only ACL, deterministic `id`;
- version-dependent integration ізолювати adapter/bridge addon;
- constraints мають давати зрозуміле user message.

## Security

Для кожної нової persistent model:

1. ACL за ролями;
2. record rules для company/ownership scope;
3. server-side checks для privileged transitions;
4. tests для allowed/denied operations;
5. меню з відповідними groups.

Приховане меню не є security. Права Odoo additive: перевіряйте всі implied
standard groups у повній install profile.

## Views і data

- Odoo 18 використовує `list`, не legacy `tree`, у нових views;
- не використовувати removed dynamic `attrs`/`states`;
- XPath має прив'язуватися до стабільного standard field/node;
- configuration data — `noupdate="1"` лише якщо upgrades не повинні
  перезаписувати customer changes;
- demo references мають бути локальними або стабільними core XML IDs;
- legal fields мають явно позначати validation/compliance limits.

## Tests і lifecycle

Мінімум:

- Python compile і XML parse;
- clean database install;
- model/business transition tests;
- upgrade попередньої supported revision;
- uninstall optional addon;
- multi-company access check;
- backup/restore smoke test.

Merge заборонений, якщо новий модуль створює circular dependency або змушує
встановити непотрібний business contour.

## README модуля

Описати purpose, features, direct dependencies, roles, configuration,
limitations, demo та uninstall/migration caveats.

