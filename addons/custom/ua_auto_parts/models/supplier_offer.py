from odoo import api, fields, models


class UaAutoPartsSupplierOffer(models.Model):
    _name = "ua.auto.parts.supplier.offer"
    _description = "Пропозиція постачальника автозапчастин"
    _order = "product_tmpl_id, store_price, supplier_id"
    _rec_name = "display_name"

    display_name = fields.Char(compute="_compute_display_name", store=True)
    active = fields.Boolean(default=True)
    supplier_id = fields.Many2one(
        "res.partner",
        string="Постачальник",
        required=True,
        domain=[("ua_is_auto_parts_supplier", "=", True)],
        index=True,
    )
    product_tmpl_id = fields.Many2one(
        "product.template",
        string="Товар",
        required=True,
        ondelete="cascade",
        index=True,
    )
    supplier_sku = fields.Char(string="Артикул постачальника", required=True, index=True)
    external_product_id = fields.Char(string="Зовнішній ID товару", index=True)
    external_warehouse = fields.Char(string="Склад / місто постачальника")
    currency_id = fields.Many2one(
        "res.currency",
        string="Валюта",
        required=True,
        default=lambda self: self.env.company.currency_id,
    )
    supplier_price = fields.Monetary(string="Ціна постачальника", currency_field="currency_id", required=True)
    markup_percent = fields.Float(string="Націнка магазину, %", default=25.0)
    store_price = fields.Monetary(
        string="Ціна магазину",
        currency_field="currency_id",
        compute="_compute_store_price",
        store=True,
    )
    available_qty = fields.Float(string="Наявність у постачальника")
    availability_state = fields.Selection(
        [
            ("in_stock", "Є в наявності"),
            ("limited", "Обмежено"),
            ("preorder", "Передзамовлення"),
            ("out", "Немає в наявності"),
        ],
        string="Статус наявності",
        compute="_compute_availability_state",
        store=True,
    )
    last_sync_at = fields.Datetime(string="Остання синхронізація API")
    delivery_days = fields.Integer(string="Термін доставки, днів", default=1)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, required=True)

    _sql_constraints = [
        (
            "supplier_sku_unique",
            "unique(supplier_id, supplier_sku, company_id)",
            "Артикул постачальника має бути унікальним для постачальника і компанії.",
        )
    ]

    @api.depends("supplier_id", "product_tmpl_id", "supplier_sku")
    def _compute_display_name(self):
        for offer in self:
            parts = [
                offer.product_tmpl_id.display_name or "Product",
                offer.supplier_id.display_name or "Supplier",
                offer.supplier_sku or "",
            ]
            offer.display_name = " / ".join(part for part in parts if part)

    @api.depends("supplier_price", "markup_percent")
    def _compute_store_price(self):
        for offer in self:
            offer.store_price = offer.supplier_price * (1 + (offer.markup_percent or 0.0) / 100.0)

    @api.depends("available_qty")
    def _compute_availability_state(self):
        for offer in self:
            if offer.available_qty <= 0:
                offer.availability_state = "out"
            elif offer.available_qty < 3:
                offer.availability_state = "limited"
            else:
                offer.availability_state = "in_stock"

    def action_mock_api_sync(self):
        now = fields.Datetime.now()
        for offer in self:
            offer.last_sync_at = now
        return True
