# GFM Donations Management System

## Running the application

```shell
cat input.txt | python donation_manager.py
```

Or make the script executable:
```shell
chmod +x donation_manager.py
cat input.txt | ./donation_manager.py
```

## Running tests

```shell
python -m pytest test_donation_manager.py -v
# or
python -m unittest test_donation_manager -v
```

## Commands

| Command | Example | Description |
|---|---|---|
| `Add Donor <name> $<limit>` | `Add Donor Greg $1000` | Register a donor with a total donation limit |
| `Add Fundraiser <name>` | `Add Fundraiser SaveTheDogs` | Register a fundraiser |
| `Donate <donor> <fundraiser> $<amount> [status]` | `Donate Greg SaveTheDogs $100 Captured` | Create or update a donation (default status: Pending) |

## Rules

- Donations exceeding the donor's cumulative limit are silently ignored
- A `Donate` command with the same (donor, fundraiser, amount) updates the status instead of creating a new donation
- Summary prints donors and fundraisers in alphabetical order
- Donor summary shows total and average donation amounts (all statuses)
- Fundraiser summary shows Captured total and Pending total separately
