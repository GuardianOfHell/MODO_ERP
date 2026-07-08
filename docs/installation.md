# Встановлення

## Локальний Docker

```bash
cp .env.example .env
```

У `.env` обов'язково змініть `POSTGRES_PASSWORD`. `ODOO_DB_NAME` має
збігатися з назвою бази, яку створите у web manager або CLI install.
Якщо використовуєте database manager, задайте `admin_passwd` у захищеному
runtime `odoo.conf`, а не як CLI argument.

```bash
docker compose pull
docker compose up -d
docker compose ps
docker compose logs --tail=100 odoo
```

Odoo доступний на <http://localhost:8069>. PostgreSQL назовні не
публікується.

## Створення бази

1. Відкрийте `/database/manager`.
2. Master Password — значення `admin_passwd` з runtime `odoo.conf`, якщо воно задане.
3. Database Name — значення `ODOO_DB_NAME`, типово `modo_erp`.
4. Email/password — облікові дані першого адміністратора.
5. Language — Ukrainian, Country — Ukraine.
6. Для demo залиште demo data ввімкненими; для production — вимкніть.

## Встановлення addons

В Apps оновіть список і знайдіть:

- **UA ERP Core Base**;
- **UA ERP Documents**;
- **UA ERP Inventory**.

Core встановлюється першим. Інші модулі незалежні один від одного. Install
inventory підтягне standard `stock` і `product`, але не sales/accounting.

CLI для порожньої test DB:

```bash
docker compose run --rm odoo odoo \
  -d modo_erp_test \
  -i ua_core_base,ua_documents,ua_inventory \
  --stop-after-init
```

## Environment variables

| Змінна | Призначення |
|---|---|
| `POSTGRES_DB` | bootstrap DB контейнера, типово `postgres` |
| `POSTGRES_USER` | DB user локального середовища |
| `POSTGRES_PASSWORD` | DB password |
| `ODOO_DB_NAME` | назва ERP database/scripts target |
| `ODOO_PORT` | host port |
| `BACKUP_DIR` | каталог backup |

## Troubleshooting

```bash
docker compose config
docker compose logs db
docker compose logs odoo
docker compose exec db pg_isready -U odoo -d postgres
```

- `connection refused`: дочекайтеся healthy DB або перевірте credentials;
- module not found: перевірте mounts і `addons_path`;
- XML/registry error: дивіться перший traceback, виправте addon, потім update;
- stale code: `docker compose restart odoo`;
- database selector відкритий у production: встановіть `list_db=False` і
  правильний `dbfilter` у захищеному runtime config.

Не видаляйте Docker volumes для “виправлення” помилки: це втрачає database або
filestore. Спочатку backup і діагностика.
