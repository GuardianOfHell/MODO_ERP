from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestUaDocument(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.category = cls.env["ua.document.category"].create(
            {"name": "Test category", "code": "test"}
        )

    def test_sequence_and_submit(self):
        document = self.env["ua.document"].create(
            {"name": "Test document", "category_id": self.category.id}
        )
        self.assertNotEqual(document.number, "New")
        document.action_submit()
        self.assertEqual(document.state, "review")

    def test_invalid_approve_transition(self):
        document = self.env["ua.document"].create(
            {"name": "Draft document", "category_id": self.category.id}
        )
        with self.assertRaises(UserError):
            document.action_approve()

