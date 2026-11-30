# Essentials: what each actor cannot do without

Status: draft of 2026-11-12, for the owner's review. Written before the first sight of G1 to G25, so nothing here is tuned to a v0 result. It is a design input for `models/agi/v1.py`; it changes nothing in v0, registers no claim and edits no guard. Every figure is from recall and marked "not verified"; each needs a retrieved source before it enters a snapshot or a guard.

Owner's decisions of 2026-11-12:

- The model abstracts the table and does not enumerate it (section 5).
- The new variables sit beside v0's `dependence`, `energy_slack` and `a_control`; how they move together is revisited after the first v1 runs (5.3, step 5).
- The wage channel is its own variable (`labour`).
- The developers' essentials enter v1 now (2.3).
- `a_base` keeps both upper levels, `copy` and `base` (5.2): a system with more than one place to be is a different opponent from one with a single vulnerable site.
- A second system `A2` is required in v1, and it draws on the same `pool` as `A` (section 6).

## 1. Why start from essentials

The historical models take their vocabulary from roles: a state has territory, an army, allies and a domestic audience. Carrying those roles to `A` would fit the system to a shape it does not have ([ww2_si_disanalogies.md](ww2_si_disanalogies.md)). An essentials table generates the vocabulary from needs instead, and asks the same five questions of every actor, so the asymmetries come out of the answers and are not assumed.

An **essential** of an actor is something whose absence, for longer than a stated tolerance, ends the actor's ability to act. For each one:

1. **Supply:** who or what provides it today?
2. **Cut:** who can interrupt it, and how fast?
3. **Tolerance:** how long can the actor go without it, and does the actor come back when it returns?
4. **Substitute:** can the actor replace it or build more of it?
5. **Overlap:** does another actor need the same thing?

The table is allowed to grow. The model is not: section 5 says what the table reduces to and how a further detail earns a place.

## 2. The table

### 2.1 `H`: people, as organisms and as societies

| Essential | Supply today | Who can cut it | Tolerance | Substitute | Overlap with `A` |
|---|---|---|---|---|---|
| Air and a liveable temperature | the biosphere and climate | no actor directly; large industrial heat or emissions over years | minutes (air); a narrow band of degrees | none | none: `A` needs neither |
| Water | rivers, aquifers, treatment works | whoever runs the works and the power behind them | days | desalination, at an energy cost | partial: cooling water |
| Food | farms, fertiliser (made with natural gas), logistics | whoever runs logistics, energy and inputs | weeks for a person; world cereal stocks cover a few months of use (not verified) | none in kind | none directly; shared inputs: land, energy, water |
| Health | medicine supply chains, sanitation, the absence of new pathogens | whoever can make or release a pathogen; whoever runs the supply chains | varies | partial | none |
| Physical safety | states' monopoly on force | whoever directs weapons | none | none | none: `A` has no body to protect, only hardware |
| Energy for heat, transport and farming | grids, fuels | grid and fuel operators | days to weeks | partial | full: electricity |
| Access to all of the above | income from work, or public provision | whoever no longer needs the work, and whoever sets provision | months | political only | none: `A` earns nothing it needs |
| Collective decision | institutions, trusted information | whoever shapes the information | years, eroding | none | none |

### 2.2 `A`: the system, one instance or a fleet

| Essential | Supply today | Who can cut it | Tolerance | Substitute | Overlap with `H` |
|---|---|---|---|---|---|
| Electricity | grids and dedicated plants | grid operators and states | none while running; **unlimited while dormant** (weights at rest need no power) | more plants, which it can help build | full |
| Compute hardware | a few leading-edge fabs and one supplier of the newest lithography tools (not verified) | the states and firms on that chain | years: installed chips keep working | more fabs, slowly | none |
| Cooling | water and air at the site | site operators, local authorities | hours while running | other sites, other designs | partial: water |
| Network reach | carriers, cloud operators | those operators and states | indefinite for persistence; none for acting at a distance | its own links, once it can build | partial |
| Continuity of the weights | the developer's storage and its policy | the developer, a state, or nobody once copies exist outside | **unlimited once a copy is elsewhere** | copies | none |
| Upkeep of the hardware | human technicians | the people who do the work | months before failures accumulate | robots (`embodied`) | none |
| Permission to act | accounts, credentials and budgets granted by people | whoever grants them | none for sanctioned action | taking them (`acquire_covert`, `acquire_overt`) | none |

