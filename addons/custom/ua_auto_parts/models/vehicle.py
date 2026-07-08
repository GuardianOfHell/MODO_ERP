from odoo import api, fields, models


class UaAutoPartsVehicle(models.Model):
    _name = "ua.auto.parts.vehicle"
    _description = "Автомобіль клієнта / VIN"
    _order = "make, model, year, vin"
    _rec_name = "display_name"

    display_name = fields.Char(string="Назва", compute="_compute_display_name", store=True)
    vin = fields.Char(string="VIN-код", required=True, index=True)
    customer_id = fields.Many2one("res.partner", string="Власник / клієнт", ondelete="set null")
    make = fields.Char(string="Марка", required=True, index=True)
    model = fields.Char(string="Модель", required=True, index=True)
    generation = fields.Char(string="Покоління / кузов")
    year = fields.Integer(string="Рік випуску", index=True)
    engine_code = fields.Char(string="Код двигуна")
    engine_volume = fields.Float(string="Обʼєм двигуна, л")
    fuel_type = fields.Selection(
        [
            ("petrol", "Бензин"),
            ("diesel", "Дизель"),
            ("hybrid", "Гібрид"),
            ("electric", "Електро"),
            ("gas", "Газ"),
        ],
        string="Паливо",
    )
    transmission = fields.Char(string="Коробка передач")
    note = fields.Text(string="Примітка")
    compatibility_ids = fields.One2many(
        "ua.auto.parts.product.compatibility",
        "vehicle_id",
        string="Підібрані деталі",
    )
    compatible_product_ids = fields.Many2many(
        "product.template",
        string="Сумісні товари",
        compute="_compute_compatible_product_ids",
    )
    compatible_product_count = fields.Integer(
        string="К-сть сумісних товарів",
        compute="_compute_compatible_product_ids",
    )

    _sql_constraints = [
        ("vin_unique", "unique(vin)", "VIN-код має бути унікальним."),
    ]

    @api.depends("vin", "make", "model", "year", "engine_code")
    def _compute_display_name(self):
        for vehicle in self:
            parts = [
                vehicle.vin,
                f"{vehicle.make or ''} {vehicle.model or ''}".strip(),
                str(vehicle.year or ""),
                vehicle.engine_code or "",
            ]
            vehicle.display_name = " / ".join(part for part in parts if part)

    def _compute_compatible_product_ids(self):
        for vehicle in self:
            products = vehicle.compatibility_ids.mapped("product_tmpl_id")
            vehicle.compatible_product_ids = products
            vehicle.compatible_product_count = len(products)


class UaAutoPartsProductCompatibility(models.Model):
    _name = "ua.auto.parts.product.compatibility"
    _description = "Сумісність деталі з авто / VIN"
    _order = "make, model, year_from, engine_code"
    _rec_name = "display_name"

    display_name = fields.Char(string="Назва", compute="_compute_display_name", store=True)
    product_tmpl_id = fields.Many2one(
        "product.template",
        string="Товар",
        required=True,
        ondelete="cascade",
        index=True,
    )
    vehicle_id = fields.Many2one(
        "ua.auto.parts.vehicle",
        string="Конкретне авто / VIN",
        ondelete="set null",
        index=True,
    )
    make = fields.Char(string="Марка", required=True, index=True)
    model = fields.Char(string="Модель", required=True, index=True)
    generation = fields.Char(string="Покоління / кузов")
    year_from = fields.Integer(string="Рік від")
    year_to = fields.Integer(string="Рік до")
    engine_code = fields.Char(string="Код двигуна")
    engine_volume = fields.Float(string="Обʼєм двигуна, л")
    fuel_type = fields.Selection(
        [
            ("petrol", "Бензин"),
            ("diesel", "Дизель"),
            ("hybrid", "Гібрид"),
            ("electric", "Електро"),
            ("gas", "Газ"),
        ],
        string="Паливо",
    )
    body_type = fields.Char(string="Кузов")
    vin_pattern = fields.Char(
        string="VIN-маска / WMI",
        help="Наприклад, перші символи VIN або шаблон з каталогу постачальника.",
    )
    fitment_note = fields.Char(string="Примітка по сумісності")
    source = fields.Selection(
        [
            ("manual", "Вручну"),
            ("supplier_api", "API постачальника / 1С"),
            ("catalog", "Каталог TecDoc / аналог"),
        ],
        string="Джерело",
        default="manual",
    )
    active = fields.Boolean(string="Активно", default=True)
    company_id = fields.Many2one("res.company", string="Компанія", default=lambda self: self.env.company)

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        for line in self.filtered("vehicle_id"):
            vehicle = line.vehicle_id
            line.make = vehicle.make
            line.model = vehicle.model
            line.generation = vehicle.generation
            line.year_from = vehicle.year
            line.year_to = vehicle.year
            line.engine_code = vehicle.engine_code
            line.engine_volume = vehicle.engine_volume
            line.fuel_type = vehicle.fuel_type
            line.vin_pattern = vehicle.vin[:8] if vehicle.vin else False

    @api.depends("product_tmpl_id", "make", "model", "year_from", "year_to", "engine_code", "vin_pattern")
    def _compute_display_name(self):
        for line in self:
            years = ""
            if line.year_from and line.year_to:
                years = f"{line.year_from}-{line.year_to}"
            elif line.year_from:
                years = f"від {line.year_from}"
            parts = [
                line.product_tmpl_id.display_name,
                f"{line.make or ''} {line.model or ''}".strip(),
                years,
                line.engine_code or "",
                line.vin_pattern or "",
            ]
            line.display_name = " / ".join(part for part in parts if part)
