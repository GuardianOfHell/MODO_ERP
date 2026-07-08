from datetime import timedelta

from odoo import fields


def post_init_hook(env):
    """Create a practical auto-parts showcase dataset.

    This is intentionally business-specific sample data, not generic Odoo demo
    data. The local test database is installed with --without-demo=all and this
    hook gives the user a realistic scenario to inspect.
    """

    company = env.company
    currency = company.currency_id
    now = fields.Datetime.now()

    supplier_group = env["res.partner"].browse()
    suppliers = [
        ("ap_supplier_01", "AutoPartner API", "SUP-AUTOPARTNER", "https://api.autopartner.example/v1", 1),
        ("ap_supplier_02", "PartsLine Україна", "SUP-PARTSLINE", "https://api.partsline.example/v2", 1),
        ("ap_supplier_03", "EuroCar Logistics", "SUP-EUROCAR", "https://api.eurocar.example", 2),
        ("ap_supplier_04", "MotorLux", "SUP-MOTORLUX", "https://api.motorlux.example", 1),
        ("ap_supplier_05", "TurboStock", "SUP-TURBO", "https://api.turbostock.example", 2),
        ("ap_supplier_06", "BrakeHub", "SUP-BRAKEHUB", "https://api.brakehub.example", 1),
        ("ap_supplier_07", "FilterPro", "SUP-FILTERPRO", "https://api.filterpro.example", 1),
        ("ap_supplier_08", "ElectroDrive Parts", "SUP-ELECTRO", "https://api.electrodrive.example", 3),
        ("ap_supplier_09", "Suspension UA", "SUP-SUSPENSION", "https://api.suspension.example", 2),
        ("ap_supplier_10", "OilMarket", "SUP-OILMARKET", "https://api.oilmarket.example", 1),
        ("ap_supplier_11", "BodyParts Trade", "SUP-BODY", "https://api.bodyparts.example", 2),
        ("ap_supplier_12", "DniproParts", "SUP-DNIPRO", "https://api.dniproparts.example", 1),
        ("ap_supplier_13", "Lviv Auto Import", "SUP-LVIVIMPORT", "https://api.lvivauto.example", 2),
    ]
    supplier_by_xmlid = {}
    for xmlid, name, code, api_url, days in suppliers:
        supplier = env["res.partner"].create(
            {
                "name": name,
                "company_type": "company",
                "supplier_rank": 1,
                "ua_partner_type": "company",
                "ua_is_auto_parts_supplier": True,
                "ua_supplier_api_enabled": True,
                "ua_supplier_api_external_code": code,
                "ua_supplier_api_base_url": api_url,
                "ua_supplier_api_token_note": f"secret://suppliers/{code.lower()}",
                "ua_supplier_delivery_days": days,
                "lang": "uk_UA",
            }
        )
        env["ir.model.data"].create(
            {
                "module": "ua_auto_parts",
                "name": xmlid,
                "model": "res.partner",
                "res_id": supplier.id,
                "noupdate": True,
            }
        )
        supplier_by_xmlid[xmlid] = supplier
        supplier_group |= supplier

    customer_retail = env["res.partner"].create(
        {
            "name": "СТО Швидкий Сервіс",
            "company_type": "company",
            "customer_rank": 1,
            "ua_partner_type": "company",
            "lang": "uk_UA",
        }
    )
    customer_fleet = env["res.partner"].create(
        {
            "name": "Автопарк Доставка+",
            "company_type": "company",
            "customer_rank": 1,
            "ua_partner_type": "company",
            "lang": "uk_UA",
        }
    )

    group_sales = env.ref("ua_core_base.group_ua_sales_manager")
    group_warehouse = env.ref("ua_core_base.group_ua_warehouse_user")
    sales_users = []
    for login, name, group in [
        ("seller.ivan", "Іван Продавець", group_sales),
        ("seller.olena", "Олена Менеджер", group_sales),
        ("warehouse.petro", "Петро Склад", group_warehouse),
    ]:
        user = env["res.users"].create(
            {
                "name": name,
                "login": login,
                "email": f"{login}@modo-erp.local",
                "password": "demo",
                "lang": "uk_UA",
                "groups_id": [(6, 0, [group.id])],
                "company_id": company.id,
                "company_ids": [(6, 0, [company.id])],
            }
        )
        if group == group_sales:
            sales_users.append(user)

    category = env["product.category"].create({"name": "Автозапчастини"})
    unit = env.ref("uom.product_uom_unit")
    products = [
        {
            "default_code": "BRK-BOS-0986",
            "name": "Гальмівні колодки Bosch передні",
            "ua_part_number": "0986AB1234",
            "ua_part_brand": "Bosch",
            "ua_vehicle_model": "VW Golf / Skoda Octavia",
            "standard_price": 780.0,
            "list_price": 1190.0,
            "qty": 12,
            "markup": 35.0,
        },
        {
            "default_code": "FLT-MAN-W712",
            "name": "Масляний фільтр MANN W712/95",
            "ua_part_number": "W712/95",
            "ua_part_brand": "MANN",
            "ua_vehicle_model": "VAG 1.6/2.0",
            "standard_price": 210.0,
            "list_price": 340.0,
            "qty": 30,
            "markup": 28.0,
        },
        {
            "default_code": "SHK-SAC-315",
            "name": "Амортизатор Sachs задній",
            "ua_part_number": "315 087",
            "ua_part_brand": "Sachs",
            "ua_vehicle_model": "Renault Logan",
            "standard_price": 1350.0,
            "list_price": 1990.0,
            "qty": 8,
            "markup": 30.0,
        },
        {
            "default_code": "TIM-INA-530",
            "name": "Комплект ГРМ INA",
            "ua_part_number": "530 0489 10",
            "ua_part_brand": "INA",
            "ua_vehicle_model": "Opel / Chevrolet",
            "standard_price": 2250.0,
            "list_price": 3290.0,
            "qty": 5,
            "markup": 32.0,
        },
        {
            "default_code": "LMP-TYC-20",
            "name": "Фара передня TYC права",
            "ua_part_number": "20-12345-05-2",
            "ua_part_brand": "TYC",
            "ua_vehicle_model": "Toyota Corolla",
            "standard_price": 3100.0,
            "list_price": 4590.0,
            "qty": 3,
            "markup": 25.0,
        },
        {
            "default_code": "SPK-NGK-6",
            "name": "Свічка запалювання NGK",
            "ua_part_number": "BKR6E",
            "ua_part_brand": "NGK",
            "ua_vehicle_model": "Universal",
            "standard_price": 95.0,
            "list_price": 160.0,
            "qty": 50,
            "markup": 40.0,
        },
    ]
    product_records = []
    for vals in products:
        qty = vals.pop("qty")
        markup = vals.pop("markup")
        product = env["product.template"].create(
            {
                **vals,
                "type": "consu",
                "is_storable": True,
                "categ_id": category.id,
                "uom_id": unit.id,
                "uom_po_id": unit.id,
                "ua_default_markup_percent": markup,
                "ua_uktzed_code": "870899",
            }
        )
        product_records.append((product, qty, markup))

    location_stock = env.ref("stock.stock_location_stock")
    shelf_a = env["stock.location"].create(
        {
            "name": "A1 — Гальма / Фільтри",
            "usage": "internal",
            "location_id": location_stock.id,
            "ua_storage_code": "A1",
            "ua_storage_note": "Швидкооборотні позиції біля видачі",
        }
    )
    shelf_b = env["stock.location"].create(
        {
            "name": "B2 — Підвіска / Кузов",
            "usage": "internal",
            "location_id": location_stock.id,
            "ua_storage_code": "B2",
            "ua_storage_note": "Габаритні позиції",
        }
    )
    for idx, (template, qty, _markup) in enumerate(product_records):
        location = shelf_a if idx in (0, 1, 5) else shelf_b
        env["stock.quant"]._update_available_quantity(template.product_variant_id, location, qty)

    offer_model = env["ua.auto.parts.supplier.offer"]
    offer_map = [
        (0, "ap_supplier_06", 720, 22, "Київ", 1),
        (0, "ap_supplier_01", 760, 8, "Львів", 2),
        (0, "ap_supplier_12", 735, 4, "Дніпро", 1),
        (1, "ap_supplier_07", 198, 80, "Київ", 1),
        (1, "ap_supplier_10", 205, 120, "Одеса", 1),
        (1, "ap_supplier_02", 215, 55, "Львів", 1),
        (2, "ap_supplier_09", 1280, 7, "Харків", 2),
        (2, "ap_supplier_03", 1325, 3, "Польща", 3),
        (3, "ap_supplier_05", 2100, 6, "Київ", 2),
        (3, "ap_supplier_13", 2180, 2, "Львів", 2),
        (4, "ap_supplier_11", 2980, 2, "Дніпро", 2),
        (4, "ap_supplier_08", 3050, 0, "Київ", 3),
        (5, "ap_supplier_04", 88, 200, "Київ", 1),
        (5, "ap_supplier_02", 92, 160, "Львів", 1),
    ]
    for product_idx, supplier_xmlid, price, qty, warehouse, days in offer_map:
        template, _stock_qty, markup = product_records[product_idx]
        supplier = supplier_by_xmlid[supplier_xmlid]
        offer_model.create(
            {
                "supplier_id": supplier.id,
                "product_tmpl_id": template.id,
                "supplier_sku": f"{supplier.ua_supplier_api_external_code}-{template.default_code}",
                "external_product_id": f"ext-{supplier.id}-{template.id}",
                "external_warehouse": warehouse,
                "currency_id": currency.id,
                "supplier_price": price,
                "markup_percent": markup,
                "available_qty": qty,
                "delivery_days": days,
                "last_sync_at": now,
            }
        )

    sale_1 = env["sale.order"].create(
        {
            "partner_id": customer_retail.id,
            "user_id": sales_users[0].id,
            "ua_commission_percent": 3.0,
            "order_line": [
                (
                    0,
                    0,
                    {
                        "product_id": product_records[0][0].product_variant_id.id,
                        "product_uom_qty": 2,
                        "price_unit": product_records[0][0].list_price,
                    },
                ),
                (
                    0,
                    0,
                    {
                        "product_id": product_records[1][0].product_variant_id.id,
                        "product_uom_qty": 4,
                        "price_unit": product_records[1][0].list_price,
                    },
                ),
            ],
        }
    )
    sale_2 = env["sale.order"].create(
        {
            "partner_id": customer_fleet.id,
            "user_id": sales_users[1].id,
            "ua_commission_percent": 4.0,
            "order_line": [
                (
                    0,
                    0,
                    {
                        "product_id": product_records[2][0].product_variant_id.id,
                        "product_uom_qty": 2,
                        "price_unit": product_records[2][0].list_price,
                    },
                ),
                (
                    0,
                    0,
                    {
                        "product_id": product_records[5][0].product_variant_id.id,
                        "product_uom_qty": 12,
                        "price_unit": product_records[5][0].list_price,
                    },
                ),
            ],
        }
    )
    sale_1.action_confirm()
    sale_2.action_confirm()

    po = env["purchase.order"].create(
        {
            "partner_id": supplier_by_xmlid["ap_supplier_06"].id,
            "ua_supplier_tracking_url": "https://tracking.example/SUP-API-DEMO-00001",
            "order_line": [
                (
                    0,
                    0,
                    {
                        "product_id": product_records[0][0].product_variant_id.id,
                        "name": product_records[0][0].name,
                        "product_qty": 10,
                        "product_uom": unit.id,
                        "price_unit": 720,
                        "date_planned": now,
                    },
                )
            ],
        }
    )
    po.button_confirm()
    po.action_mock_send_to_supplier_api()
    po.action_mock_tracking_update()

    seed_week_showcase(env)
    seed_vin_showcase(env)
    seed_cash_showcase(env)
    cleanup_odoobot_mentions(env)
    cleanup_standard_ui_labels(env)

    uk_lang = env["res.lang"].with_context(active_test=False).search([("code", "=", "uk_UA")], limit=1)
    en_lang = env["res.lang"].with_context(active_test=False).search([("code", "=", "en_US")], limit=1)
    if uk_lang:
        uk_lang.active = True
        env["res.users"].with_context(active_test=False).search([]).write({"lang": "uk_UA"})
        env["res.partner"].with_context(active_test=False).search([]).write({"lang": "uk_UA"})
    if en_lang:
        en_lang.active = False

    env.cr.commit()


