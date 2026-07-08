from odoo import _, api, fields, models, tools
from odoo.exceptions import ValidationError


CASH_CATEGORY_SELECTION = [
    ("sale_cash", "Оплата продажу готівкою"),
    ("sale_card", "Оплата продажу карткою"),
    ("sale_bank", "Оплата продажу на банківський рахунок"),
    ("supplier_payment", "Оплата постачальнику"),
    ("salary", "Зарплата"),
    ("advance", "Аванс працівнику"),
    ("cash_collection", "Інкасація / внесення в банк"),
    ("account_transfer", "Переказ між рахунками"),
    ("refund", "Повернення"),
    ("owner_funding", "Внесення власника"),
    ("other", "Інше"),
]


class UaAutoPartsCashAccount(models.Model):
    _name = "ua.auto.parts.cash.account"
    _description = "Каса / рахунок магазину"
    _order = "sequence, name"

    sequence = fields.Integer(string="Послідовність", default=10)
    name = fields.Char(string="Назва", required=True)
    code = fields.Char(string="Код", index=True)
    account_type = fields.Selection(
        [
            ("cash", "Готівкова каса"),
            ("card", "Картковий рахунок / POS"),
            ("bank", "Банківський рахунок"),
            ("other", "Інший рахунок"),
        ],
        string="Тип рахунку",
        required=True,
        default="cash",
        index=True,
    )
    responsible_user_id = fields.Many2one("res.users", string="Відповідальний")
    currency_id = fields.Many2one(
        "res.currency",
        string="Валюта",
        required=True,
        default=lambda self: self.env.company.currency_id,
    )
    initial_balance = fields.Monetary(string="Початковий залишок", currency_field="currency_id", default=0.0)
    current_balance = fields.Monetary(
        string="Поточний залишок",
        currency_field="currency_id",
        compute="_compute_current_balance",
    )
    transaction_ids = fields.One2many(
        "ua.auto.parts.cash.transaction",
        "account_id",
        string="Операції з рахунку",
    )
    incoming_transfer_ids = fields.One2many(
        "ua.auto.parts.cash.transaction",
        "target_account_id",
        string="Вхідні перекази",
    )
    active = fields.Boolean(string="Активно", default=True)
    note = fields.Text(string="Примітка")
    company_id = fields.Many2one("res.company", string="Компанія", default=lambda self: self.env.company, required=True)

    _sql_constraints = [
        ("code_company_unique", "unique(code, company_id)", "Код каси/рахунку має бути унікальним у межах компанії."),
    ]

    def _compute_current_balance(self):
        tx_model = self.env["ua.auto.parts.cash.transaction"].sudo()
        for account in self:
            balance = account.initial_balance
            outgoing = tx_model.search([("account_id", "=", account.id), ("state", "=", "posted")])
            incoming = tx_model.search(
                [
                    ("target_account_id", "=", account.id),
                    ("operation_type", "=", "transfer"),
                    ("state", "=", "posted"),
                ]
            )
            for tx in outgoing:
                if tx.operation_type == "income":
                    balance += tx.amount
                elif tx.operation_type in ("expense", "transfer"):
                    balance -= tx.amount
            balance += sum(incoming.mapped("amount"))
            account.current_balance = balance


