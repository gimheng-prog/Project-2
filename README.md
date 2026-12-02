# Should I go to Johor now?

A web app that helps people in Singapore decide when to cross into Johor via
Woodlands Checkpoint, using two weeks of recorded government open data.

## Data recorder

`.github/workflows/record.yml` runs `recorder/record.py` every 15 minutes and
saves results to the `data` branch:

- Woodlands Causeway traffic camera snapshots (data.gov.sg, no key needed)
- Live bus arrivals and crowding at Woodlands Checkpoint, and BKE travel times
  (LTA DataMall; recorded once a repository secret named `LTA_ACCOUNT_KEY` is added)

## App

Live at https://gimheng-prog.github.io/Project-2/ (published by `.github/workflows/pages.yml` on every change to `app/` on main).

`app/index.html` is a single phone-friendly page with no build step. To try it locally:

```
cd app && python3 -m http.server 8000
```

Then open http://localhost:8000. The busy-hours pattern is example data until the
recorder has collected about two weeks of history.
