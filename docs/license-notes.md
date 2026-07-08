# Ліцензійні примітки

## Базова позиція

- Odoo Community Edition поширюється за GNU LGPLv3.
- Custom MVP addons декларують `LGPL-3` у manifest.
- Odoo Enterprise code, assets і modules у репозиторії відсутні.
- Продукт має власну назву; “Odoo” використовується лише для опису
  open-source технологічної платформи.

## OCA

Repository `OCA/l10n-ukraine` декларує AGPL-3.0 і прямо зазначає, що окремий
addon може мати іншу ліцензію. До додавання кожного addon потрібно:

1. відкрити його `__manifest__.py`;
2. зафіксувати `license`, `depends`, branch і commit;
3. прочитати repository license і copyright notices;
4. оцінити obligations для distribution/network use;
5. перевірити transitive dependencies;
6. отримати юридичний висновок для closed/custom distribution model.

AGPL може вимагати надання відповідного source code користувачам, які
взаємодіють із модифікованим ПЗ через мережу. Не слід припускати, що просте
розділення директорій автоматично усуває obligations.

## Ризики proprietary/custom коду

- derivative work або tight coupling з AGPL addon може вплинути на правила
  розповсюдження;
- license metadata у manifest не може суперечити фактичному copied code;
- third-party icons, templates, fonts і classifiers теж потребують перевірки;
- customer-specific code слід зберігати окремо, вести dependency/license
  inventory і не копіювати код з несумісних джерел.

## Branding

Не використовувати Odoo у назві продукту, домені чи логотипі так, ніби продукт
офіційний. Attribution і platform references мають бути фактичними та
нейтральними. Перед публічним запуском перевірити актуальні trademark rules.

Цей документ — технічне керування ризиками, а не юридична консультація.

Джерела:

- <https://www.odoo.com/documentation/18.0/administration.html>
- <https://github.com/OCA/l10n-ukraine>

