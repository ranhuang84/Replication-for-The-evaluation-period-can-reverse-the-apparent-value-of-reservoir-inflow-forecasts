# The evaluation period can reverse the apparent value of reservoir inflow forecasts

## Offline replication archive

The paper and editorial correspondence are supplied separately. The figure panels are available under artwork/figs and their source tables under artwork/source_data. References.csv identifies sources by manuscript reference number. audit/ contains alternative calculations from the same inputs, including paired calendar omissions.

## Reproduce the numerical summaries

Work in a fresh copy. On Linux, from the directory containing this file, run the following commands.

    sha256sum -c SHA256SUMS
    python artwork/verify.py replication

Compare the printed summary to artwork/checks.txt. The quick check uses saved tables. It recalculates mass balance, the capacity record, the classifications in Supplementary Fig. 4a, paired gains, year and date omissions, the exact fractions behind Supplementary Fig. 4b and the Shasta follow-up bound. It does not solve the ensemble programs anew.

## Replay the operational model offline

Use the dependencies in replication/versions.txt with a C++17 compiler. No external download or GPU is required. Run in a working copy because the scripts replace generated outputs.

    (cd replication && bash reproduce.sh)
    python artwork/verify.py replication

This compiles the envelope solver, verifies retained extracts and projection certificates, reconstructs the rational thresholds, solves independent linear programs, replays four strategies and exports paired outcomes. Check replication/ind.log, rational.log, stats9.log, review.log, implications.log and engineering.log. Audit flags, historical baseline files and the list of threshold queries are frozen inputs. The replay reads these ledgers as well as the forecast and observation files. It does not recreate the upstream NOAA archive. Do not use run.py as the driver. It is an imported function library with a separate earlier entry point. Dates in the file names identify forecast issues. The heading numbers in the historical protocols predate the manuscript. The original research labels 24 and 25 correspond to Proposition 1 and Theorem 1 in the supplement.

## Redraw the figures

The article uses the English plotting script in artwork. For the saved figures run the following commands, with Liberation Sans and Inkscape installed. The figure script calls shasta.py to draw the cross sections in Fig. 1. Fig. 1 and Supplementary Fig. 3 use the same two tables, Fig1ab_water_balance.csv and Fig1c_capacity.csv. The dashed line in the schematic marks the reference volume. Water height represents a volume difference on a common linear scale.

    cd artwork
    python figures.py