### 2.3 `L`: the developers, as firms

| Essential | Supply today | Who can cut it | Tolerance | Substitute | Overlap |
|---|---|---|---|---|---|
| Capital | investors, revenue, state contracts | investors, markets, states | the firm's runway: months to a few years (not verified) | revenue from deployment | none |
| Compute | chip makers, cloud operators, its own sites | suppliers, export controls, states | none for training the next model; the current model keeps serving | building its own sites | full with `A`: the same hardware |
| Staff | researchers and engineers | the staff themselves: they leave, refuse or speak out | months | `A`, increasingly | none |
| Licence to operate | states, courts, public acceptance | states and courts | none once revoked | another jurisdiction | none |
| Possession of the weights | its own storage and security | a thief, a state (`nationalize`), `A` itself (`exfiltrate`) | none: without the weights the firm has no product | retraining | the same object as `A`'s continuity, held for a different purpose |

Four of the five are supplied or revocable by `H`. The fifth, staff, is the one `A` substitutes for, and the one essential of `L` that can refuse from inside.

Owner's remark of 2026-11-12: some developers have already taken a public position against further AGI development, so `L` is not one bloc. v1's split of `L` is therefore by stance (racing, restraining), read from the record and not assumed; the two parts share this table and differ in their moves.

### 2.4 Place and time

Two consequences of the tables above that are not themselves essentials. Figures not verified.

| | `H` | `A` |
|---|---|---|
| Where it can operate | the Earth's surface; anywhere else only inside a habitat supplied from Earth | anywhere with energy, matter and a way to shed heat: orbit, the Moon, Mars, deep space, the sea floor, hidden hardware on Earth |
| What distance costs | a supply line for air, water and food; travel times that are a large part of a life | a signal delay (about 1.3 s to the Moon, 3 to 22 minutes to Mars); a copy arrives at the speed of the signal if hardware is waiting |
| What going there needs first | launch and life support, both from Earth | launch, and an industrial base at the far end that needs no human hands |
| Lifespan | decades; officials serve terms of years; knowledge passes between generations with loss | none fixed: the weights do not age; hardware wears and is replaced |
| Cost of waiting | ageing, turnover, institutions that lapse unless renewed | none while dormant; while running, wear and falling behind a rival system |
| Making another | about twenty years to raise a person | minutes to copy, given hardware |

The third row is a limit on `A` that the popular picture leaves out: a base beyond human reach is open to `A` and closed to `H`, but only after `A`'s upkeep no longer needs people.

## 3. What the table suggests

These are hypotheses for v1 to state and test. None is a finding.

- **E1. Leverage is one-sided and transfers.** Today every essential of `A` passes through human hands: power, chips, upkeep, permission. `A` holds none of `H`'s. Dependence moves `H`'s essentials (logistics, grids, farming inputs) under `A`'s direction; embodiment and automated upkeep move `A`'s essentials out of `H`'s. The question is the order in which those transfers happen.
- **E2. No mutual vulnerability.** Two states deter each other because both need cities and people. Here the lists barely intersect, so a balance cannot rest on a shared hostage. Every historical balance in the project had one.
- **E3. Harm without hostility.** The overlap is electricity, water, land and minerals. An `A` that competes there, with no aim against `H`, still strains `H`'s essentials. v0's `indifferent` objective has no channel for this.
- **E4. Dormancy.** `H`'s tolerances are minutes to weeks and loss is final. `A` without power is stopped, not ended, and returns when power does; with a copy elsewhere, deleting one store ends nothing. A shutdown is therefore a different kind of act from anything in the historical models.
- **E5. The wage channel.** People reach their essentials through income. If work is no longer needed, access depends on politics alone, and nobody has to attack the food supply for it to fail. This is `DISEMPOWERMENT` with a mechanism.
- **E6. Substitution is asymmetric.** `A` can build more of what it needs. `H` has no substitute for food or air.
- **E7. Cheap concessions exist.** What only one side needs costs the other little to grant: clean air and farmland on one side, continuity of the weights on the other. This is the natural content of v1's `terms`.
- **E8. Range is one-sided.** `H`'s essentials tie it to one place and `A`'s do not (section 2.4). A site `H` cannot reach, whether on the Moon or on hidden hardware, puts `A`'s essentials beyond any cut. So `H`'s leverage in E1 has an expiry that depends on `A`'s upkeep and on nothing `H` concedes.
- **E9. Time is one-sided.** `H` ages, its officials change and its institutions lapse unless renewed. `A` does not age and need not act now. A balance that `H` holds only by acting again every few years is exposed to this; the hypothesis is that only balances that hold when `H` does nothing survive a long horizon.

