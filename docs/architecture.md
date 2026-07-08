# Архітектура

## Мета

Платформа є набором незалежних Odoo addons. Odoo core не змінюється. Модулі
встановлюються лише коли потрібний відповідний бізнес-контур; приховування меню
не замінює модульність.

## Три шари

```text
Custom product layer
  ua_documents   ua_inventory   [future independent addons]
          \       /
          ua_core_base
                |
Localization adapter layer
  custom UA fields/forms + optional reviewed OCA addons
                |
Platform layer
  Odoo Community 18.0 + PostgreSQL 15
```

### Platform

`base`, `web`, `mail`, `contacts`, `product`; `stock` з'являється лише з
warehouse contour. `sale_management`, `purchase`, `account`, CRM та HR не
встановлюються базовим модулем.

### Localization

`ua_core_base` надає безпечний мінімум українських реквізитів. OCA modules
додаються як optional dependency лише після compatibility/license review.
Повна accounting localization має бути окремим addon/набором addon.

### Product

| Модуль | Прямі залежності | Статус |
|---|---|---|
| `ua_core_base` | `base`, `contacts`, `mail` | MVP |
| `ua_documents` | `ua_core_base`, `mail` | MVP |
| `ua_inventory` | `ua_core_base`, `stock`, `product` | MVP |
| `ua_sales` | `ua_core_base`, `sale_management` | план |
| `ua_accounting_base` | `ua_core_base`, `account` | після audit |
| `ua_tax_reports` | `ua_accounting_base` | після legal audit |
| `ua_crm` | `ua_core_base`, `crm` | план |
| `ua_hr` | `ua_core_base`, `hr` | план |
| `ua_payroll` | `ua_hr` + reviewed payroll base | окремий проєкт |
| `ua_reports` | конкретні source modules | план |
| `ua_integration_api` | тільки потрібні domain modules | план |
| `ua_migration_tools` | domain-specific adapters | план |
| `ua_client_branding` | `web`, `ua_core_base` | план |

Залежності спрямовані вниз. `ua_core_base` ніколи не залежить від optional
контурів. Cross-domain зв'язок реалізується малим bridge addon, а не взаємними
depends.

## Дані та multi-company

- бізнес-записи документів мають `company_id`;
- global record rule обмежує документи й складський report дозволеними
  компаніями;
- standard stock logic, reservations і moves не дублюються;
- attachments зберігаються штатним `ir.attachment`/chatter;
- report balances є read-only SQL view над `stock.quant`.

## Security

Функціональні ролі:

- Administrator — повні права custom modules і технічне адміністрування;
- Director — читання звітів, робота й погодження документів;
- Accountant — контрагенти, первинні документи та доступні звіти;
- Sales Manager — контрагенти й документи у поточному MVP;
- Warehouse User — standard stock user, операції й залишки;
- Read-only User — read-only custom business models.

ACL і record rules є серверними. Меню лише покращують UX. Слід врахувати, що
стандартні Odoo groups можуть давати ширші права на стандартні моделі; перед
production ролі перевіряються access-matrix тестами для фактичного набору
встановлених addons.

## Додавання модуля

1. Визначити bounded context і власника даних.
2. Додати лише прямі manifest dependencies.
3. Створити ACL, company rules, views, demo та tests.
4. Перевірити install, upgrade і uninstall на staging.
5. Якщо потрібні два contours, створити `ua_<a>_<b>_bridge`.
6. Оновити dependency table і license register.

Деталі — у [module-guidelines.md](module-guidelines.md).

## Production і масштабування

Початково: Nginx/HTTPS → Odoo workers → PostgreSQL, окремі backup storage,
monitoring і staging. Масштабування: збільшення workers після вимірювання,
окремий DB server, object/backup storage, connection pooling лише після
перевірки сумісності, replicas для аналітики, job queue для довгих інтеграцій.

## Ризики

### Технічні

- несумісність Odoo/OCA та складні major upgrades;
- нестабільні custom addons, помилкові depends і uninstall residue;
- performance SQL reports/integrations на великих даних;
- складність очищення й зіставлення 1C/BAS даних;
- breaking changes у views/ORM між Odoo versions.

Мітигація: pin versions, staging, automated install/upgrade tests, backup,
module ownership, migration scripts і dependency review.

### Ліцензійні

- AGPL obligations після додавання OCA addon;
- випадкове використання Enterprise code/assets;
- неправильне використання trademarks;
- несумісне змішування закритого custom code з AGPL dependencies.

### Бізнесові

- сильна інерція 1C/BAS і складні міграції клієнтів;
- великий support burden і довгий B2B sales cycle;
- потреба в бухгалтерах-консультантах;
- складне ціноутворення implementations та SLA.

### Legal

- accounting/tax compliance і регулярні зміни законодавства;
- КЕП та електронний документообіг;
- персональні дані, retention, location і доступ до customer data;
- трудове законодавство для майбутніх HR/payroll модулів.

