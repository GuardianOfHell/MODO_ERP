from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    ua_is_auto_parts_supplier = fields.Boolean(
        string="Постачальник автозапчастин",
        help="Позначає контрагента як постачальника автозапчастин для API-цін, наявності та замовлень.",
    )
    ua_supplier_api_enabled = fields.Boolean(string="API постачальника увімкнено")
    ua_supplier_api_base_url = fields.Char(string="Базова URL-адреса API постачальника")
    ua_supplier_api_external_code = fields.Char(string="Зовнішній код постачальника", index=True)
    ua_supplier_api_token_note = fields.Char(
        string="Посилання на API-токен",
        help="Посилання на запис у secret manager. Не зберігайте реальні API-токени відкритим текстом.",
    )
    ua_supplier_delivery_days = fields.Integer(string="Типовий термін доставки, днів", default=1)
    ua_supplier_offer_ids = fields.One2many(
        "ua.auto.parts.supplier.offer",
        "supplier_id",
        string="Товари постачальника",
    )
