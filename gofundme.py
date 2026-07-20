# Create a class for donors
import dataclasses
import sys
from enum import Enum

class GOFundMe(Enum):
    ADD = 0
    DONOR = 1
    FUNDRAISER = 2
    DONATE = 3

MODFIER_MAP = {
    "Add": GOFundMe.ADD,
    "Donate": GOFundMe.DONATE,
}

class Donor:
    def __init__(self, name: str, amount: float):
        self.name = name
        self.donoations = []

    def __str__(self):
        total = sum(self.donoations)
        average = total / len(self.donoations) if self.donoations else 0
        return f"{self.name}: Total: {total:.2f} Average: ${average:.2f}"

#create a class for the fundraiser
class Fundraiser:
    def __init__(self,name: str, amount: float, status = None):
        self.name = name
        self.total = amount if not status else 0.0
        self.pending = amount if status else 0.0

    def __str__(self):
        return f"{self.name}: Total: ${self.total:.2f} Pending: ${self.pending:.2f}"
        

def read_input():
    # read the stdin and create the donors and fundraiser
    # 
    donors = {}
    fundraiser = {}
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        if parts[0] == "Add" and parts[0] in MODFIER_MAP:
            class_type = parts[1]
            if class_type == "Fundraiser":
                name = parts[2]
                fundraiser[name] = Fundraiser(name, 0.0)
            elif class_type == "Donor":
                #print(f"Processing donor: {parts[1]}")
                name = parts[2]
                amount = float(parts[3][1:])
                if name not in donors:
                    donors[name] = Donor(name, amount)
                else:
                    donors[name].donoations.append(amount)
        elif parts[0] == "Donate" and parts[0] in MODFIER_MAP:
            donor_name = parts[1]
            fundraiser_name = parts[2]
            amount = float(parts[3][1:])
            status = parts[4] if len(parts) > 4 else None
            # print(f"Processing donation: Donor: {donor_name}, Fundraiser: {fundraiser_name}, Amount: ${amount:.2f}, Status: {status}")
            if donor_name in donors and fundraiser_name in fundraiser:
                donors[donor_name].donoations.append(amount)
                if status:
                    fundraiser[fundraiser_name].pending += amount
                else:
                    fundraiser[fundraiser_name].total += amount
            else:                
                print(f"Error: Donor {donor_name} or Fundraiser {fundraiser_name} not found.") 
                raise ValueError(f"Donor {donor_name} or Fundraiser {fundraiser_name} not found.")

    return donors, fundraiser

def main():
    donors, fundraiser = read_input()
    print("Donors:")
    for donor in sorted(donors.values(), key=lambda d: d.name):
        print(donor)
    print("\nFundraisers:")
    for fundraiser in sorted(fundraiser.values(), key=lambda f: f.name):
        print(fundraiser)

if __name__ == "__main__":
    main()