#!/usr/bin/env python3
"""
GFM Donations Management System
Reads commands from STDIN, prints a summary on EOF.
"""

from __future__ import annotations
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional


# ── Domain model ──────────────────────────────────────────────────────────────

@dataclass
class Donor:
    name: str
    limit: int
    donations: list["Donation"] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(d.amount for d in self.donations)

    @property
    def average(self) -> int:
        if not self.donations:
            return 0
        return self.total // len(self.donations)

    def remaining_limit(self) -> int:
        return self.limit - self.total

    def __repr__(self) -> str:
        return f"{self.name}: Total: ${self.total} Average: ${self.average}"


@dataclass
class Fundraiser:
    name: str
    donations: list["Donation"] = field(default_factory=list)

    @property
    def captured_total(self) -> int:
        return sum(d.amount for d in self.donations if d.status == "Captured")

    @property
    def pending_total(self) -> int:
        return sum(d.amount for d in self.donations if d.status == "Pending")

    def __repr__(self) -> str:
        return (
            f"{self.name}: Total: ${self.captured_total} Pending: ${self.pending_total}"
        )


@dataclass
class Donation:
    donor: Donor
    fundraiser: Fundraiser
    amount: int
    status: str = "Pending"  # "Pending" | "Captured"


# ── Registry ──────────────────────────────────────────────────────────────────

class DonationSystem:
    def __init__(self):
        self._donors:     dict[str, Donor]      = {}
        self._fundraisers: dict[str, Fundraiser] = {}
        # Key: (donor_name, fundraiser_name, amount) → Donation
        self._donation_index: dict[tuple, Donation] = {}

    def add_donor(self, name: str, limit: int) -> None:
        self._donors[name] = Donor(name=name, limit=limit)

    def add_fundraiser(self, name: str) -> None:
        self._fundraisers[name] = Fundraiser(name=name)

    def donate(self, donor_name: str, fundraiser_name: str,
               amount: int, status: str = "Pending") -> None:
        donor      = self._donors.get(donor_name)
        fundraiser = self._fundraisers.get(fundraiser_name)
        if donor is None or fundraiser is None:
            return  # silently ignore unknown parties

        key = (donor_name, fundraiser_name, amount)

        if key in self._donation_index:
            # Update existing donation status only
            self._donation_index[key].status = status
            return

        # Check limit before creating a new donation
        if amount > donor.remaining_limit():
            return  # silently ignore over-limit donations

        donation = Donation(donor=donor, fundraiser=fundraiser,
                            amount=amount, status=status)
        donor.donations.append(donation)
        fundraiser.donations.append(donation)
        self._donation_index[key] = donation

    def summary(self) -> str:
        lines = ["Donors:"]
        for donor in sorted(self._donors.values(), key=lambda d: d.name):
            lines.append(str(donor))

        lines.append("Fundraisers:")
        for fr in sorted(self._fundraisers.values(), key=lambda f: f.name):
            lines.append(str(fr))

        return "\n".join(lines)


# ── Command parser ─────────────────────────────────────────────────────────────

def parse_amount(s: str) -> int:
    """Parse '$100' → 100."""
    return int(s.lstrip("$"))


def process_line(system: DonationSystem, line: str) -> None:
    parts = line.strip().split()
    if not parts:
        return

    command = parts[0]

    if command == "Add" and len(parts) >= 3:
        entity = parts[1]
        if entity == "Donor" and len(parts) == 4:
            system.add_donor(name=parts[2], limit=parse_amount(parts[3]))
        elif entity == "Fundraiser" and len(parts) == 3:
            system.add_fundraiser(name=parts[2])

    elif command == "Donate" and len(parts) in (4, 5):
        donor_name     = parts[1]
        fundraiser_name = parts[2]
        amount         = parse_amount(parts[3])
        status         = parts[4] if len(parts) == 5 else "Pending"
        system.donate(donor_name, fundraiser_name, amount, status)


def main() -> None:
    system = DonationSystem()
    for line in sys.stdin:
        process_line(system, line)
    print(system.summary())


if __name__ == "__main__":
    main()
