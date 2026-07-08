from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestUaCoreBase(TransactionCase):
    def test_partner_accepts_valid_edrpou(self):
        partner = self.env["res.partner"].create(
            {"name": "Valid company", "ua_edrpou": "12345678"}
        )
        self.assertEqual(partner.ua_edrpou, "12345678")

    def test_partner_rejects_invalid_edrpou(self):
        with self.assertRaises(ValidationError):
            self.env["res.partner"].create(
                {"name": "Invalid company", "ua_edrpou": "ABC"}
            )