def cleanup_odoobot_mentions(env):
    """Replace OdooBot branding with a neutral system identity for demos."""

    new_name = "Система MODO ERP"
    new_email = "system@modo-erp.local"
    formatted_email = f'"{new_name}" <{new_email}>'

    for xmlid in ("base.partner_root", "base.user_root"):
        try:
            record = env.ref(xmlid).sudo()
        except ValueError:
            continue
        values = {"name": new_name}
        if "email" in record._fields:
            values["email"] = new_email
        if "lang" in record._fields:
            values["lang"] = "uk_UA"
        record.write(values)

    messages = env["mail.message"].sudo().search(
        [
            "|",
            "|",
            "|",
            ("author_id.name", "ilike", "OdooBot"),
            ("body", "ilike", "OdooBot"),
            ("subject", "ilike", "OdooBot"),
            ("email_from", "ilike", "odoobot"),
        ]
    )
    for message in messages:
        values = {}
        if message.body:
            body = message.body.replace("OdooBot", new_name).replace("o_odoobot_command", "o_system_command")
            if "Чат Odoo допомагає" in body:
                body = (
                    "<p>Вітаємо,<br>Внутрішній чат допомагає співробітникам ефективно "
                    "співпрацювати. Це системне демо-повідомлення можна ігнорувати.</p>"
                )
            values["body"] = body
        if message.subject and "OdooBot" in message.subject:
            values["subject"] = message.subject.replace("OdooBot", new_name)
        if message.email_from and "odoobot" in message.email_from.lower():
            values["email_from"] = formatted_email
        if values:
            message.write(values)

    if "discuss.channel" in env:
        for channel in env["discuss.channel"].sudo().search([("name", "ilike", "OdooBot")]):
            channel.name = channel.name.replace("OdooBot", new_name)


