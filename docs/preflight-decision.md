# Pre-flight рішення

Дата перевірки: 6 липня 2026 року.

## Вибрана версія

**Odoo Community 18.0** і **PostgreSQL 15**.

Причини:

- 18.0 є зрілою підтримуваною гілкою з офіційним Docker image;
- 19.0 новіша, але має більший ризик змін API та міграційної незрілості для
  старту продуктового MVP;
- 17.0 стабільна, але дає коротший горизонт підтримки;
- Odoo 18 документує Community як LGPLv3 та має актуальну on-premise схему.

Образ `odoo:18.0` не pin-иться за patch digest у локальному MVP, аби отримувати
bugfix builds. У production image digest треба зафіксувати й оновлювати через
контрольований staging.

## OCA/l10n-ukraine

Офіційний repository має гілки 17.0, 18.0 і 19.0, але перевірена гілка 18.0
містить лише repository scaffolding, без готових installable localization
addons. Вона не є критичною залежністю MVP.

Fallback:

- українські поля та довідникові адаптації ізольовані в `ua_core_base`;
- localization-specific документи мають додаватися окремими addon-модулями;
- складська й документна логіка не імпортує OCA код;
- порожній OCA mount не впливає на запуск;
- повний облік, податки та legal forms відкладені до аудиту.

## Залежності

Критичні:

- Odoo Community 18.0 (`base`, `contacts`, `mail`, `product`, `stock`);
- PostgreSQL 15;
- Docker Compose v2.

Optional:

- OCA Ukrainian addons після появи, license/maturity review і pin commit;
- `sale_management` лише разом з майбутнім `ua_sales`;
- `account` лише разом з окремим audited accounting contour.

## Ліцензійне рішення

- не використовувати й не копіювати Enterprise code;
- custom MVP addons — LGPL-3;
- OCA repository декларує AGPL-3.0, але кожний addon може мати свою ліцензію;
- до inclusion перевіряти `license` і `depends` у manifest кожного addon;
- продукт не брендувати словом “Odoo”; Odoo згадується як open-source
  платформа;
- це технічний огляд, не юридична консультація.

## Blocking risks

Для технічного MVP blocker відсутній. Для заяв про повну українську
локалізацію blockers є: відсутність зрілого OCA 18.0 набору, відсутність
бухгалтерського/legal audit, податкових звітів, КЕП/ЕДО та сертифікованих форм.

Джерела:

- <https://www.odoo.com/documentation/18.0/administration.html>
- <https://github.com/odoo/docker>
- <https://github.com/OCA/l10n-ukraine>
- <https://github.com/OCA/l10n-ukraine/tree/18.0>

