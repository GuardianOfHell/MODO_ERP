from odoo import fields, models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    ua_supplier_external_order_ref = fields.Char(string="Зовнішній номер замовлення постачальника", copy=False, index=True)
    ua_supplier_tracking_status = fields.Selection(
        [
            ("draft", "Не надіслано"),
            ("sent", "Надіслано постачальнику"),
            ("confirmed", "Підтверджено постачальником"),
            ("packed", "Укомплектовано"),
            ("in_transit", "В дорозі"),
            ("arrived", "Прибуло"),
            ("received", "Отримано"),
            ("cancelled", "Скасовано"),
        ],
        string="Статус доставки постачальника",
        default="draft",
        tracking=True,
    )
    ua_supplier_tracking_url = fields.Char(string="Посилання на трекінг")
    ua_last_tracking_sync_at = fields.Datetime(string="Остання синхронізація трекінгу")
    ua_tracking_event_ids = fields.One2many(
        "ua.auto.parts.supplier.order.event",
        "purchase_id",
        string="Події трекінгу",
    )

    def action_mock_send_to_supplier_api(self):
        sequence = self.env["ir.sequence"]
        for order in self:
            if not order.ua_supplier_external_order_ref:
                order.ua_supplier_external_order_ref = sequence.next_by_code("ua.auto.parts.supplier.order") or order.name
            order.ua_supplier_tracking_status = "sent"
            order.ua_last_tracking_sync_at = fields.Datetime.now()
            self.env["ua.auto.parts.supplier.order.event"].create(
                {
                    "purchase_id": order.id,
                    "status": "sent",
                    "description": "Замовлення підготовлено до передачі через API постачальника.",
                }
            )
        return True

    def action_mock_tracking_update(self):
        next_status = {
            "draft": "sent",
            "sent": "confirmed",
            "confirmed": "packed",
            "packed": "in_transit",
            "in_transit": "arrived",
            "arrived": "received",
            "received": "received",
            "cancelled": "cancelled",
        }
        for order in self:
            order.ua_supplier_tracking_status = next_status.get(order.ua_supplier_tracking_status, "confirmed")
            order.ua_last_tracking_sync_at = fields.Datetime.now()
            self.env["ua.auto.parts.supplier.order.event"].create(
                {
                    "purchase_id": order.id,
                    "status": order.ua_supplier_tracking_status,
                    "description": "Статус доставки оновлено з демо-API постачальника.",
                }
            )
        return True


class UaAutoPartsSupplierOrderEvent(models.Model):
    _name = "ua.auto.parts.supplier.order.event"
    _description = "Подія трекінгу замовлення постачальника автозапчастин"
    _order = "event_at desc, id desc"

    purchase_id = fields.Many2one("purchase.order", required=True, ondelete="cascade", index=True)
    event_at = fields.Datetime(string="Час події", default=fields.Datetime.now, required=True)
    status = fields.Selection(
        [
            ("sent", "Надіслано"),
            ("confirmed", "Підтверджено"),
            ("packed", "Укомплектовано"),
            ("in_transit", "В дорозі"),
            ("arrived", "Прибуло"),
            ("received", "Отримано"),
            ("cancelled", "Скасовано"),
        ],
        required=True,
    )
    location = fields.Char(string="Локація")
    description = fields.Text(string="Опис")
    company_id = fields.Many2one(related="purchase_id.company_id", store=True)