def cleanup_standard_ui_labels(env):
    """Patch incomplete Ukrainian labels from bundled Odoo modules used in the MVP."""

    menu_names = {
        "base.menu_management": "Додатки",
        "base.menu_apps": "Додатки",
        "base.menu_module_tree": "Основні додатки",
        "base.menu_theme_store": "Магазин тем",
        "base.menu_third_party": "Сторонні додатки",
        "base.menu_administration": "Налаштування",
        "base_setup.menu_config": "Загальні налаштування",
        "mail.menu_root_discuss": "Обговорення",
        "mail.menu_configuration": "Налаштування",
        "mail.menu_notification_settings": "Сповіщення",
        "mail.menu_call_settings": "Голос і відео",
        "mail.menu_canned_responses": "Шаблони відповідей",
        "contacts.menu_contacts": "Контакти",
        "contacts.res_partner_menu_contacts": "Контакти",
        "contacts.res_partner_menu_config": "Налаштування",
        "contacts.menu_config_bank_accounts": "Банківські рахунки",
        "contacts.menu_action_res_partner_bank_form": "Банківські рахунки",
        "contacts.menu_action_res_bank_form": "Банки",
        "contacts.menu_partner_category_form": "Теги контактів",
        "contacts.menu_partner_title_contact": "Звертання до контактів",
        "contacts.res_partner_industry_menu": "Галузі",
        "contacts.menu_localisation": "Локалізація",
        "contacts.menu_country_partner": "Країни",
        "contacts.menu_country_group": "Групи країн",
        "contacts.menu_country_state_partner": "Області / штати",
        "base.next_id_6": "Дії",
        "base.menu_ir_sequence_actions": "Дії",
        "base.menu_ir_client_actions_report": "Клієнтські дії",
        "base.menu_ir_actions_todo_form": "Майстри налаштування",
        "base.menu_ir_embedded_action": "Вбудовані дії",
        "base.menu_ir_action_report": "Звіти",
        "base.menu_server_action": "Серверні дії",
        "base.ir_default_menu": "Користувацькі типові значення",
        "base.menu_ir_action_window": "Віконні дії",
        "mail.menu_mail_activities_section": "Активності",
        "mail.menu_mail_activities": "Огляд активностей",
        "mail.menu_mail_activity_plan": "Плани активностей",
        "mail.menu_mail_activity_type": "Типи активностей",
        "base.menu_automation": "Автоматизація",
        "base.menu_ir_cron_act": "Заплановані дії",
        "base.ir_cron_trigger_menu": "Тригери запланованих дій",
        "base.next_id_9": "Структура бази даних",
        "base.menu_action_asset": "Ресурси",
        "base.menu_action_attachment": "Вкладення",
        "base.menu_decimal_precision_form": "Точність чисел",
        "base.ir_model_model_fields": "Поля",
        "base.ir_model_model_fields_selection": "Варіанти полів",
        "base.ir_logging_all_menu": "Логування",
        "base.ir_model_model_menu": "Моделі",
        "base.menu_ir_profile": "Профілювання",
        "mail.mail_menu_technical": "Обговорення",
        "mail.mail_blacklist_menu": "Чорний список ел. пошти",
        "mail.discuss_gif_favorite_menu": "Улюблені анімації",
        "mail.mail_guest_menu": "Гості",
        "mail.ice_servers_menu": "Сервери зʼєднання",
        "mail.mail_link_preview_menu": "Попередній перегляд посилань",
        "mail.mail_message_reaction_menu": "Реакції на повідомлення",
        "mail.menu_mail_message": "Повідомлення",
        "mail.discuss_channel_rtc_session_menu": "Сесії дзвінків",
        "mail.mail_message_schedule_menu": "Заплановані повідомлення",
        "mail.menu_message_subtype": "Підтипи",
        "mail.menu_mail_tracking_value": "Значення відстеження",
        "mail.res_users_settings_menu": "Налаштування користувача",
        "base.menu_email": "Електронна пошта",
        "mail.menu_email_templates": "Шаблони ел. пошти",
        "mail.menu_mail_mail": "Листи",
        "snailmail.menu_snailmail_letters": "Паперові листи",
        "iap.iap_root_menu": "Внутрішні сервіси",
        "iap.iap_account_menu": "Облікові записи сервісів",
        "base.menu_ir_property": "Параметри",
        "base.ir_config_menu": "Системні параметри",
        "phone_validation.phone_menu_main": "Телефон / повідомлення",
        "phone_validation.phone_blacklist_menu": "Чорний список телефонів",
        "sms.sms_sms_menu": "Повідомлення",
        "sms.sms_template_menu": "Шаблони повідомлень",
        "privacy_lookup.privacy_menu": "Приватність",
        "privacy_lookup.pricacy_log_menu": "Журнал приватності",
        "resource.menu_resource_config": "Ресурси",
        "resource.menu_view_resource_calendar_leaves_search": "Відсутності ресурсів",
        "resource.menu_resource_resource": "Ресурси",
        "resource.menu_resource_calendar": "Робочі графіки",
        "base.menu_security": "Безпека",
        "base.menu_ir_access_act": "Права доступу",
        "base.menu_action_rule": "Правила записів",
        "base.menu_action_user_device": "Пристрої користувачів",
        "base.menu_ir_sequence_form": "Послідовності",
        "base.next_id_2": "Інтерфейс користувача",
        "base.menu_action_ui_view_custom": "Кастомізовані представлення",
        "base.menu_grant_menu_access": "Пункти меню",
        "onboarding.menu_onboarding": "Онбординг",
        "onboarding.menu_onboarding_step": "Кроки онбордингу",
        "web_tour.menu_tour_action": "Тури",
        "base.menu_ir_filters": "Користувацькі фільтри",
        "base.menu_action_ui_view": "Представлення",
        "base.menu_wizard_lang_export": "Експорт перекладу",
        "base.menu_view_base_import_language": "Імпорт перекладу",
        "base.menu_res_lang_act_window": "Мови",
        "base.menu_users": "Користувачі та компанії",
        "base.menu_action_res_company_form": "Компанії",
        "base.menu_action_res_users": "Користувачі",
        "sale.menu_product_combos": "Комбо",
    }

    for xmlid, name in menu_names.items():
        try:
            menu = env.ref(xmlid).sudo()
        except ValueError:
            continue
        menu.name = name
        if menu.action and "name" in menu.action._fields:
            menu.action.sudo().name = name

    env.cr.execute(
        """
        UPDATE ir_ui_menu
           SET name = jsonb_build_object('en_US', %s, 'uk_UA', %s)
         WHERE name->>'en_US' = 'Technical'
        """,
        ("Технічне", "Технічне"),
    )

    try:
        admin_group = env.ref("base.group_system")
    except ValueError:
        admin_group = False
    if admin_group:
        for xmlid in (
            "base.menu_management",
            "base.menu_apps",
            "base.menu_module_tree",
            "base.menu_theme_store",
            "base.menu_third_party",
        ):
            try:
                env.ref(xmlid).sudo().groups_id = [(6, 0, [admin_group.id])]
            except ValueError:
                continue

    try:
        env.ref("base.main_company").sudo().name = "MODO ERP"
    except ValueError:
        env.company.sudo().name = "MODO ERP"


