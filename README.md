# Honeybee Pollination Optimization

A mathematical modeling and combinatorial optimization portfolio project based on a team submission to the 2022 HiMCM, Problem A.

## Research problem

Estimate honeybee colony populations and determine how many hives are needed to support crop pollination across a 20-acre parcel of land. The original study combined seasonal forecasting, ecological population models, sensitivity analysis and discrete optimization.

## Original team methodology

- SARIMA forecasting and ecological population models
- Sensitivity analysis using mutual information, entropy weighting and support vector regression
- Spatial discretization into 810 connected 100-square-meter cells, with at most 56,000 flowers per cell under the model assumptions
- Candidate hive placement with at most one hive per cell and a modeled capacity of 140,000 flowers per hive
- Distance-based contributions, Boolean constraints and weighted MaxSAT solved with Z3

The original report describes a generated instance with 866 Boolean variables, 1,732 formulae and a reported solution of 236 hives. These are historical team-reported results, not independently reproduced here.

## DFS reference implementation

`main.cpp` is a newly reconstructed, small-scale C++ example inspired by the optimization problem. It is not the original competition source code. It assumes a fixed nonnegative contribution matrix, where each row represents a candidate hive and each column represents a cell. Each candidate can be selected at most once. The objective is to minimize selected candidates while meeting every cell's demand.

```mermaid
flowchart TD
 A[Candidate contributions and cell demands] --> B[DFS: select or skip candidate]
 B --> C{Can remaining candidates meet demand?}
 C -- No --> D[Prune branch]
 C -- Yes --> E{All demands met?}
 E -- Yes --> F[Update best solution]
 E -- No --> B
```

The search uses backtracking, a best-known solution bound and suffix contribution bounds. Worst-case time is O(2^n m), with O(nm) auxiliary storage for n candidates and m cells. It is intended for small examples, not the original 810-cell instance. Unlike the original model, this example does not generate a spatial map, allocate flowers by distance, or invoke Z3.

## Run

```bash
 g++ -std=c++17 -O2 main.cpp -o pollination
 ./pollination
```

Expected output for the synthetic example:

```text
Minimum hives: 2
Selected candidates: 1 2
```

## Attribution and limitations

The original research was a team competition project. This repository summarizes the team methodology without assigning undocumented individual contributions. The reference implementation was prepared after the competition with AI assistance. Original team materials and datasets are not included; obtain appropriate permission before publishing them. The model's biological assumptions are historical modeling assumptions, not validated agricultural advice.
