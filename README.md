# Should I go to Johor now?

A web app that helps people in Singapore decide when to cross into Johor via
Woodlands Checkpoint, using two weeks of recorded government open data.

## Data recorder

`.github/workflows/record.yml` runs `recorder/record.py` every 15 minutes and
saves results to the `data` branch:

- Woodlands Causeway traffic camera snapshots (data.gov.sg, no key needed)
- Live bus arrivals and crowding at Woodlands Checkpoint, and BKE travel times
  (LTA DataMall; recorded once a repository secret named `LTA_ACCOUNT_KEY` is added)
