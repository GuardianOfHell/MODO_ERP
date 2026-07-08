from odoo import fields, models, tools


class UaStockInventoryReport(models.Model):
    _name = "ua.stock.inventory.report"
    _description = "Звіт залишків на складі"
    _auto = False
    _order = "location_id, product_id"

    product_id = fields.Many2one("product.product", string="Товар", readonly=True)
    location_id = fields.Many2one("stock.location", string="Місце зберігання", readonly=True)
    company_id = fields.Many2one("res.company", string="Компанія", readonly=True)
    quantity = fields.Float(
        string="На складі",
        readonly=True,
        digits="Product Unit of Measure",
    )
    reserved_quantity = fields.Float(
        string="Зарезервовано",
        readonly=True,
        digits="Product Unit of Measure",
    )
    available_quantity = fields.Float(
        string="Доступно",
        readonly=True,
        digits="Product Unit of Measure",
    )

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    MIN(sq.id) AS id,
                    sq.product_id AS product_id,
                    sq.location_id AS location_id,
                    sq.company_id AS company_id,
                    SUM(sq.quantity) AS quantity,
                    SUM(sq.reserved_quantity) AS reserved_quantity,
                    SUM(sq.quantity - sq.reserved_quantity) AS available_quantity
                FROM stock_quant sq
                JOIN stock_location sl ON sl.id = sq.location_id
                WHERE sl.usage = 'internal'
                GROUP BY sq.product_id, sq.location_id, sq.company_id
            )
            """
        )
