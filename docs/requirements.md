# Product requirements — E-Ballot MVP

## Personas
- Voter: sees eligible elections, reads approved candidate information, casts one ballot per election, and views a blinded participation receipt.
- Candidate: manages their public profile and manifesto when editing is permitted; cannot view voter registries or individual ballot records.
- Administrator: creates elections, updates election lifecycle status, reviews voter/candidate records, and publishes results after closure.

## Voting flow
1. Voter signs in.
2. Voter opens an available election and reviews approved candidates.
3. Voter selects one candidate and submits the ballot.
4. The system stores the ballot without a voter identifier and stores a participation receipt without the candidate identifier.
5. The receipt shows election, submission reference, and timestamp, but never the selected candidate.

## Boundaries
- Demo accounts and sample election content are not real electoral records.
- Demo registration creates an application account only; it does not verify civic eligibility.
- This MVP is not approved for real-world election operations.
