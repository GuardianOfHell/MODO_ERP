from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = "res.partner"

    ua_edrpou = fields.Char(
        string="ЄДРПОУ",
        copy=False,
        index=True,
        help="Український реєстраційний код компанії.",
    )
    ua_tax_id = fields.Char(
        string="ІПН / податковий номер",
        copy=False,
        index=True,
        help="Ідентифікатор платника податків для українських первинних документів.",
    )
    ua_vat_status = fields.Selection(
        selection=[
            ("not_registered", "Не зареєстровано"),
            ("registered", "Платник ПДВ"),
            ("single_tax", "Платник єдиного податку"),
        ],
        string="Статус платника податків",
        default="not_registered",
    )
    ua_partner_type = fields.Selection(
        selection=[
            ("company", "Юридична особа"),
            ("entrepreneur", "ФОП"),
            ("individual", "Фізична особа"),
            ("government", "Державна установа"),
        ],
        string="Тип українського контрагента",
        default="company",
        index=True,
    )

    @api.constrains("ua_edrpou")
    def _check_ua_edrpou(self):
        for partner in self.filtered("ua_edrpou"):
            value = partner.ua_edrpou.strip()
            if not value.isdigit() or len(value) not in (8, 10):
                raise ValidationError(
                    _("ЄДРПОУ має містити рівно 8 або 10 цифр.")
                )

    @api.constrains("ua_tax_id")
    def _check_ua_tax_id(self):
        for partner in self.filtered("ua_tax_id"):
            value = partner.ua_tax_id.strip()
            if not value.isdigit() or len(value) not in (10, 12):
                raise ValidationError(
                    _("ІПН / податковий номер має містити рівно 10 або 12 цифр.")
                )
