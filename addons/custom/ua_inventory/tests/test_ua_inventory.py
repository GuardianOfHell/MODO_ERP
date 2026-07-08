from odoo.tests.common import TransactionCase


class TestUaInventory(TransactionCase):
    def test_product_uk_tzed_field(self):
        product = self.env["product.template"].create(
            {
                "name": "Test storable product",
                "type": "consu",
                "is_storable": True,
                "ua_uktzed_code": "1234567890",
            }
        )
        self.assertEqual(product.ua_uktzed_code, "1234567890")

    def test_stock_balance_report_model_is_queryable(self):
        self.env["ua.stock.inventory.report"].search([], limit=1)

