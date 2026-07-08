from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    ua_part_number = fields.Char(string="Артикул запчастини", index=True)
    ua_part_brand = fields.Char(string="Бренд запчастини", index=True)
    ua_vehicle_model = fields.Char(string="Авто / сумісність")
    ua_vehicle_year_from = fields.Integer(string="Рік від")
    ua_vehicle_year_to = fields.Integer(string="Рік до")
    ua_default_markup_percent = fields.Float(string="Типова націнка магазину, %", default=25.0)
    ua_supplier_offer_ids = fields.One2many(
        "ua.auto.parts.supplier.offer",
        "product_tmpl_id",
        string="Пропозиції постачальників",
    )
    ua_best_supplier_offer_id = fields.Many2one(
        "ua.auto.parts.supplier.offer",
        string="Найкраща пропозиція постачальника",
        compute="_compute_best_supplier_offer",
    )
    ua_best_supplier_price = fields.Monetary(
        string="Найкраща ціна постачальника",
        currency_field="currency_id",
        compute="_compute_best_supplier_offer",
    )
    ua_best_store_price = fields.Monetary(
        string="Ціна магазину за найкращою пропозицією",
        currency_field="currency_id",
        compute="_compute_best_supplier_offer",
    )
    ua_best_available_qty = fields.Float(
        string="Доступно у найкращого постачальника",
        compute="_compute_best_supplier_offer",
    )
    ua_compatibility_ids = fields.One2many(
        "ua.auto.parts.product.compatibility",
        "product_tmpl_id",
        string="Сумісність з авто / VIN",
    )
    ua_compatibility_count = fields.Integer(
        string="К-сть сумісностей",
        compute="_compute_ua_compatibility_count",
    )

    def _compute_ua_compatibility_count(self):
        for product in self:
            product.ua_compatibility_count = len(product.ua_compatibility_ids)

    @api.depends(
        "ua_supplier_offer_ids.active",
        "ua_supplier_offer_ids.available_qty",
        "ua_supplier_offer_ids.supplier_price",
        "ua_supplier_offer_ids.store_price",
    )
    def _compute_best_supplier_offer(self):
        for product in self:
            offers = product.ua_supplier_offer_ids.filtered(
                lambda offer: offer.active and offer.available_qty > 0 and offer.supplier_price > 0
            )
            best = offers.sorted(key=lambda offer: (offer.store_price, -offer.available_qty))[:1]
            offer = best[0] if best else self.env["ua.auto.parts.supplier.offer"]
            product.ua_best_supplier_offer_id = offer
            product.ua_best_supplier_price = offer.supplier_price if offer else 0.0
            product.ua_best_store_price = offer.store_price if offer else 0.0
            product.ua_best_available_qty = offer.available_qty if offer else 0.0
