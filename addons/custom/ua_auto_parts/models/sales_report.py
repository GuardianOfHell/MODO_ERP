from odoo import fields, models, tools


class UaAutoPartsSalesReport(models.Model):
    _name = "ua.auto.parts.sales.report"
    _description = "Звіт продажів автозапчастин по продавцях"
    _auto = False
    _order = "date_order desc, salesperson_id, product_tmpl_id"

    date_order = fields.Datetime(string="Дата замовлення", readonly=True)
    order_id = fields.Many2one("sale.order", string="Замовлення продажу", readonly=True)
    salesperson_id = fields.Many2one("res.users", string="Продавець", readonly=True)
    partner_id = fields.Many2one("res.partner", string="Клієнт", readonly=True)
    product_tmpl_id = fields.Many2one("product.template", string="Товар", readonly=True)
    product_id = fields.Many2one("product.product", string="Варіант", readonly=True)
    product_uom_qty = fields.Float(string="Продано, к-сть", readonly=True)
    price_subtotal = fields.Monetary(string="Сума продажу", currency_field="currency_id", readonly=True)
    estimated_cost = fields.Monetary(string="Орієнтовна собівартість", currency_field="currency_id", readonly=True)
    estimated_margin = fields.Monetary(string="Орієнтовна маржа", currency_field="currency_id", readonly=True)
    commission_amount = fields.Monetary(string="Орієнтовна комісія", currency_field="currency_id", readonly=True)
    currency_id = fields.Many2one("res.currency", readonly=True)
    company_id = fields.Many2one("res.company", readonly=True)
    state = fields.Selection(
        [
            ("draft", "Комерційна пропозиція"),
            ("sent", "Пропозицію надіслано"),
            ("sale", "Замовлення продажу"),
            ("cancel", "Скасовано"),
        ],
        readonly=True,
    )

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    sol.id AS id,
                    so.date_order AS date_order,
                    so.id AS order_id,
                    so.user_id AS salesperson_id,
                    so.partner_id AS partner_id,
                    pt.id AS product_tmpl_id,
                    pp.id AS product_id,
                    sol.product_uom_qty AS product_uom_qty,
                    sol.price_subtotal AS price_subtotal,
                    COALESCE(offer_cost.min_supplier_price, 0.0) * sol.product_uom_qty AS estimated_cost,
                    sol.price_subtotal - (COALESCE(offer_cost.min_supplier_price, 0.0) * sol.product_uom_qty) AS estimated_margin,
                    sol.price_subtotal * COALESCE(so.ua_commission_percent, 0.0) / 100.0 AS commission_amount,
                    so.currency_id AS currency_id,
                    so.company_id AS company_id,
                    so.state AS state
                FROM sale_order_line sol
                JOIN sale_order so ON so.id = sol.order_id
                JOIN product_product pp ON pp.id = sol.product_id
                JOIN product_template pt ON pt.id = pp.product_tmpl_id
                LEFT JOIN (
                    SELECT product_tmpl_id, MIN(supplier_price) AS min_supplier_price
                    FROM ua_auto_parts_supplier_offer
                    WHERE active IS TRUE AND supplier_price > 0
                    GROUP BY product_tmpl_id
                ) offer_cost ON offer_cost.product_tmpl_id = pt.id
                WHERE so.state IN ('sale', 'done')
                  AND sol.display_type IS NULL
            )
            """
        )


class UaAutoPartsSalespersonSummary(models.Model):
    _name = "ua.auto.parts.salesperson.summary"
    _description = "Статистика продавців для розрахунку ЗП"
    _auto = False
    _order = "period_date desc, salesperson_id"

    period_date = fields.Date(string="Дата", readonly=True)
    salesperson_id = fields.Many2one("res.users", string="Продавець", readonly=True)
    order_count = fields.Integer(string="К-сть замовлень", readonly=True)
    customer_count = fields.Integer(string="К-сть клієнтів", readonly=True)
    sold_qty = fields.Float(string="Продано, к-сть", readonly=True)
    sales_amount = fields.Monetary(string="Сума продажів", currency_field="currency_id", readonly=True)
    estimated_cost = fields.Monetary(string="Орієнтовна собівартість", currency_field="currency_id", readonly=True)
    estimated_margin = fields.Monetary(string="Орієнтовна маржа", currency_field="currency_id", readonly=True)
    commission_amount = fields.Monetary(string="Комісія до ЗП", currency_field="currency_id", readonly=True)
    currency_id = fields.Many2one("res.currency", string="Валюта", readonly=True)
    company_id = fields.Many2one("res.company", string="Компанія", readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    row_number() OVER (
                        ORDER BY date_trunc('day', so.date_order)::date DESC, so.user_id, so.company_id
                    )::integer AS id,
                    date_trunc('day', so.date_order)::date AS period_date,
                    so.user_id AS salesperson_id,
                    COUNT(DISTINCT so.id)::integer AS order_count,
                    COUNT(DISTINCT so.partner_id)::integer AS customer_count,
                    SUM(sol.product_uom_qty) AS sold_qty,
                    SUM(sol.price_subtotal) AS sales_amount,
                    SUM(COALESCE(offer_cost.min_supplier_price, 0.0) * sol.product_uom_qty) AS estimated_cost,
                    SUM(sol.price_subtotal - (COALESCE(offer_cost.min_supplier_price, 0.0) * sol.product_uom_qty)) AS estimated_margin,
                    SUM(sol.price_subtotal * COALESCE(so.ua_commission_percent, 0.0) / 100.0) AS commission_amount,
                    so.currency_id AS currency_id,
                    so.company_id AS company_id
                FROM sale_order_line sol
                JOIN sale_order so ON so.id = sol.order_id
                JOIN product_product pp ON pp.id = sol.product_id
                JOIN product_template pt ON pt.id = pp.product_tmpl_id
                LEFT JOIN (
                    SELECT product_tmpl_id, MIN(supplier_price) AS min_supplier_price
                    FROM ua_auto_parts_supplier_offer
                    WHERE active IS TRUE AND supplier_price > 0
                    GROUP BY product_tmpl_id
                ) offer_cost ON offer_cost.product_tmpl_id = pt.id
                WHERE so.state IN ('sale', 'done')
                  AND sol.display_type IS NULL
                GROUP BY date_trunc('day', so.date_order)::date, so.user_id, so.currency_id, so.company_id
            )
            """
        )
