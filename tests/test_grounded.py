import unittest
from main import check_answer


POLICY = (
    "Customers may return unused items within 30 days of delivery. "
    "Refunds are issued to the original payment method within 5 business days "
    "after the return is received. Sale items are final and cannot be returned."
)


class GroundedCheckerTests(unittest.TestCase):
    def test_supported_claim(self):
        result = check_answer(
            POLICY,
            "Unused items can be returned within 30 days of delivery."
        )[0]
        self.assertEqual(result.verdict, "supported")

    def test_unsupported_claim(self):
        result = check_answer(
            POLICY,
            "Customers can return used items within 90 days."
        )[0]
        self.assertEqual(result.verdict, "unsupported")

    def test_partially_supported_claim(self):
        result = check_answer(
            POLICY,
            "Unused items can be returned within 30 days and shipping is free."
        )[0]
        self.assertEqual(result.verdict, "partially_supported")


if __name__ == "__main__":
    unittest.main()