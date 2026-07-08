from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    ua_uktzed_code = fields.Char(
        string="Код УКТЗЕД",
        index=True,
        help=(
            "Необовʼязковий український код класифікації товару. "
            "Значення інформаційне і юридично не валідується."
        ),
    )