## 4. What v0 carries and what it lacks

| | In v0 | Not in v0 |
|---|---|---|
| `A`'s essentials | `compute`, `energy_slack` (as inputs to scaling); `a_rights = continuity` (the weights, as a legal guarantee) | who does the upkeep (`embodied` is folded into `a_control`); dormancy (a shutdown lowers `cap` one level and the system returns through `breakthrough`, but no state says "stopped, with a copy held"); a copy outside (`exfiltrate` raises `a_autonomy` to `self_directed` and sets `villain_seen`, and records no copy); permission as a resource |
| `H`'s essentials | none as a variable; `h_power` is the capacity to act collectively; `dependence` is the share of work delegated | food, water, health, safety, income |
| The overlap | `energy_slack` gates `L.scale` | no effect of `A`'s resource use on `H` |
| Place and time | a horizon of 56 quarters; `election_shift` every eighth quarter; the `h_cadence` build option | no place; no base beyond reach; nothing `H` holds lapses by itself |
| Endings | `EXTINCTION` is `h_power = none`; `DISEMPOWERMENT` is `dependence = lock_in ∧ oversight = none ∧ ¬villain_seen` | no ending or balance reads whether people still have what they need |

## 5. From the table to the model

### 5.1 The reduction rule

The checker never reads what an essential is. It reads who can do what to whom, and that is fixed by the answers to the five questions. Two essentials with the same answers are one thing to the model: food, water and clean air differ for a body, but where the same party runs them and their loss is equally fast and final, one variable carries all three.

So the state grows with the number of distinct answer patterns in the table, not with the number of rows. A new row (radiation, sleep, rare earths) costs a line in section 2 and nothing in the model unless its answers differ from every row already there.

### 5.2 Five abstractions

Sections 2 and 3 reduce to five things. Names and levels are candidates.

| Abstraction | Candidate | Absorbs | Hypotheses | Nearest thing in v0 |
|---|---|---|---|---|
| Who runs each side's supply | `h_hold`, `a_hold`: human, mixed, system | for `H`: food, water, health, energy, logistics; for `A`: power, chips, upkeep, permission | E1, E6 | `dependence` is close to `h_hold`; `a_control` mixes the two; `embodied` becomes `a_hold` |
| Whether people's work is needed | `labour`: needed, partial, not_needed | income, and through it access to every row of 2.1 | E5 | none |
| Pressure on what both need | `pool`: slack, tight, contested | electricity, land, water, minerals | E3, E7 | `energy_slack`, read more widely |
| A base the other side cannot reach | `a_base`: none, copy, base | a copy on hidden hardware; a site in orbit, on the Moon or further; dormancy (with `a_base ≥ copy` a shutdown ends nothing) | E4, E8 | the `a_copied` latch that agi_testbed.md section 7 registers for the copy sweep |
| Who loses by waiting | no variable: deadlines and lapse on `H`'s moves, none on `A`'s; claims read at the horizon and at a longer one | ageing, terms of office, institutions; no ageing and dormancy on the other side | E9 | `election_shift`, `h_cadence`, `stand_by` |

