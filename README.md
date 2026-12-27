# Sliding 15-Puzzle Blitz: optimal solver

[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/c/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lixiong8703/puzzle15-dec27/rank.svg)](https://make.fun/c/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lixiong8703/puzzle15-dec27/reward.svg)](https://make.fun/c/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Entry for [make.fun](https://make.fun/c/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012).

A* search with depth-first tie-breaking, guided by three disjoint additive
5-tile pattern databases (precomputed, stored in `table.txt` as base85 lzma
of table-minus-Manhattan residuals). Exact minimum slide count per board.

Reads the single `/input/*.in` file and writes `/output/*.out`
(stdin/stdout fallback for the public sample: answer 9).
