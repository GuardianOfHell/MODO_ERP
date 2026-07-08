from odoo import _, api, fields, models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    ua_internal_number = fields.Char(
        string="Внутрішній номер UA",
        default=lambda self: _("Новий"),
        readonly=True,
        copy=False,
        index=True,
    )
    ua_primary_document_number = fields.Char(
        string="Номер первинного документа",
        copy=False,
        tracking=True,
    )
    ua_primary_document_date = fields.Date(
        string="Дата первинного документа",
        tracking=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"]
        for values in vals_list:
            if values.get("ua_internal_number", _("Новий")) == _("Новий"):
                values["ua_internal_number"] = (
                    sequence.next_by_code("ua.stock.picking") or _("Новий")
                )
        return super().create(vals_list)
