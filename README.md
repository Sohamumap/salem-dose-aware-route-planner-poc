# Dose-aware inspection route planner

**An independent proof of concept for Salem Robotics, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Salem Robotics. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Salem Robotics builds software that turns robots into inspection workers for hazardous sites such as nuclear plants.

## The problem I think you face

In a radiation area the shortest route is often the worst one. A robot doing rounds picks up dose on every passage and at every inspection point, and its electronics and cameras have a lifetime dose limit, just as human workers have an ALARA budget. Planning rounds by distance burns that budget on high-dose shortcuts, and operators can't see before a mission whether it fits.

## What this proof of concept does

- Models the site as a graph of waypoints, with a travel time and dose rate per passage and a dwell time and dose rate per inspection point.
- Uses Dijkstra with dose as the cost to find the lowest-dose leg between any two points.
- Orders the inspection points greedily by dose and improves the order with 2-opt.
- Reports the full waypoint path, total dose, time and margin against the mission dose budget before the robot moves.

## How it works

```mermaid
flowchart TD
    F[Facility graph: passages with time + dose rate] --> D[Dijkstra with dose as cost between all key points]
    P[Inspection points: dwell + local dose rate] --> D
    D --> G[Greedy order: next lowest-dose point]
    G --> O[2-opt: swap segments while dose drops]
    O --> T[Total dose, time, waypoint path]
    T --> B{Dose within mission budget?}
    B -->|yes| GO[Send mission to robot]
    B -->|no| RP[Drop or split inspection points, replan]
```

## Architecture

```mermaid
flowchart LR
    MAP[(Site map + dose survey)] --> PL[planner.plan]
    REQ[Inspection request] --> PL
    PL --> MIS[Mission plan]
    MIS --> ROB[Robot navigation]
    ROB --> DOS[On-board dosimeter]
    DOS -->|update rates| MAP
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (3 passed)
```

## Demo output

```text
Inspection order: dock -> valve_gallery -> hx_bay -> tank_vault -> pump_room -> dock
Waypoints:        dock -> corridor_A -> valve_gallery -> hx_bay -> corridor_B -> tank_vault -> corridor_B -> corridor_A -> pump_room -> corridor_A -> dock
Dose 0.406 mSv of 0.5 budget, 25.2 min, within budget: True

Note: the direct hx_bay -> tank_vault passage (4.0 mSv/h) is avoided in favour of corridor_B.
```

## What's in the repo

| File | What it does |
|---|---|
| `planner.py` | Dose-weighted Dijkstra, ordering, 2-opt and budget check |
| `data/facility.json` | A mock plant area with five rooms and dose rates |
| `demo.py` | Plans a round of four inspection points |
| `tests/` | Tests for low-dose paths, full coverage and budget checks |

## What I inferred, and the limits

I inferred this from Salem Robotics' public description of inspection robots for hazardous sites. The plant layout and dose rates are invented, and a real planner would also weigh time, battery and shielding, which this POC leaves out.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
