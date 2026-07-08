from odoo import fields, models


class UaDocumentCategory(models.Model):
    _name = "ua.document.category"
    _description = "Категорія українського документа"
    _order = "sequence, name"

    name = fields.Char(string="Назва", required=True, translate=True)
    code = fields.Char(string="Код", required=True, copy=False, index=True)
    sequence = fields.Integer(string="Послідовність", default=10)
    active = fields.Boolean(string="Активно", default=True)
    description = fields.Text(string="Опис", translate=True)

    _sql_constraints = [
        (
            "ua_document_category_code_unique",
            "UNIQUE(code)",
            "Код категорії документа має бути унікальним.",
        )
    ]
