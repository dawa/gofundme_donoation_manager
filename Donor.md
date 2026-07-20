# GFM Code Submission

You are designing a command-line implementation of a Donations Management System.
We want donors to be able to specify a donation limit and make donations of specified amounts to individual
fundraisers.

To support this our command-line interface will need to accept input
from STDIN. The command-line tool will need to accept 3 different commands, one to add a
fundraiser, one to add a donor with a donation limit, and one to create/update a donation (examples below).

The following commands will set up a donor named Greg with a $1000 donation limit,
a fundraiser named SaveTheDogs, a donation of $100 from Greg to SaveTheDogs,
then update the status of the donation to `Captured`. 

``` text
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
Donate Greg SaveTheDogs $100
Donate Greg SaveTheDogs $100 Captured
```

Any `Donate` command that would cause a breach of the donor's specified donation
limit should be silently ignored.

Store a status for each Donation, either `Pending` or `Captured`. If a status is not given for a `Donate` command,
assume a status of `Pending`. If a `Donate` command is given for a specific (Fundraiser, Donor, Amount)
combination, the status should be updated instead of creating a new donation.

After the entire input is consumed by the tool (EOF is reached)
it should print a summary and exit with a successful exit code.
There should be separate sections for Donors and
Fundraisers, and the Donors and Fundraisers should be printed in alphabetical order.
The Donor summary should consist of each Donor's total donations and
each Donor's average donation size, ignoring status.
The Fundraiser summary should consist of each Fundraiser's total donations in the
`Captured` state, with a separate figure for `Pending` donations.

The following input:

``` text
Add Donor Janine $100
Add Donor Greg $1000
Add Fundraiser SaveTheDogs
Add Fundraiser HelpTheKids
Donate Greg SaveTheDogs $100
Donate Greg HelpTheKids $200
Donate Greg HelpTheKids $200 Captured
Donate Janine SaveTheDogs $50 Captured
Donate Janine HelpTheKids $5000
```

Should result in exactly the following output:

``` text
Donors:
Greg: Total: $300 Average: $150
Janine: Total: $50 Average: $50

Fundraisers:
HelpTheKids: Total: $200 Pending: $0
SaveTheDogs: Total: $50 Pending: $100
```

# Requirements

This problem is designed to be possible to do with the standard libraries of
most languages; please do not use external libraries or tools. The only exceptions to
these guidelines are test libraries and build tools.

Your submission should include:
- The full source for the implementation of your solution to the above problem.
- Tests that verify that your solution works correctly
- After an evaluator follows your instructions, they should be able to run your application with the sample output e.g.

  ```shell
  cat input.txt | ./gfm-donation-manager
  ```
  
  **Note: While we appreciate leveraging version control systems, do not
  host your submission on a publicly-accessible repository.**
  
# Evaluation Criteria

We will evaluate your submission in the following areas:

1. Correctness:
   Does your solution produce the intended output given the sample input?
2. Domain Modeling:
   Is your code structured in a way that related data and/or behavior is
   organized together? Note: this does not necessarily mean that your submission
   must be implemented in an object-oriented style.
3. Best practices:
   Does your submission adhere to the practices and idioms of
   your chosen language? Are variables, functions, etc well named to clarify
   intent? Is your submission free of obvious errors, clean of commented-out or
   unreachable code, simple?