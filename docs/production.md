# Production deployment

## Рекомендована схема

```text
User
  ↓
Browser
  ↓ HTTPS
Nginx + TLS + request limits
  ↓                  ↘ /websocket/
Odoo HTTP workers      Odoo gevent worker
  ↓
PostgreSQL (private network / dedicated volume)
  ↓
Encrypted off-host backups + restore tests
```

Локальний `docker-compose.yml` — development/demo baseline, не production
stack.

## Nginx і HTTPS

- лише 80/443 назовні; HTTP перенаправляти на HTTPS;
- TLS certificate з автоматичним renewal;
- `proxy_mode=True` лише за trusted reverse proxy;
- передавати `X-Forwarded-Host`, `X-Forwarded-For`, `X-Forwarded-Proto`,
  `X-Real-IP`;
- встановити upload limit і timeouts відповідно до attachment policy;
- `/websocket/` у multiprocess mode спрямовувати на gevent port (типово 8072);
- не публікувати PostgreSQL port.

## Odoo

- immutable reviewed image, бажано pinned digest;
- non-root container/process, read-only addon mounts;
- `workers` і memory/time limits визначати з load test, не копіювати навмання;
- `max_cron_threads` відповідно до workload;
- `list_db=False`, строгий `dbfilter`, сильний `admin_passwd`;
- secrets через secret manager або захищений runtime config, не Git;
- окремі system/service identities;
- log у stdout/central collector, retention і logrotate на host/collector;
- health/readiness monitoring, error alerts, disk/DB/queue metrics.

Офіційна документація Odoo 18 вимагає у multiprocess deployment окремо
маршрутизувати `/websocket/` на gevent endpoint і рекомендує HTTPS termination
перед Odoo:
<https://www.odoo.com/documentation/18.0/administration/on_premise/deploy.html>.

## PostgreSQL

- dedicated volume або DB server на private network;
- окремий runtime user без superuser rights;
- власник бази/рольова модель узгоджені з backup/restore policy;
- TLS для remote DB;
- регулярні VACUUM/ANALYZE, monitoring connections, locks і slow queries;
- connection pooler лише після тестування transaction/session semantics.

## Backups

- database dump і відповідний filestore — одна логічна backup set;
- encryption at rest/in transit;
- off-host копія, immutable retention і контроль доступу;
- retention policy (наприклад daily/weekly/monthly) за вимогами бізнесу;
- автоматична перевірка backup completion;
- регулярний restore drill у відокремленому середовищі;
- документовані RPO/RTO.

## Security/operations

- firewall allowlist, SSH keys, MFA для адміністраторів;
- регулярні OS, image та Odoo bugfix updates;
- staging з анонімізованими даними;
- тест install/upgrade/uninstall custom addons до production;
- maintenance window і rollback plan;
- audit доступу до персональних і фінансових даних;
- incident response, vulnerability intake та customer notification process.

## Update policy

Patch/image update: backup → staging → automated smoke/business tests →
approval → production → post-deploy checks. Major upgrade є окремим migration
project із analysis API/view changes і rehearsed database upgrade.

