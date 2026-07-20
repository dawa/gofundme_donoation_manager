"""Tests for the GFM Donations Management System."""

import unittest
from donation_manager import DonationSystem, process_line


def build_system(commands: str) -> DonationSystem:
    """Helper: build a DonationSystem from a multiline command string."""
    system = DonationSystem()
    for line in commands.strip().splitlines():
        process_line(system, line)
    return system


class TestAddDonorAndFundraiser(unittest.TestCase):

    def test_add_donor_appears_in_summary(self):
        system = build_system("Add Donor Greg $1000")
        self.assertIn("Greg", system.summary())

    def test_add_fundraiser_appears_in_summary(self):
        system = build_system("Add Fundraiser SaveTheDogs")
        self.assertIn("SaveTheDogs", system.summary())

    def test_donor_with_no_donations_shows_zero(self):
        system = build_system("Add Donor Greg $1000")
        self.assertIn("Greg: Total: $0 Average: $0", system.summary())

    def test_fundraiser_with_no_donations_shows_zero(self):
        system = build_system("Add Fundraiser SaveTheDogs")
        self.assertIn("SaveTheDogs: Total: $0 Pending: $0", system.summary())


class TestDonations(unittest.TestCase):

    def test_basic_pending_donation(self):
        system = build_system("""
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
Donate Greg SaveTheDogs $100
""")
        self.assertIn("Greg: Total: $100 Average: $100", system.summary())
        self.assertIn("SaveTheDogs: Total: $0 Pending: $100", system.summary())

    def test_captured_donation(self):
        system = build_system("""
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
Donate Greg SaveTheDogs $100 Captured
""")
        self.assertIn("SaveTheDogs: Total: $100 Pending: $0", system.summary())

    def test_status_update_does_not_create_duplicate(self):
        system = build_system("""
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
Donate Greg SaveTheDogs $100
Donate Greg SaveTheDogs $100 Captured
""")
        # Still only one donation of $100
        self.assertIn("Greg: Total: $100 Average: $100", system.summary())
        self.assertIn("SaveTheDogs: Total: $100 Pending: $0", system.summary())

    def test_same_donor_same_fundraiser_different_amounts_are_separate(self):
        system = build_system("""
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
Donate Greg SaveTheDogs $100
Donate Greg SaveTheDogs $200
""")
        self.assertIn("Greg: Total: $300 Average: $150", system.summary())

    def test_multiple_fundraisers(self):
        system = build_system("""
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
Add Fundraiser HelpTheKids
Donate Greg SaveTheDogs $100
Donate Greg HelpTheKids $200
""")
        self.assertIn("Greg: Total: $300 Average: $150", system.summary())


class TestDonationLimit(unittest.TestCase):

    def test_donation_exactly_at_limit_is_accepted(self):
        system = build_system("""
Add Donor Greg $100
Add Fundraiser SaveTheDogs
Donate Greg SaveTheDogs $100
""")
        self.assertIn("Greg: Total: $100", system.summary())

    def test_donation_over_limit_is_silently_ignored(self):
        system = build_system("""
Add Donor Janine $100
Add Fundraiser HelpTheKids
Donate Janine HelpTheKids $5000
""")
        self.assertIn("Janine: Total: $0", system.summary())
        self.assertIn("HelpTheKids: Total: $0 Pending: $0", system.summary())

    def test_cumulative_donations_respect_limit(self):
        system = build_system("""
Add Donor Greg $150
Add Fundraiser SaveTheDogs
Add Fundraiser HelpTheKids
Donate Greg SaveTheDogs $100
Donate Greg HelpTheKids $100
""")
        # Second donation would push total to $200 > $150 limit
        self.assertIn("Greg: Total: $100 Average: $100", system.summary())

    def test_status_update_does_not_recheck_limit(self):
        """Updating status of an existing donation should not be re-evaluated against the limit."""
        system = build_system("""
Add Donor Greg $100
Add Fundraiser SaveTheDogs
Donate Greg SaveTheDogs $100
Donate Greg SaveTheDogs $100 Captured
""")
        # Status updated to Captured — total unchanged
        self.assertIn("Greg: Total: $100", system.summary())
        self.assertIn("SaveTheDogs: Total: $100 Pending: $0", system.summary())


class TestSummaryFormat(unittest.TestCase):

    def test_full_sample_output(self):
        system = build_system("""
Add Donor Janine $100
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
Add Fundraiser HelpTheKids
Donate Greg SaveTheDogs $100
Donate Greg HelpTheKids $200
Donate Greg HelpTheKids $200 Captured
Donate Janine SaveTheDogs $50 Captured
Donate Janine HelpTheKids $5000
""")
        expected = (
            "Donors:\n"
            "Greg: Total: $300 Average: $150\n"
            "Janine: Total: $50 Average: $50\n"
            "Fundraisers:\n"
            "HelpTheKids: Total: $200 Pending: $0\n"
            "SaveTheDogs: Total: $50 Pending: $100"
        )
        self.assertEqual(system.summary(), expected)

    def test_donors_sorted_alphabetically(self):
        system = build_system("""
Add Donor Zara $100
Add Donor Alice $100
Add Donor Mike $100
""")
        summary = system.summary()
        zara_pos  = summary.index("Zara")
        alice_pos = summary.index("Alice")
        mike_pos  = summary.index("Mike")
        self.assertLess(alice_pos, mike_pos)
        self.assertLess(mike_pos, zara_pos)

    def test_fundraisers_sorted_alphabetically(self):
        system = build_system("""
Add Fundraiser Zebra
Add Fundraiser Apple
Add Fundraiser Mango
""")
        summary = system.summary()
        zebra_pos = summary.index("Zebra")
        apple_pos = summary.index("Apple")
        mango_pos = summary.index("Mango")
        self.assertLess(apple_pos, mango_pos)
        self.assertLess(mango_pos, zebra_pos)

    def test_donors_section_before_fundraisers_section(self):
        system = build_system("""
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
""")
        summary = system.summary()
        self.assertLess(summary.index("Donors:"), summary.index("Fundraisers:"))


class TestEdgeCases(unittest.TestCase):

    def test_empty_input(self):
        system = DonationSystem()
        self.assertEqual(system.summary(), "Donors:\nFundraisers:")

    def test_donate_unknown_donor_ignored(self):
        system = build_system("""
Add Fundraiser SaveTheDogs
Donate Ghost SaveTheDogs $100
""")
        self.assertIn("SaveTheDogs: Total: $0 Pending: $0", system.summary())

    def test_donate_unknown_fundraiser_ignored(self):
        system = build_system("""
Add Donor Greg $1000
Donate Greg GhostFund $100
""")
        self.assertIn("Greg: Total: $0 Average: $0", system.summary())

    def test_blank_lines_ignored(self):
        system = build_system("""
Add Donor Greg $1000

Add Fundraiser SaveTheDogs

Donate Greg SaveTheDogs $100
""")
        self.assertIn("Greg: Total: $100", system.summary())


if __name__ == "__main__":
    unittest.main(verbosity=2)