def seed_vin_showcase(env):
    """Create demo vehicles and fitment records so parts can be selected by VIN."""

    ICP = env["ir.config_parameter"].sudo()
    if ICP.get_param("ua_auto_parts.vin_showcase_seeded"):
        return

    customers = {
        partner.name: partner
        for partner in env["res.partner"].search(
            [("name", "in", ["СТО Швидкий Сервіс", "Автопарк Доставка+", "Таксі Ритм", "СТО Гараж 24"])]
        )
    }
    vehicle_model = env["ua.auto.parts.vehicle"]
    compatibility_model = env["ua.auto.parts.product.compatibility"]
    vehicles = [
        {
            "vin": "WVWZZZ1KZAW000001",
            "customer": "СТО Швидкий Сервіс",
            "make": "Volkswagen",
            "model": "Golf",
            "generation": "Mk6",
            "year": 2010,
            "engine_code": "CAYC",
            "engine_volume": 1.6,
            "fuel_type": "diesel",
            "transmission": "МКПП",
        },
        {
            "vin": "TMBJG7NE4G0123456",
            "customer": "Автопарк Доставка+",
            "make": "Skoda",
            "model": "Octavia",
            "generation": "A7",
            "year": 2016,
            "engine_code": "CLHA",
            "engine_volume": 1.6,
            "fuel_type": "diesel",
            "transmission": "DSG",
        },
        {
            "vin": "VF1LZL0E548765432",
            "customer": "СТО Гараж 24",
            "make": "Renault",
            "model": "Logan",
            "generation": "II",
            "year": 2018,
            "engine_code": "K7M",
            "engine_volume": 1.6,
            "fuel_type": "petrol",
            "transmission": "МКПП",
        },
        {
            "vin": "JTNBB3HE403210987",
            "customer": "Таксі Ритм",
            "make": "Toyota",
            "model": "Corolla",
            "generation": "E150",
            "year": 2012,
            "engine_code": "1ZR-FE",
            "engine_volume": 1.6,
            "fuel_type": "petrol",
            "transmission": "АКПП",
        },
        {
            "vin": "WBA3A51090F123456",
            "customer": "СТО Швидкий Сервіс",
            "make": "BMW",
            "model": "3 Series",
            "generation": "F30",
            "year": 2014,
            "engine_code": "N20B20",
            "engine_volume": 2.0,
            "fuel_type": "petrol",
            "transmission": "АКПП",
        },
    ]

    vehicle_by_vin = {}
    for vals in vehicles:
        vin = vals["vin"]
        vehicle = vehicle_model.search([("vin", "=", vin)], limit=1)
        if not vehicle:
            customer = customers.get(vals.pop("customer"))
            vehicle = vehicle_model.create(
                {
                    **vals,
                    "customer_id": customer.id if customer else False,
                    "note": "Демо-авто для підбору запчастин за VIN.",
                }
            )
        vehicle_by_vin[vin] = vehicle

    product_by_code = {
        product.default_code: product
        for product in env["product.template"].search([("default_code", "!=", False)])
    }
    rows = [
        ("BRK-BOS-0986", "WVWZZZ1KZAW000001", "Volkswagen", "Golf", "Mk5/Mk6", 2008, 2013, "CAYC", 1.6, "diesel", "WVWZZZ1K", "Передня вісь, PR-код 1ZE/1ZF"),
        ("BRK-BOS-0986", "TMBJG7NE4G0123456", "Skoda", "Octavia", "A5/A7", 2010, 2017, "CLHA", 1.6, "diesel", "TMBJG7NE", "Передня вісь"),
        ("FLT-MAN-W712", "WVWZZZ1KZAW000001", "Volkswagen", "Golf", "Mk5/Mk6", 2005, 2013, "CAYC", 1.6, "diesel", "WVW", "Фільтр масла для VAG 1.6/2.0"),
        ("FLT-MAN-W712", "TMBJG7NE4G0123456", "Skoda", "Octavia", "A7", 2013, 2019, "CLHA", 1.6, "diesel", "TMB", "Фільтр масла"),
        ("SHK-SAC-315", "VF1LZL0E548765432", "Renault", "Logan", "II", 2013, 2020, "K7M", 1.6, "petrol", "VF1LZ", "Задня вісь"),
        ("LMP-TYC-20", "JTNBB3HE403210987", "Toyota", "Corolla", "E150", 2010, 2013, "1ZR-FE", 1.6, "petrol", "JTNBB", "Права фара"),
        ("ABS-ATE-24", "WBA3A51090F123456", "BMW", "3 Series", "F30", 2012, 2018, "N20B20", 2.0, "petrol", "WBA3A", "Передній датчик ABS"),
        ("WPR-BOS-AER", "JTNBB3HE403210987", "Toyota", "Corolla", "E150", 2007, 2013, "1ZR-FE", 1.6, "petrol", "JTN", "Комплект щіток"),
        ("BAT-VAR-60", "WVWZZZ1KZAW000001", "Volkswagen", "Golf", "Mk5/Mk6", 2004, 2013, "CAYC", 1.6, "diesel", "WVW", "Акумулятор 60Ah, 12V"),
        ("HUB-SKF-654", "TMBJG7NE4G0123456", "Skoda", "Octavia", "A7", 2013, 2019, "CLHA", 1.6, "diesel", "TMB", "Передня ступиця"),
    ]
    for product_code, vin, make, model, generation, year_from, year_to, engine_code, engine_volume, fuel_type, vin_pattern, note in rows:
        product = product_by_code.get(product_code)
        vehicle = vehicle_by_vin.get(vin)
        if not product or not vehicle:
            continue
        if compatibility_model.search_count([("product_tmpl_id", "=", product.id), ("vehicle_id", "=", vehicle.id)]):
            continue
        compatibility_model.create(
            {
                "product_tmpl_id": product.id,
                "vehicle_id": vehicle.id,
                "make": make,
                "model": model,
                "generation": generation,
                "year_from": year_from,
                "year_to": year_to,
                "engine_code": engine_code,
                "engine_volume": engine_volume,
                "fuel_type": fuel_type,
                "vin_pattern": vin_pattern,
                "fitment_note": note,
                "source": "supplier_api",
            }
        )

    ICP.set_param("ua_auto_parts.vin_showcase_seeded", "1")
    env.cr.commit()


