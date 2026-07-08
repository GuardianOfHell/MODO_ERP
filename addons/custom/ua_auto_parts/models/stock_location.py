from odoo import fields, models


class StockLocation(models.Model):
    _inherit = "stock.location"

    ua_storage_code = fields.Char(string="Код місця зберігання", index=True)
    ua_storage_note = fields.Char(string="Примітка до місця зберігання")
