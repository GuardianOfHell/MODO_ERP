from odoo import _, api, fields, models
from odoo.exceptions import UserError


class UaDocument(models.Model):
    _name = "ua.document"
    _description = "Український бізнес-документ"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"

    name = fields.Char(string="Назва", required=True, tracking=True)
    number = fields.Char(
        string="Номер",
        default=lambda self: _("Новий"),
        required=True,
        readonly=True,
        copy=False,
        index=True,
        tracking=True,
    )
    category_id = fields.Many2one(
        "ua.document.category",
        string="Категорія",
        required=True,
        ondelete="restrict",
        tracking=True,
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Контрагент",
        ondelete="restrict",
        tracking=True,
    )
    responsible_id = fields.Many2one(
        "res.users",
        string="Відповідальний",
        required=True,
        default=lambda self: self.env.user,
        tracking=True,
    )
    date = fields.Date(
        string="Дата",
        required=True,
        default=fields.Date.context_today,
        tracking=True,
    )
    state = fields.Selection(
        selection=[
            ("draft", "Чернетка"),
            ("review", "На погодженні"),
            ("approved", "Погоджено"),
            ("rejected", "Відхилено"),
            ("archived", "Архів"),
        ],
        string="Статус",
        default="draft",
        required=True,
        copy=False,
        index=True,
        tracking=True,
    )
    description = fields.Html(string="Опис", sanitize=True)
    company_id = fields.Many2one(
        "res.company",
        string="Компанія",
        required=True,
        default=lambda self: self.env.company,
        index=True,
    )
    active = fields.Boolean(string="Активно", default=True)

    _sql_constraints = [
        (
            "ua_document_number_company_unique",
            "UNIQUE(number, company_id)",
            "Номер документа має бути унікальним у межах компанії.",
        )
    ]

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"]
        for values in vals_list:
            if values.get("number", _("Новий")) == _("Новий"):
                values["number"] = sequence.next_by_code("ua.document") or _("Новий")
        return super().create(vals_list)

    def _ensure_state(self, allowed_states):
        invalid = self.filtered(lambda document: document.state not in allowed_states)
        if invalid:
            raise UserError(
                _("Ця дія недоступна з поточного статусу документа.")
            )

    def _ensure_approver(self):
        if not self.env.user.has_group("ua_core_base.group_ua_director"):
            raise UserError(_("Погодити або відхилити може тільки директор або адміністратор."))

    def action_submit(self):
        self._ensure_state({"draft", "rejected"})
        self.write({"state": "review", "active": True})
        return True

    def action_approve(self):
        self._ensure_approver()
        self._ensure_state({"review"})
        self.write({"state": "approved"})
        return True

    def action_reject(self):
        self._ensure_approver()
        self._ensure_state({"review"})
        self.write({"state": "rejected"})
        return True

    def action_archive(self):
        self._ensure_approver()
        self._ensure_state({"approved", "rejected"})
        self.write({"state": "archived", "active": False})
        return True

    def action_reset_to_draft(self):
        self._ensure_state({"review", "rejected", "archived"})
        self.write({"state": "draft", "active": True})
        return True
