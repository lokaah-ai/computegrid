# Sources and licenses

[Back to the case study](README.md)

## Starting layouts

We extracted 9,522 rows from cosmorin’s [Squares in Squares Database, v32](https://github.com/Cosm0rder/squares-in-squares-database/tree/e6d0eade06ccd514bb93f98bc0db66ecfcec809f). The [compilation license](https://github.com/Cosm0rder/squares-in-squares-database/blob/e6d0eade06ccd514bb93f98bc0db66ecfcec809f/LICENSE) is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [per-size credits](workload/credits.csv) retain the upstream authors, origins, links and license labels from the [v32 source table](https://github.com/Cosm0rder/squares-in-squares-database/blob/e6d0eade06ccd514bb93f98bc0db66ecfcec809f/per_size.csv).

- **Apache 2.0** covers the upstream entries for sizes 295, 371, 540, 685 and 976. See the [license text](../../LICENSE).
- **CC BY 4.0** covers the other ten entries according to the source table.

We removed the global row index, kept the square IDs and decimal coordinates, and normalized line endings. The timeline scales, translates and colors each layout for display. The preview shows size 371, credited to sigmaborov via prvsiyan’s [A Square Deal](https://www.kaggle.com/code/prvsiyan/a-square-deal-research-to-verified-packings) and cosmorin.

For 13 sizes, the square IDs and coordinates match exactly what the workers received. The original sources for sizes 530 and 738 could not be verified at the coordinate level. We omitted both original layouts and used the v32 layouts in their place. The two rows are marked `public substitute` in [trials.csv](results/trials.csv).

## Solver

- [engine.py](workload/engine.py) contains adapted excerpts of Ross Wade’s [Growing Packings Code and Data](https://www.kaggle.com/datasets/rosswade/growing-packings-code-and-data), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We kept the geometry and contact search, removed notebook setup and unrelated routines, used SciPy’s bundled HiGHS solver, enabled JIT caching and limited CPU threads.
- [linear.py](workload/linear.py) and [search.py](workload/search.py) adapt the linear programming search and trial runner used with [Rogue Scientist](https://github.com/Venkat-RJ/RogueScientist). See the [MIT notice](workload/LICENSE-MIT). We consolidated the search routines, replaced full-portfolio files with the selected rows, and added local result files and the metric check.
- The [package list](workload/requirements.txt) pins the versions used in the experiment. The example does not bundle those packages.

## Scoring

Kaggle’s [Squares in Squares metric, version 20](https://www.kaggle.com/code/metric/squares-in-squares/versions/20) is separate. We could not confirm a redistribution license and have left the notebook and its code out of this repository. Review the [competition rules](https://www.kaggle.com/competitions/squares-in-squares/rules) and applicable terms before using it.

The optional download reads the public notebook and extracts its code cell with a final newline. If the notebook changes or access fails, you can put an authorized copy of the v20 code in `.local/metric.py`. The runner checks the following SHA-256 before executing the code.

```text
abce6231e3eda28d040455e651bfe3578bce31bb69449c99f67f0b82a4a6c56b
```

## Run records

The CSV contains the search parameters, scores, iteration counts and relative times. The five-provider times use the scheduled start as zero. The `modal_` times use the first process start in the single-provider comparison. In [timing.json](results/timing.json), provider times use the first submission as zero. We excluded account and workspace details, job identifiers, machine paths, credentials and raw logs. Public author credits remain for attribution.