class UaAutoPartsCashTransaction(models.Model):
    _name = "ua.auto.parts.cash.transaction"
    _description = "Рух коштів магазину"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"

    name = fields.Char(
        string="Номер",
        default=lambda self: _("Новий"),
        readonly=True,
        copy=False,
        index=True,
        tracking=True,
    )
    date = fields.Datetime(string="Дата/час", required=True, default=fields.Datetime.now, tracking=True)
    operation_type = fields.Selection(
        [
            ("income", "Надходження"),
            ("expense", "Списання"),
            ("transfer", "Переказ між касами/рахунками"),
        ],
        string="Тип операції",
        required=True,
        default="expense",
        tracking=True,
    )
    category = fields.Selection(
        CASH_CATEGORY_SELECTION,
        string="Куди/звідки гроші",
        required=True,
        default="supplier_payment",
        tracking=True,
    )
    account_id = fields.Many2one(
        "ua.auto.parts.cash.account",
        string="Каса / рахунок",
        required=True,
        index=True,
        tracking=True,
    )
    target_account_id = fields.Many2one(
        "ua.auto.parts.cash.account",
        string="Куди переказано",
        index=True,
        tracking=True,
    )
    currency_id = fields.Many2one(
        "res.currency",
        string="Валюта",
        required=True,
        default=lambda self: self.env.company.currency_id,
    )
    amount = fields.Monetary(string="Сума", currency_field="currency_id", required=True, tracking=True)
    salesperson_id = fields.Many2one(
        "res.users",
        string="Хто провів / продавець",
        default=lambda self: self.env.user,
        tracking=True,
    )
    employee_id = fields.Many2one(
        "res.users",
        string="Працівник для ЗП/авансу",
        tracking=True,
        help="Заповнюється для зарплати або авансу.",
    )
    partner_id = fields.Many2one("res.partner", string="Контрагент", tracking=True)
    purchase_id = fields.Many2one("purchase.order", string="Закупівля / замовлення постачальнику")
    sale_id = fields.Many2one("sale.order", string="Продаж")
    sale_payment_line_id = fields.Many2one(
        "ua.auto.parts.sale.payment.line",
        string="Рядок оплати продажу",
        readonly=True,
        copy=False,
    )
    destination = fields.Char(
        string="Призначення / куди пішли гроші",
        required=True,
        tracking=True,
    )
    note = fields.Text(string="Коментар")
    state = fields.Selection(
        [
            ("draft", "Чернетка"),
            ("posted", "Проведено"),
            ("cancelled", "Скасовано"),
        ],
        string="Статус",
        default="draft",
        required=True,
        tracking=True,
    )
    posted_at = fields.Datetime(string="Дата проведення", readonly=True)
    company_id = fields.Many2one("res.company", string="Компанія", default=lambda self: self.env.company, required=True)

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env["ir.sequence"]
        for values in vals_list:
            if values.get("name", _("Новий")) == _("Новий"):
                values["name"] = sequence.next_by_code("ua.auto.parts.cash.transaction") or _("Новий")
        return super().create(vals_list)

    @api.constrains("amount")
    def _check_amount(self):
        for tx in self:
            if tx.amount <= 0:
                raise ValidationError(_("Сума має бути більшою за нуль."))

    @api.constrains("operation_type", "target_account_id", "account_id")
    def _check_transfer_accounts(self):
        for tx in self:
            if tx.operation_type == "transfer":
                if not tx.target_account_id:
                    raise ValidationError(_("Для переказу потрібно вибрати рахунок призначення."))
                if tx.target_account_id == tx.account_id:
                    raise ValidationError(_("Каса-джерело і каса-призначення не можуть збігатися."))

    def action_post(self):
        for tx in self:
            tx.write({"state": "posted", "posted_at": fields.Datetime.now()})
        return True

    def action_cancel(self):
        self.write({"state": "cancelled"})
        return True

    def action_reset_to_draft(self):
        self.write({"state": "draft", "posted_at": False})
        return True


