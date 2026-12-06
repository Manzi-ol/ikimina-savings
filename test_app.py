import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

class SavingsTests(AppCase):
    def test_member_page_shows_savings_and_limit(self):
        r = self.c.get("/members/1")
        self.assertIn(b"80,000.00", r.data)
        self.assertIn(b"240,000.00", r.data)

    def test_contribution_increases_savings(self):
        self.c.post("/contribute", data={"member_id": "1", "amount": "20000"})
        self.assertIn(b"100,000.00", self.c.get("/members/1").data)

    def test_loan_cannot_exceed_limit(self):
        self.c.post("/loans/request", data={"member_id": "1", "amount": "999999"})
        self.assertIn(b"at most 240,000.00", self.c.get("/members/1").data)

    def test_loan_approval_and_repayment(self):
        self.c.post("/loans/request", data={"member_id": "1", "amount": "50000"})
        self.c.post("/loans/2/approve")
        self.c.post("/loans/2/repay", data={"amount": "50000"})
        self.assertIn(b"repaid", self.c.get("/members/1").data)

    def test_repayment_above_balance_rejected(self):
        self.c.post("/loans/1/repay", data={"amount": "999999"})
        self.assertIn(b"within the outstanding", self.c.get("/members/2").data)