def seed_cash_showcase(env):
    """Create cash desks, card/bank accounts and realistic money movements."""

    ICP = env["ir.config_parameter"].sudo()
    if ICP.get_param("ua_auto_parts.cash_showcase_seeded"):
        return

    currency = env.company.currency_id
    now = fields.Datetime.now()
    users = {
        user.login: user
        for user in env["res.users"].search([("login", "in", ["seller.ivan", "seller.olena", "warehouse.petro"])])
    }
    account_model = env["ua.auto.parts.cash.account"]
    tx_model = env["ua.auto.parts.cash.transaction"]

    accounts_data = [
        ("CASH-1", "Каса №1 — магазин", "cash", users.get("seller.ivan"), 15000.0, 10),
        ("CASH-2", "Каса №2 — видача/склад", "cash", users.get("seller.olena"), 8000.0, 20),
        ("CARD-POS", "Картковий термінал", "card", users.get("seller.ivan"), 45000.0, 30),
        ("BANK-MAIN", "Загальний банківський рахунок", "bank", False, 120000.0, 40),
    ]
    accounts = {}
    for code, name, account_type, user, initial_balance, sequence in accounts_data:
        account = account_model.search([("code", "=", code)], limit=1)
        if not account:
            account = account_model.create(
                {
                    "code": code,
                    "name": name,
                    "account_type": account_type,
                    "responsible_user_id": user.id if user else False,
                    "currency_id": currency.id,
                    "initial_balance": initial_balance,
                    "sequence": sequence,
                    "note": "Демо-рахунок для оперативного обліку коштів магазину.",
                }
            )
        accounts[code] = account

    suppliers = {
        partner.name: partner
        for partner in env["res.partner"].search([("ua_is_auto_parts_supplier", "=", True)])
    }
    brakehub = suppliers.get("BrakeHub") or env["res.partner"].search([("ua_is_auto_parts_supplier", "=", True)], limit=1)
    filterpro = suppliers.get("FilterPro") or brakehub
    sale_orders = env["sale.order"].search([("state", "in", ["sale", "done"])], order="date_order desc", limit=5)

    def create_tx(marker, values):
        if tx_model.search_count([("destination", "ilike", marker)]):
            return
        tx = tx_model.create(
            {
                "date": values.pop("date", now),
                "currency_id": currency.id,
                "destination": f"{marker}: {values.pop('destination')}",
                **values,
            }
        )
        tx.action_post()

    create_tx(
        "MVP-CASH-001",
        {
            "operation_type": "income",
            "category": "sale_cash",
            "account_id": accounts["CASH-1"].id,
            "amount": 5240.0,
            "salesperson_id": users.get("seller.ivan").id if users.get("seller.ivan") else env.user.id,
            "sale_id": sale_orders[:1].id if sale_orders else False,
            "destination": "Готівкова оплата клієнта за колодки та фільтри",
            "date": now - timedelta(days=5, hours=2),
        },
    )
    create_tx(
        "MVP-CASH-002",
        {
            "operation_type": "income",
            "category": "sale_cash",
            "account_id": accounts["CASH-2"].id,
            "amount": 3980.0,
            "salesperson_id": users.get("seller.olena").id if users.get("seller.olena") else env.user.id,
            "sale_id": sale_orders[1:2].id if len(sale_orders) > 1 else False,
            "destination": "Готівкова оплата на видачі товару",
            "date": now - timedelta(days=4, hours=1),
        },
    )
    create_tx(
        "MVP-CASH-003",
        {
            "operation_type": "income",
            "category": "sale_card",
            "account_id": accounts["CARD-POS"].id,
            "amount": 12480.0,
            "salesperson_id": users.get("seller.ivan").id if users.get("seller.ivan") else env.user.id,
            "sale_id": sale_orders[2:3].id if len(sale_orders) > 2 else False,
            "destination": "Оплата карткою через POS-термінал",
            "date": now - timedelta(days=3, hours=3),
        },
    )
    create_tx(
        "MVP-CASH-004",
        {
            "operation_type": "expense",
            "category": "supplier_payment",
            "account_id": accounts["CASH-1"].id,
            "amount": 7200.0,
            "salesperson_id": users.get("seller.ivan").id if users.get("seller.ivan") else env.user.id,
            "partner_id": brakehub.id if brakehub else False,
            "purchase_id": env["purchase.order"].search([("partner_id", "=", brakehub.id)], limit=1).id if brakehub else False,
            "destination": "Оплата постачальнику за принесені гальмівні колодки",
            "date": now - timedelta(days=3, hours=1),
        },
    )
    create_tx(
        "MVP-CASH-005",
        {
            "operation_type": "expense",
            "category": "supplier_payment",
            "account_id": accounts["CASH-2"].id,
            "amount": 3150.0,
            "salesperson_id": users.get("seller.olena").id if users.get("seller.olena") else env.user.id,
            "partner_id": filterpro.id if filterpro else False,
            "destination": "Термінова закупівля фільтрів у постачальника",
            "date": now - timedelta(days=2, hours=4),
        },
    )
    create_tx(
        "MVP-CASH-006",
        {
            "operation_type": "expense",
            "category": "advance",
            "account_id": accounts["CASH-1"].id,
            "amount": 3000.0,
            "salesperson_id": users.get("seller.ivan").id if users.get("seller.ivan") else env.user.id,
            "employee_id": users.get("seller.ivan").id if users.get("seller.ivan") else False,
            "destination": "Аванс продавцю Івану",
            "date": now - timedelta(days=2, hours=1),
        },
    )
    create_tx(
        "MVP-CASH-007",
        {
            "operation_type": "expense",
            "category": "salary",
            "account_id": accounts["BANK-MAIN"].id,
            "amount": 12000.0,
            "salesperson_id": env.ref("base.user_admin").id,
            "employee_id": users.get("seller.olena").id if users.get("seller.olena") else False,
            "destination": "Виплата зарплати Олені за тиждень",
            "date": now - timedelta(days=1, hours=6),
        },
    )
    create_tx(
        "MVP-CASH-008",
        {
            "operation_type": "transfer",
            "category": "cash_collection",
            "account_id": accounts["CASH-1"].id,
            "target_account_id": accounts["BANK-MAIN"].id,
            "amount": 10000.0,
            "salesperson_id": users.get("seller.ivan").id if users.get("seller.ivan") else env.user.id,
            "destination": "Інкасація готівки з каси №1 на загальний рахунок",
            "date": now - timedelta(days=1, hours=2),
        },
    )
    create_tx(
        "MVP-CASH-009",
        {
            "operation_type": "transfer",
            "category": "account_transfer",
            "account_id": accounts["CARD-POS"].id,
            "target_account_id": accounts["BANK-MAIN"].id,
            "amount": 18000.0,
            "salesperson_id": env.ref("base.user_admin").id,
            "destination": "Зарахування коштів з карткового терміналу на банк",
            "date": now - timedelta(hours=8),
        },
    )

    ICP.set_param("ua_auto_parts.cash_showcase_seeded", "1")
    env.cr.commit()