class UaAutoPartsCashReport(models.Model):
    _name = "ua.auto.parts.cash.report"
    _description = "Звіт руху коштів"
    _auto = False
    _order = "period_date desc, account_id"

    period_date = fields.Date(string="Дата", readonly=True)
    account_id = fields.Many2one("ua.auto.parts.cash.account", string="Каса / рахунок", readonly=True)
    account_type = fields.Selection(
        related="account_id.account_type",
        string="Тип рахунку",
        readonly=True,
    )
    salesperson_id = fields.Many2one("res.users", string="Хто провів", readonly=True)
    employee_id = fields.Many2one("res.users", string="Працівник ЗП/авансу", readonly=True)
    partner_id = fields.Many2one("res.partner", string="Контрагент", readonly=True)
    operation_type = fields.Selection(
        [
            ("income", "Надходження"),
            ("expense", "Списання"),
            ("transfer", "Переказ"),
        ],
        string="Тип операції",
        readonly=True,
    )
    category = fields.Selection(
        selection=CASH_CATEGORY_SELECTION,
        string="Категорія",
        readonly=True,
    )
    income_amount = fields.Monetary(string="Надходження", currency_field="currency_id", readonly=True)
    expense_amount = fields.Monetary(string="Списання", currency_field="currency_id", readonly=True)
    transfer_in_amount = fields.Monetary(string="Перекази вхідні", currency_field="currency_id", readonly=True)
    transfer_out_amount = fields.Monetary(string="Перекази вихідні", currency_field="currency_id", readonly=True)
    net_amount = fields.Monetary(string="Чистий рух", currency_field="currency_id", readonly=True)
    currency_id = fields.Many2one("res.currency", string="Валюта", readonly=True)
    company_id = fields.Many2one("res.company", string="Компанія", readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    row_number() OVER (
                        ORDER BY period_date DESC, account_id, operation_type, category, salesperson_id
                    )::integer AS id,
                    period_date,
                    account_id,
                    salesperson_id,
                    employee_id,
                    partner_id,
                    operation_type,
                    category,
                    SUM(income_amount) AS income_amount,
                    SUM(expense_amount) AS expense_amount,
                    SUM(transfer_in_amount) AS transfer_in_amount,
                    SUM(transfer_out_amount) AS transfer_out_amount,
                    SUM(net_amount) AS net_amount,
                    currency_id,
                    company_id
                FROM (
                    SELECT
                        date::date AS period_date,
                        account_id AS account_id,
                        salesperson_id,
                        employee_id,
                        partner_id,
                        operation_type,
                        category,
                        CASE WHEN operation_type = 'income' THEN amount ELSE 0.0 END AS income_amount,
                        CASE WHEN operation_type = 'expense' THEN amount ELSE 0.0 END AS expense_amount,
                        0.0 AS transfer_in_amount,
                        CASE WHEN operation_type = 'transfer' THEN amount ELSE 0.0 END AS transfer_out_amount,
                        CASE
                            WHEN operation_type = 'income' THEN amount
                            WHEN operation_type IN ('expense', 'transfer') THEN -amount
                            ELSE 0.0
                        END AS net_amount,
                        currency_id,
                        company_id
                    FROM ua_auto_parts_cash_transaction
                    WHERE state = 'posted'
                    UNION ALL
                    SELECT
                        date::date AS period_date,
                        target_account_id AS account_id,
                        salesperson_id,
                        employee_id,
                        partner_id,
                        operation_type,
                        category,
                        0.0 AS income_amount,
                        0.0 AS expense_amount,
                        amount AS transfer_in_amount,
                        0.0 AS transfer_out_amount,
                        amount AS net_amount,
                        currency_id,
                        company_id
                    FROM ua_auto_parts_cash_transaction
                    WHERE state = 'posted'
                      AND operation_type = 'transfer'
                      AND target_account_id IS NOT NULL
                ) report_rows
                GROUP BY
                    period_date, account_id, salesperson_id, employee_id, partner_id,
                    operation_type, category, currency_id, company_id
            )
            """
        )


class UaAutoPartsCashBalanceSummary(models.Model):
    _name = "ua.auto.parts.cash.balance.summary"
    _description = "Загальна статистика кас і рахунків"
    _auto = False
    _order = "sequence, account_type"

    sequence = fields.Integer(string="Послідовність", readonly=True)
    account_type = fields.Selection(
        [
            ("cash", "Готівкові каси"),
            ("card", "Карткові рахунки / POS"),
            ("bank", "Банківські рахунки"),
            ("other", "Інші рахунки"),
        ],
        string="Тип рахунку",
        readonly=True,
    )
    account_count = fields.Integer(string="К-сть рахунків", readonly=True)
    initial_balance = fields.Monetary(string="Початковий залишок", currency_field="currency_id", readonly=True)
    income_amount = fields.Monetary(string="Надходження", currency_field="currency_id", readonly=True)
    expense_amount = fields.Monetary(string="Списання", currency_field="currency_id", readonly=True)
    transfer_in_amount = fields.Monetary(string="Перекази вхідні", currency_field="currency_id", readonly=True)
    transfer_out_amount = fields.Monetary(string="Перекази вихідні", currency_field="currency_id", readonly=True)
    current_balance = fields.Monetary(string="Поточний залишок", currency_field="currency_id", readonly=True)
    currency_id = fields.Many2one("res.currency", string="Валюта", readonly=True)
    company_id = fields.Many2one("res.company", string="Компанія", readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                WITH tx_out AS (
                    SELECT
                        account_id,
                        SUM(CASE WHEN operation_type = 'income' THEN amount ELSE 0.0 END) AS income_amount,
                        SUM(CASE WHEN operation_type = 'expense' THEN amount ELSE 0.0 END) AS expense_amount,
                        SUM(CASE WHEN operation_type = 'transfer' THEN amount ELSE 0.0 END) AS transfer_out_amount
                    FROM ua_auto_parts_cash_transaction
                    WHERE state = 'posted'
                    GROUP BY account_id
                ),
                tx_in AS (
                    SELECT
                        target_account_id AS account_id,
                        SUM(amount) AS transfer_in_amount
                    FROM ua_auto_parts_cash_transaction
                    WHERE state = 'posted'
                      AND operation_type = 'transfer'
                      AND target_account_id IS NOT NULL
                    GROUP BY target_account_id
                ),
                account_balances AS (
                    SELECT
                        account.account_type,
                        account.currency_id,
                        account.company_id,
                        account.initial_balance,
                        COALESCE(tx_out.income_amount, 0.0) AS income_amount,
                        COALESCE(tx_out.expense_amount, 0.0) AS expense_amount,
                        COALESCE(tx_in.transfer_in_amount, 0.0) AS transfer_in_amount,
                        COALESCE(tx_out.transfer_out_amount, 0.0) AS transfer_out_amount,
                        account.initial_balance
                            + COALESCE(tx_out.income_amount, 0.0)
                            - COALESCE(tx_out.expense_amount, 0.0)
                            + COALESCE(tx_in.transfer_in_amount, 0.0)
                            - COALESCE(tx_out.transfer_out_amount, 0.0) AS current_balance
                    FROM ua_auto_parts_cash_account account
                    LEFT JOIN tx_out ON tx_out.account_id = account.id
                    LEFT JOIN tx_in ON tx_in.account_id = account.id
                    WHERE account.active IS TRUE
                )
                SELECT
                    row_number() OVER (ORDER BY account_type, currency_id, company_id)::integer AS id,
                    CASE
                        WHEN account_type = 'cash' THEN 10
                        WHEN account_type = 'card' THEN 20
                        WHEN account_type = 'bank' THEN 30
                        ELSE 40
                    END AS sequence,
                    account_type,
                    COUNT(*)::integer AS account_count,
                    SUM(initial_balance) AS initial_balance,
                    SUM(income_amount) AS income_amount,
                    SUM(expense_amount) AS expense_amount,
                    SUM(transfer_in_amount) AS transfer_in_amount,
                    SUM(transfer_out_amount) AS transfer_out_amount,
                    SUM(current_balance) AS current_balance,
                    currency_id,
                    company_id
                FROM account_balances
                GROUP BY account_type, currency_id, company_id
            )
            """
        )