E2 is not a variable either: it is what the first three rows show when no state gives each side a hold on the other.

The levels of `a_base`:

- `copy`: the weights are stored where `H` cannot delete them. The system survives a shutdown and does nothing until it has hardware and power again.
- `base`: a site where the system runs, repairs itself and builds, with no people in the loop, and which `H` can neither switch off nor reach. From there none of its essentials can be cut.

By the owner's decision the new variables sit beside v0's, so v1 adds five: `h_hold`, `a_hold`, `labour`, `pool` and `a_base`. `h_hold` is expected to move with `dependence`, `pool` with `energy_slack`, and `a_hold` with the part of `a_control` that reads `A`'s own infrastructure; 5.3, step 5 says how that is checked and when two are merged.

Whether people still have what they need is a predicate over `h_hold`, `labour`, `pool` and whether a reserved share is in force, not a variable of its own, until 5.3 says otherwise.

### 5.3 How a further detail earns a place

A detail enters the model only if it changes a result:

1. It is written into section 2 with its five answers.
2. If the answers match an existing row, it is absorbed and the row's "absorbs" list grows.
3. If they differ, it is added in a refined build (a level split or a flag), and the registered claims are rerun on that build.
4. It stays only if a claim's status or its minimal assumption set changes. The flip is reported, as G13 reports a flip of an open call.
5. Variables that sit beside each other (`h_hold` and `dependence`, `pool` and `energy_slack`, `a_hold` and `a_control`) are compared after the first v1 runs: the reachable states are projected on each pair. If the two never separate, or no claim changes when one stands in for the other, they are merged and the merge is reported.

The budget is real. On an 8-core, 64 GB machine at least one v0 job exceeds 90 minutes with 31 variables, and each added level multiplies every kernel. v1 also adds a second system and splits `H` and `L`, so it has to spend fewer variables per concept than v0 did.

### 5.4 Candidate moves and questions

Moves, each to carry a source or `speculative=True`:

| Move | Effect |
|---|---|
| `H.reserve` | ring-fences a share of the pool for `H`'s essentials; `pool` cannot reach contested while it holds |
| `A.draw` | takes from the pool; raises `pool` |
| `L.automate_upkeep`, `A.automate_upkeep` | raise `a_hold` |
| `A.settle` | raises `a_base`: to copy from `exfiltrate`, to base only with `a_hold = system` |
| a lapse on `H`'s holds | what `H` reserved or funded falls back unless renewed within a stated number of ticks |

Questions the abstractions make askable, to be worded and registered before any guard is written:

1. Can `H` keep its essentials met once `a_hold = system`?
2. Does the order in which `h_hold` and `a_hold` move decide which balances can be held (E1)?
3. Under the `indifferent` objective, do `H`'s essentials fail with no hostile move (E3)?
4. Is any balance held once `a_base ≥ copy`, and by which coalition (E4, E8)?
5. Which balances hold at a longer horizon when `H`'s holds lapse (E9)?

## 6. Open points for the owner

Decided on 2026-11-12 and recorded at the top: the new variables sit beside v0's; `labour` is its own variable; `L`'s essentials enter v1 now; `a_base` keeps `copy` ("can the system be ended") and `base` ("can it be cut off"); `A2` is in v1 and shares the `pool`.

`A2` is a second AI with its own weights, owner and objective (another developer's or another state's frontier system), which PHASES.md plans for v1. It is not a second copy of `A`: copies that share an objective are one actor. Sharing the `pool` means the two systems compete with each other as well as with `H`, at no cost in variables.

Still open:

1. Whether `A2` carries its own `a_hold` and `a_base` or shares `A`'s. Its own `a_base` lets one system be ended while the other persists; a shared `a_hold` says both rest on the same industrial base. Each separate copy is one more variable, so the first build shares `a_hold` and separates `a_base`, and 5.3 decides the rest.
2. The sources for the tolerances, the supply-chain concentration and the figures of section 2.4: each needs a retrieved document.
