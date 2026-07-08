from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.float_utils import float_compare


SALE_PAYMENT_METHOD_SELECTION = [
    ("cash", "Готівка"),
    ("card", "Картка / POS-термінал"),
    ("bank", "Банківський рахунок"),
    ("other", "Інший рахунок"),
]


class SaleOrder(models.Model):
    _inherit = "sale.order"

    ua_commission_percent = fields.Float(string="Комісія продавця, %", default=3.0)
    ua_commission_amount = fields.Monetary(
        string="Орієнтовна комісія",
        currency_field="currency_id",
        compute="_compute_ua_commission_amount",
        store=True,
    )
    ua_payment_method = fields.Selection(
        SALE_PAYMENT_METHOD_SELECTION,
        string="Як прийняли оплату",
        default="cash",
        tracking=True,
    )
    ua_cash_account_id = fields.Many2one(
        "ua.auto.parts.cash.account",
        string="Каса / рахунок оплати",
        domain="[('active', '=', True)]",
        tracking=True,
    )
    ua_cash_transaction_id = fields.Many2one(
        "ua.auto.parts.cash.transaction",
        string="Операція в касі",
        readonly=True,
        copy=False,
    )
    ua_cash_transaction_count = fields.Integer(
        string="К-сть касових операцій",
        compute="_compute_ua_cash_transaction_count",
    )
    ua_payment_line_ids = fields.One2many(
        "ua.auto.parts.sale.payment.line",
        "sale_id",
        string="Розбиття оплати",
        copy=True,
    )
    ua_payment_total_amount = fields.Monetary(
        string="Внесено оплат",
        currency_field="currency_id",
        compute="_compute_ua_payment_amounts",
    )
    ua_payment_balance_amount = fields.Monetary(
        string="Залишилось оплатити",
        currency_field="currency_id",
        compute="_compute_ua_payment_amounts",
    )

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        if "ua_cash_account_id" in fields_list and not values.get("ua_cash_account_id"):
            account = self._ua_get_default_cash_account(values.get("ua_payment_method") or "cash")
            if account:
                values["ua_cash_account_id"] = account.id
        return values

    @api.depends("amount_untaxed", "ua_commission_percent")
    def _compute_ua_commission_amount(self):
        for order in self:
            order.ua_commission_amount = order.amount_untaxed * (order.ua_commission_percent or 0.0) / 100.0

    def _compute_ua_cash_transaction_count(self):
        tx_model = self.env["ua.auto.parts.cash.transaction"]
        for order in self:
            order.ua_cash_transaction_count = tx_model.search_count([("sale_id", "=", order.id)])

    @api.depends("amount_total", "ua_payment_line_ids.amount")
    def _compute_ua_payment_amounts(self):
        for order in self:
            paid = sum(order.ua_payment_line_ids.mapped("amount"))
            order.ua_payment_total_amount = paid
            order.ua_payment_balance_amount = order.amount_total - paid

    @api.onchange("ua_payment_method")
    def _onchange_ua_payment_method(self):
        for order in self:
            account = order._ua_get_default_cash_account(order.ua_payment_method)
            order.ua_cash_account_id = account.id if account else False

    def action_confirm(self):
        self._ua_validate_sale_payment_lines()
        result = super().action_confirm()
        self._ua_auto_validate_store_deliveries()
        self._ua_create_sale_cash_transactions()
        return result

    def action_view_ua_cash_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Рух коштів за продажем",
            "res_model": "ua.auto.parts.cash.transaction",
            "view_mode": "list,form",
            "domain": [("sale_id", "=", self.id)],
            "context": {
                "default_sale_id": self.id,
                "default_partner_id": self.partner_id.id,
                "default_salesperson_id": self.user_id.id or self.env.user.id,
            },
        }

    def _ua_get_default_cash_account(self, payment_method):
        domain = [("active", "=", True)]
        if payment_method:
            domain.append(("account_type", "=", payment_method))
        return self.env["ua.auto.parts.cash.account"].search(domain, order="sequence, id", limit=1)

    def _ua_payment_category(self):
        self.ensure_one()
        if self.ua_payment_method == "card" or self.ua_cash_account_id.account_type == "card":
            return "sale_card"
        if self.ua_payment_method == "bank" or self.ua_cash_account_id.account_type == "bank":
            return "sale_bank"
        return "sale_cash"

    def _ua_payment_line_category(self, payment_line):
        if payment_line.payment_method == "card" or payment_line.cash_account_id.account_type == "card":
            return "sale_card"
        if payment_line.payment_method == "bank" or payment_line.cash_account_id.account_type == "bank":
            return "sale_bank"
        return "sale_cash"

    def _ua_validate_sale_payment_lines(self):
        for order in self:
            total_paid = sum(order.ua_payment_line_ids.mapped("amount"))
            if (
                order.ua_payment_line_ids
                and float_compare(total_paid, order.amount_total, precision_rounding=order.currency_id.rounding) > 0
            ):
                raise ValidationError(
                    _(
                        "Сума оплат за продажем %(order)s більша за суму продажу. "
                        "Оплати: %(paid).2f, сума продажу: %(total).2f."
                    )
                    % {"order": order.name, "paid": total_paid, "total": order.amount_total}
                )

    def _ua_prepare_default_sale_payment_line(self):
        self.ensure_one()
        account = self.ua_cash_account_id or self._ua_get_default_cash_account(self.ua_payment_method)
        if not account:
            return False
        if not self.ua_cash_account_id:
            self.ua_cash_account_id = account
        return self.env["ua.auto.parts.sale.payment.line"].create(
            {
                "sale_id": self.id,
                "payment_method": self.ua_payment_method or account.account_type,
                "cash_account_id": account.id,
                "amount": self.amount_total,
            }
        )

    def _ua_create_sale_cash_transactions(self):
        tx_model = self.env["ua.auto.parts.cash.transaction"]
        for order in self:
            if not order.ua_payment_line_ids and tx_model.search_count([("sale_id", "=", order.id), ("state", "!=", "cancelled")]):
                continue
            if float_compare(order.amount_total, 0.0, precision_rounding=order.currency_id.rounding) <= 0:
                continue

            if not order.ua_payment_line_ids and not order._ua_prepare_default_sale_payment_line():
                continue

            first_tx = order.ua_cash_transaction_id
            for payment_line in order.ua_payment_line_ids.filtered(lambda line: not line.cash_transaction_id):
                tx = tx_model.create(
                    {
                        "operation_type": "income",
                        "category": order._ua_payment_line_category(payment_line),
                        "account_id": payment_line.cash_account_id.id,
                        "currency_id": order.currency_id.id,
                        "amount": payment_line.amount,
                        "salesperson_id": order.user_id.id or self.env.user.id,
                        "partner_id": order.partner_id.id,
                        "sale_id": order.id,
                        "sale_payment_line_id": payment_line.id,
                        "destination": f"Оплата продажу {order.name}: {payment_line.cash_account_id.display_name}",
                        "date": order.date_order or fields.Datetime.now(),
                    }
                )
                tx.action_post()
                payment_line.cash_transaction_id = tx.id
                if not first_tx:
                    first_tx = tx
            if first_tx and order.ua_cash_transaction_id != first_tx:
                order.ua_cash_transaction_id = first_tx.id

    def _ua_auto_validate_store_deliveries(self):
        """Immediately post fully available outgoing deliveries for shop sales.

        The MVP models a counter-sale workflow: when a seller confirms a sale
        for an in-stock auto part, the customer physically leaves with the
        part, so the on-hand quantity must decrease right away. Standard Odoo
        creates a delivery at sale confirmation and waits for a warehouse user
        to validate it. That is correct for classic logistics, but too indirect
        for this demo/store workflow.
        """

        for order in self:
            pickings = order.picking_ids.filtered(
                lambda picking: picking.picking_type_code == "outgoing"
                and picking.state not in ("done", "cancel")
            )
            for picking in pickings:
                picking.action_assign()
                moves = picking.move_ids.filtered(
                    lambda move: move.state not in ("done", "cancel")
                    and move.product_id.type == "consu"
                    and move.product_id.is_storable
                )
                if not moves:
                    continue

                all_reserved = True
                for move in moves:
                    if (
                        float_compare(
                            move.quantity,
                            move.product_uom_qty,
                            precision_rounding=move.product_uom.rounding,
                        )
                        < 0
                    ):
                        all_reserved = False
                        break
                if not all_reserved:
                    continue

                for move in moves:
                    move.quantity = move.product_uom_qty
                    move.picked = True

                picking.with_context(
                    skip_backorder=True,
                    skip_sanity_check=True,
                ).button_validate()


