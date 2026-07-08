# MODO ERP — модульна українська ERP-платформа

MVP-фундамент ERP для українського малого та середнього бізнесу на базі
Odoo Community 18.0, PostgreSQL 15, Python і Docker Compose. Це незалежний
продуктовий шар над open-source платформою: ядро Odoo не змінюється, Enterprise
код не використовується, а кожний бізнес-контур встановлюється окремо.

> MVP не заявляє повної відповідності українському бухгалтерському, податковому
> або трудовому законодавству. Для продуктивного обліку потрібні окремий
> функціональний проєкт та аудит бухгалтера/юриста.

## Склад MVP

- `ua_core_base` — компанії, контрагенти, українські реквізити, ролі та меню;
- `ua_documents` — незалежний реєстр документів і погодження;
- `ua_inventory` — складські реквізити та оперативний звіт залишків;
- Docker Compose для Odoo Community 18.0 + PostgreSQL 15;
- backup, restore та update scripts;
- архітектурна й операційна документація.

## Вимоги

- Docker Engine 24+ із Docker Compose v2;
- орієнтовно 4 GB RAM для локальної демонстрації;
- вільний порт `8069`;
- Bash для службових скриптів (Linux, macOS або WSL).

## Швидкий старт

```bash
cp .env.example .env
# Змініть усі паролі у .env
docker compose up -d
docker compose ps
```

Відкрийте <http://localhost:8069/database/manager> і створіть базу з назвою,
заданою в `ODOO_DB_NAME` (типово `modo_erp`). Якщо database manager просить
master password, задайте `admin_passwd` у захищеному runtime `odoo.conf`.
Для клієнтської демонстрації залиште demo data увімкненими.

Потім:

1. увійдіть як адміністратор;
2. відкрийте **Apps**;
3. виконайте **Update Apps List** (за потреби ввімкніть developer mode);
4. встановіть **UA ERP Core Base**;
5. окремо встановіть **UA ERP Documents** та/або **UA ERP Inventory**.

Залежності Odoo встановить автоматично. Жодний optional бізнес-контур не має
`auto_install=True`.

## Addons path

Конфігурація монтує:

```text
/usr/lib/python3/dist-packages/odoo/addons
/mnt/extra-addons/custom
/mnt/extra-addons/oca/l10n-ukraine
```

OCA localization mount навмисно порожній: офіційна гілка 18.0 наразі не містить
готових addon-модулів і не є залежністю MVP.

## Оновлення модулів

```bash
chmod +x scripts/*.sh
./scripts/update-modules.sh
MODULES=ua_documents ./scripts/update-modules.sh
```

Перед оновленням продуктивної бази зробіть backup і перевірте зміни на staging.

## Backup і restore

```bash
./scripts/backup.sh

RESTORE_CONFIRM=YES \
DATABASE_BACKUP=./backups/modo_erp_YYYYMMDDTHHMMSSZ.dump \
FILESTORE_BACKUP=./backups/modo_erp_YYYYMMDDTHHMMSSZ_filestore.tar.gz \
./scripts/restore.sh
```

Restore зупиняє Odoo, видаляє цільову базу і відновлює її. Без
`RESTORE_CONFIRM=YES` операція не запускається.

## Перевірка

```bash
docker compose config
python -m compileall addons/custom
docker compose run --rm odoo odoo \
  -d modo_erp_test \
  -i ua_core_base,ua_documents,ua_inventory \
  --test-enable --stop-after-init
```

Для integration test потрібна окрема порожня база та запущений PostgreSQL.
Не запускайте тестову інсталяцію проти продуктивної бази.

## Типові проблеми

- **Apps не бачить модулі:** оновіть Apps List і перевірте
  `docker compose logs odoo`.
- **Порт зайнятий:** змініть `ODOO_PORT` у `.env`.
- **Database creation error:** перевірте `POSTGRES_*`, `admin_passwd` у runtime config і
  healthcheck контейнера `db`.
- **Permission denied для scripts:** виконайте `chmod +x scripts/*.sh` або
  запускайте `bash scripts/backup.sh`.
- **Після зміни Python/XML нічого не змінилось:** перезапустіть контейнер і
  виконайте module update.

## Документація

- [Рішення pre-flight](docs/preflight-decision.md)
- [Архітектура](docs/architecture.md)
- [Встановлення](docs/installation.md)
- [Правила модулів](docs/module-guidelines.md)
- [Ліцензії](docs/license-notes.md)
- [Production](docs/production.md)
- [Стратегія міграції](docs/migration-strategy.md)
- [Бізнес-модель](docs/business-model.md)

## Ліцензія

Custom addons у цьому репозиторії декларують `LGPL-3`. Odoo Community має
ліцензію LGPLv3. OCA repositories/addons можуть мати AGPLv3 або інші ліцензії;
ліцензію потрібно перевіряти в `__manifest__.py` кожного addon перед
включенням. Деталі — у [docs/license-notes.md](docs/license-notes.md).