def seed_week_showcase(env):
    """Add a richer one-week working-company scenario for MVP demos."""

    ICP = env["ir.config_parameter"].sudo()
    if ICP.get_param("ua_auto_parts.week_showcase_seeded"):
        return

    company = env.company
    currency = company.currency_id
    now = fields.Datetime.now()
    unit = env.ref("uom.product_uom_unit")
    category = env["product.category"].search([("name", "=", "Автозапчастини")], limit=1)
    if not category:
        category = env["product.category"].create({"name": "Автозапчастини"})

    stock_location = env.ref("stock.stock_location_stock")
    shelf_fast = env["stock.location"].search([("ua_storage_code", "=", "A1")], limit=1) or stock_location
    shelf_big = env["stock.location"].search([("ua_storage_code", "=", "B2")], limit=1) or stock_location

    extra_products = [
        ("BAT-VAR-60", "Акумулятор Varta Blue 60Ah", "560 409 054", "Varta", "Легкові авто 12V", 2450.0, 3690.0, 34.0, 7, shelf_big),
        ("RAD-NIS-QASH", "Радіатор охолодження Nissens", "646998", "Nissens", "Nissan Qashqai", 2680.0, 3990.0, 29.0, 4, shelf_big),
        ("HUB-SKF-654", "Підшипник ступиці SKF", "VKBA 6543", "SKF", "Ford Focus", 1450.0, 2190.0, 31.0, 9, shelf_fast),
        ("ALT-BOS-120", "Генератор Bosch 120A", "0124525091", "Bosch", "Opel Astra", 4350.0, 6490.0, 24.0, 2, shelf_big),
        ("ABS-ATE-24", "Датчик ABS ATE передній", "24.0711-6234.3", "ATE", "BMW 3 Series", 820.0, 1290.0, 36.0, 11, shelf_fast),
        ("WPR-BOS-AER", "Щітки склоочисника Bosch Aerotwin", "A863S", "Bosch", "Universal", 520.0, 850.0, 38.0, 24, shelf_fast),
    ]

    product_by_code = {
        product.default_code: product
        for product in env["product.template"].search([("default_code", "!=", False)])
    }
    for code, name, part_number, brand, compatibility, cost, price, markup, qty, location in extra_products:
        product = product_by_code.get(code)
        if not product:
            product = env["product.template"].create(
                {
                    "default_code": code,
                    "name": name,
                    "type": "consu",
                    "is_storable": True,
                    "categ_id": category.id,
                    "uom_id": unit.id,
                    "uom_po_id": unit.id,
                    "standard_price": cost,
                    "list_price": price,
                    "ua_uktzed_code": "870899",
                    "ua_part_number": part_number,
                    "ua_part_brand": brand,
                    "ua_vehicle_model": compatibility,
                    "ua_default_markup_percent": markup,
                }
            )
            product_by_code[code] = product
        env["stock.quant"]._update_available_quantity(product.product_variant_id, location, qty)

    suppliers = env["res.partner"].search([("ua_is_auto_parts_supplier", "=", True)], order="id")
    products = env["product.template"].search([("ua_part_number", "!=", False)], order="id")
    offer_model = env["ua.auto.parts.supplier.offer"]
    warehouses = ["Київ", "Львів", "Дніпро", "Одеса", "Варшава", "Харків"]
    for supplier_index, supplier in enumerate(suppliers):
        for offset in range(3):
            product = products[(supplier_index + offset * 3) % len(products)]
            sku = f"{supplier.ua_supplier_api_external_code}-{product.default_code}-W{offset + 1}"
            if offer_model.search_count([("supplier_id", "=", supplier.id), ("supplier_sku", "=", sku)]):
                continue
            base_price = product.standard_price or (product.list_price * 0.65)
            supplier_price = round(base_price * (0.92 + ((supplier_index + offset) % 5) * 0.025), 2)
            markup = product.ua_default_markup_percent or 30.0
            offer_model.create(
                {
                    "supplier_id": supplier.id,
                    "product_tmpl_id": product.id,
                    "supplier_sku": sku,
                    "external_product_id": f"week-{supplier.id}-{product.id}-{offset}",
                    "external_warehouse": warehouses[(supplier_index + offset) % len(warehouses)],
                    "currency_id": currency.id,
                    "supplier_price": supplier_price,
                    "markup_percent": markup,
                    "available_qty": 2 + ((supplier_index + offset) % 18),
                    "delivery_days": supplier.ua_supplier_delivery_days or (1 + offset),
                    "last_sync_at": now - timedelta(hours=supplier_index + offset),
                }
            )

    customers = []
    for name in [
        "СТО Швидкий Сервіс",
        "Автопарк Доставка+",
        "Таксі Ритм",
        "СТО Гараж 24",
        "Магазин АвтоСвіт",
        "Курʼєрська служба Експрес",
    ]:
        partner = env["res.partner"].search([("name", "=", name)], limit=1)
        if not partner:
            partner = env["res.partner"].create(
                {
                    "name": name,
                    "company_type": "company",
                    "customer_rank": 1,
                    "ua_partner_type": "company",
                    "lang": "uk_UA",
                }
            )
        customers.append(partner)

    sales_users = env["res.users"].search([("login", "in", ["seller.ivan", "seller.olena"])], order="login")
    if not sales_users:
        sales_users = env["res.users"].search([("share", "=", False)], limit=2)

    sale_lines = [
        [("BRK-BOS-0986", 1), ("FLT-MAN-W712", 3)],
        [("SHK-SAC-315", 1), ("SPK-NGK-6", 8)],
        [("BAT-VAR-60", 1), ("WPR-BOS-AER", 2)],
        [("RAD-NIS-QASH", 1), ("ABS-ATE-24", 2)],
        [("HUB-SKF-654", 2), ("FLT-MAN-W712", 5)],
        [("TIM-INA-530", 1), ("BRK-BOS-0986", 2)],
        [("ALT-BOS-120", 1), ("SPK-NGK-6", 10)],
        [("WPR-BOS-AER", 4), ("ABS-ATE-24", 1)],
        [("BAT-VAR-60", 1), ("HUB-SKF-654", 1)],
        [("RAD-NIS-QASH", 1), ("FLT-MAN-W712", 4)],
    ]
    for index, lines in enumerate(sale_lines):
        marker = f"MVP-WEEK-SALE-{index + 1:02d}"
        if env["sale.order"].search_count([("client_order_ref", "=", marker)]):
            continue
        order_date = now - timedelta(days=6 - (index % 7), hours=9 - (index % 3))
        order = env["sale.order"].create(
            {
                "partner_id": customers[index % len(customers)].id,
                "user_id": sales_users[index % len(sales_users)].id if sales_users else env.user.id,
                "client_order_ref": marker,
                "date_order": order_date,
                "ua_commission_percent": 3.0 + (index % 3) * 0.5,
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": product_by_code[code].product_variant_id.id,
                            "product_uom_qty": qty,
                            "price_unit": product_by_code[code].list_price,
                        },
                    )
                    for code, qty in lines
                    if code in product_by_code
                ],
            }
        )
        order.action_confirm()
        order.write({"date_order": order_date})

    purchase_scenarios = [
        ("ap_supplier_01", "BRK-BOS-0986", 12, "received", 6),
        ("ap_supplier_03", "SHK-SAC-315", 6, "arrived", 5),
        ("ap_supplier_05", "TIM-INA-530", 4, "in_transit", 4),
        ("ap_supplier_08", "ALT-BOS-120", 3, "packed", 3),
        ("ap_supplier_10", "FLT-MAN-W712", 40, "confirmed", 2),
        ("ap_supplier_13", "BAT-VAR-60", 5, "sent", 1),
    ]
    supplier_by_xmlid = {}
    for supplier in suppliers:
        data = env["ir.model.data"].search(
            [("module", "=", "ua_auto_parts"), ("model", "=", "res.partner"), ("res_id", "=", supplier.id)],
            limit=1,
        )
        if data:
            supplier_by_xmlid[data.name] = supplier

    status_uk = {
        "sent": "Замовлення надіслано постачальнику",
        "confirmed": "Постачальник підтвердив наявність",
        "packed": "Товар укомплектовано на складі постачальника",
        "in_transit": "Відправлення в дорозі",
        "arrived": "Відправлення прибуло на термінал",
        "received": "Товар отримано і готовий до розміщення",
    }
    for index, (supplier_xmlid, product_code, qty, final_status, days_ago) in enumerate(purchase_scenarios):
        marker = f"MVP-WEEK-PO-{index + 1:02d}"
        if env["purchase.order"].search_count([("origin", "=", marker)]):
            continue
        supplier = supplier_by_xmlid.get(supplier_xmlid) or suppliers[index % len(suppliers)]
        product = product_by_code[product_code]
        order_date = now - timedelta(days=days_ago, hours=2)
        po = env["purchase.order"].create(
            {
                "partner_id": supplier.id,
                "origin": marker,
                "date_order": order_date,
                "ua_supplier_tracking_url": f"https://tracking.example/{marker}",
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": product.product_variant_id.id,
                            "name": product.name,
                            "product_qty": qty,
                            "product_uom": unit.id,
                            "price_unit": product.standard_price or product.list_price * 0.65,
                            "date_planned": order_date + timedelta(days=supplier.ua_supplier_delivery_days or 1),
                        },
                    )
                ],
            }
        )
        po.button_confirm()
        po.write(
            {
                "date_order": order_date,
                "ua_supplier_external_order_ref": f"SUP-DEMO-{index + 1:05d}",
                "ua_supplier_tracking_status": final_status,
                "ua_last_tracking_sync_at": now - timedelta(hours=index),
            }
        )
        status_flow = ["sent", "confirmed", "packed", "in_transit", "arrived", "received"]
        for step_index, status in enumerate(status_flow[: status_flow.index(final_status) + 1]):
            env["ua.auto.parts.supplier.order.event"].create(
                {
                    "purchase_id": po.id,
                    "event_at": order_date + timedelta(hours=4 + step_index * 10),
                    "status": status,
                    "location": warehouses[(index + step_index) % len(warehouses)],
                    "description": status_uk[status],
                }
            )
        if final_status == "received":
            env["stock.quant"]._update_available_quantity(product.product_variant_id, shelf_fast, qty)

    doc_category = env["ua.document.category"].search([("code", "=", "purchase")], limit=1)
    if doc_category:
        for index, customer in enumerate(customers[:3]):
            marker = f"MVP-WEEK-DOC-{index + 1:02d}"
            if env["ua.document"].search_count([("name", "=", marker)]):
                continue
            document = env["ua.document"].create(
                {
                    "name": marker,
                    "category_id": doc_category.id,
                    "partner_id": customer.id,
                    "responsible_id": sales_users[index % len(sales_users)].id if sales_users else env.user.id,
                    "date": fields.Date.today() - timedelta(days=index + 1),
                    "description": f"<p>Демо-первинка за тиждень для {customer.name}.</p>",
                }
            )
            document.action_submit()

    ICP.set_param("ua_auto_parts.week_showcase_seeded", "1")
    env.cr.commit()