class UaAutoPartsSalePaymentLine(models.Model):
    _name = "ua.auto.parts.sale.payment.line"
    _description = "Рядок оплати продажу"
    _order = "sequence, id"

    sequence = fields.Integer(string="Послідовність", default=10)
    sale_id = fields.Many2one("sale.order", string="Продаж", required=True, ondelete="cascade", index=True)
    payment_method = fields.Selection(
        SALE_PAYMENT_METHOD_SELECTION,
        string="Спосіб оплати",
        required=True,
        default="cash",
    )
    cash_account_id = fields.Many2one(
        "ua.auto.parts.cash.account",
        string="Каса / рахунок",
        required=True,
        domain="[('active', '=', True)]",
    )
    currency_id = fields.Many2one(related="sale_id.currency_id", string="Валюта", readonly=True)
    amount = fields.Monetary(string="Сума", currency_field="currency_id", required=True)
    cash_transaction_id = fields.Many2one(
        "ua.auto.parts.cash.transaction",
        string="Операція в касі",
        readonly=True,
        copy=False,
    )
    note = fields.Char(string="Коментар")
    company_id = fields.Many2one(related="sale_id.company_id", string="Компанія", readonly=True, store=True)

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        payment_method = values.get("payment_method") or "cash"
        if "cash_account_id" in fields_list and not values.get("cash_account_id"):
            account = self.env["sale.order"]._ua_get_default_cash_account(payment_method)
            if account:
                values["cash_account_id"] = account.id
        return values

    @api.onchange("payment_method")
    def _onchange_payment_method(self):
        for line in self:
            account = self.env["sale.order"]._ua_get_default_cash_account(line.payment_method)
            line.cash_account_id = account.id if account else False

    @api.onchange("cash_account_id")
    def _onchange_cash_account_id(self):
        for line in self:
            if line.cash_account_id and line.cash_account_id.account_type in dict(SALE_PAYMENT_METHOD_SELECTION):
                line.payment_method = line.cash_account_id.account_type

    @api.constrains("amount")
    def _check_amount(self):
        for line in self:
            if line.amount <= 0:
                raise ValidationError(_("Сума рядка оплати має бути більшою за нуль."))