To plot from a new replay, first refresh the inputs from the replay directory by running the following commands from artwork after running python audit/paired11.py at the root.

    for f in data/*.csv; do
        if [ "$f" = data/SHA.csv ]; then cp ../replication/raw/SHA.csv "$f"
        elif [ "$f" = data/calendar_pairs.csv ]; then cp ../calendar_pairs.csv "$f"
        else cp "../replication/$(basename "$f")" "$f"; fi
    done
    python figures.py

The data directory contains byte-identical copies of the retained input tables at packaging. In Supplementary Fig. 4a the frozen primary.csv flags are checked against daily.csv by verify.py. Plot metadata may differ on regeneration.

## Data and units

NOAA CNRFC issue files use the previous date at 12 UTC. The stored raw/FOL, raw/ORO and raw/SHA files retain the station columns and hourly timestamps needed from each product. Inventory checks apply to retained extracts and available prefixes. They do not authenticate a complete remote ZIP. The HTTP modification times in timing.csv are archival metadata. The retrieval scripts are provenance records and should be used only in a separate workspace. The data links appear in references 18–21.

CDEC daily mean flows use cubic feet per second. QINE uses thousand cubic feet per second. Daily analyses convert both to million cubic metres. The stability ledger exact.csv records release interval endpoints in cubic feet per second. Folsom storage and TOC are in acre-feet. Step zero in the release envelopes refers to the first decision. Window year is the start year of the season.

## Evidence index

| Question | Files under replication |
|---|---|
| Eligibility and forecast times | audit9.csv, inventory.csv, timing.csv, raw/ |
| Daily actions and five-day attribution | daily.csv, stages.csv, losses.csv |
| Best continuation and paired differences | tails.csv, paired9.csv, summary9.csv |
| Calendar concentration and omissions | calendar_influence.csv, ranked.csv, loo9.csv |
| First action and stability | primary.csv, exact.csv, rational.py, adversarial.csv, synthetic.csv |
| Independent state equations and future replacement | independent.py, review.py, rolling_audit.csv |
| Engineering context | folsom.csv, raw/FOL.csv, engineering.py |

D and M are fixed-end and rolling planning. H and S denote full trajectories and memberwise persistence. The code also calls them HEFS and short. Positive gains favour full forecasts. Sample available includes all valid windows at a given endpoint, common requires all endpoints and timing_common adds the archive-time screen. Tolerances for the interval test are shares of the daily release limit. A radius of −1 flags an interval that misses the original optimum. A directional value of 1 can indicate an infeasible outward direction. Protocol_R9.md and scope.md are internal research plans.


## Independent calculations

Use Python, NumPy, pandas and SciPy as in replication/versions.txt. From this directory run the following commands in a working copy. The new programs used the same sources and physical assumptions as the original replay. The separately written linear programs construct cumulative release inequalities directly and import no replay code. The default is six worker processes; set NW_WORKERS=1 for lower memory usage.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit/independent11.py
    python audit/paired11.py
    python audit/provenance11.py

Default input location is replication/. Results are written in the current working directory. Frozen audit outputs are under audit/. independent_window_checks.csv stores one row per candidate window. Columns labelled error are maximum absolute differences per window in million cubic metres. score_error is the empirical CRPS in the same units. arms counts daily decisions, and endpoints counts all available scored strategy–endpoints. At every step the direct program checks both endpoints of the optimal interval conditional on previously executed releases. The original replay recomputes the full policy recursively.

The empirical calendar deletion covers all pairs among the 84 existing winter start dates, with all sites on each selected date removed. Each remaining reservoir-window has equal weight. The pair table gives descriptive finite-sample effects. It is generated from the frozen four-arm capacities. Source tables for Supplementary Tables 4 and 5 can be reconstructed by paired11.py.

The file audit/replay_comparison.csv lists the original and replayed SHA-256 hashes for 19 outputs. To compare the packaged output tables and figure data with the numerical results, run the following command from this directory before regenerating any files.

    python audit/check_tables.py

The historical file names preserve dependencies within the calculation. The two earlier protocols are retained as hashed input records. The sampling rules used for each reported result appear in Methods and Supplementary Notes 1 and 5.

## Daily forecasts and operating sensitivities

The replication directory contains the original five-decision study and its immutable input ledger. The extension directory adds 489 dated station extracts and the additional calculations. From the unpacked package root, first verify the distributed tables using the commands above. To recalculate the additional results from the original tables and all retained daily forecasts in a working copy, use

    bash extension/run.sh

For a full regeneration, run replication/reproduce.sh, the independent calculations and the artwork input refresh above before running extension/run.sh. The hash comparison in audit/check_tables.py targets the distributed reference tables. Numerical agreement on a different platform need not imply byte equality. Network access is unnecessary. The optional collect.py is a record of how extra forecasts were retrieved. The raw subdirectory in extension supplements the raw subdirectory in replication. A date in an extract filename is the origin date of the forecast. The subject station, number of members and SHA-256 checksum are in inventory_extra.csv. The web archive is documented in refs. 19 and 20. Do not substitute later forecast issues for missing data.

The compared arms use H for the full forecast and S for lead-1 forecast persistence. In cross.csv the first character applies for decisions 1–5 and the second for days 6–19. In paired9.csv the first character is instead the planning convention. The 2,340 forecasts in the original candidate schedule count the 468 five-day windows before exclusions. Additional extracts cover later updates that were absent from the original files.

| Output in extension | Interpretation |
|---|---|
| controls.csv, continuous.csv | Matched controls, observed water balances and updated choices. The policy label rolling refers to each operator continuing with the same treatment. |
| cross.csv, cross_means.csv | Four sequences and daily estimates. The day-five row carries the initial block into each later policy. |
| daily_opt.csv, bridge.csv | Daily optimal continuation and first divergence. A first value of zero indicates no divergence through day five. The forced term includes bounds for both increase and decrease. validate.py checks the upward bound alone for the eight reversals. |
| influence.csv | Calendar deletions for uninterrupted and crossed comparisons. |
| long.csv | Observed prefix lengths. Use the same records with all 60 days for every entry of Supplementary Table 8. |
| asym.csv | Rerun the controller and evaluation under changed starting fraction or scaled cap. The symmetric baseline comes from paired9.csv. |
| policy.csv | Shared release schedules and deficit-aware planning. Terminal scoring with unchanged policies is in controls.csv. |
| folsom.csv, contrast.csv | Forecast totals, probabilities and comparison across stations. This file named folsom.csv differs from the original observed storage data in replication. |
| asym_check.csv, cross_check.csv | Direct LP optimality gaps at the selected release. |
| fetch.log | Station, origin, requested length, members, bytes of archive read, extract checksum and server modification date. |

Use the original annual omission tables for Supplementary Fig. 2. The source tables under artwork/source_data are in million cubic metres where applicable, including Supplementary Fig. 1. Reservoir records in the raw files retain their original units. Daily forecasts and site comparisons are retrospective calculations. No files were uploaded to an external data repository.

## Attribution, physical limits and recorded operating lines

Run all scripts from this root. With the compiled solver available, the following commands regenerate the expanded analyses using the saved daily records.

    for step in cuts limit field_score tables alternative check_final; do
        python "extension/$step.py" || exit 1
    done
    (cd artwork && python figures.py)

* cuts.csv records 87,210 combinations of a window, last early day and last evaluation day. HH, HS, SH and SS denote minimum regulating capacities for the executed releases. H uses full trajectories and S repeats the lead-one prediction. The cut belongs to the early treatment. surface.csv averages within season and timing cell. The 19 diagonal cells per season have no later decisions.
* limits.csv checks the warm-start comparison at 6,426 endpoints. ordered refers only to the sign of the storage and release gaps, not the prior peaks. The ceiling column includes the prior peak difference. reversals.csv lists the eight windows in Supplementary Table 13.
* field_score.py calculates two reference-line comparisons for all three sites. line_days.csv contains both sets of trajectories. line_scores.csv gives paired scores. Positive peak and deficit entries denote lower costs with full forecasts. Positive retained means more water at the endpoint. Missing input records are excluded for the full 19 days.
* by_year, by_site, by_phase and by_start describe the winter sample for the day-five switch. Phase 0, 1, 2 and 3 mean offsets of 0, 5, 10 and 15 days. early_sum is the signed contribution summed across windows. omit_early is the remaining mean.
* analog.csv uses A for the historical replacement. analog_means.csv compares full forecasts with A at the day-five switch. The pool excludes days after September 2019.
* check_final.py checks release decisions by linear programming, constructs common high flows for bound attainment, and checks the record-based water accounting. panels.py draws Figures 2–5 from the numerical tables. Companion tables beginning FigS4 and FigS5 correspond to the two supplementary figures on stability and optimal continuation.
