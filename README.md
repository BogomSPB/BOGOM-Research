# BOGOM Research · 01

[Русский](README.ru.md) · [Contributions and status](CONTRIBUTORS.md) · [Manuscript records](references.bib) · [Catalog](papers.json)

**Private working edition 1.0-rc4.1.** Four manuscripts in English and Russian with proofs, Python programs, and synthetic data or generators. Each study is self-contained.

Research questions, directions and criteria by **Andrey Viktorovich Kuznetsov** · [ORCID](https://orcid.org/0009-0006-2369-7949). ChatGPT and AI agents developed the models, proofs, programs and texts, ran the computational experiments and performed cross-checks. Independent human review is pending. Scientific authorship has not been assigned.

## I · Two readings for a hidden echo

Exact identification and meeting an error tolerance impose different requirements. Controls test known parameters and the same regression family across methods.

[PDF RU](papers/echo/echo.ru.pdf) · [PDF EN](papers/echo/echo.en.pdf) · [Proofs and code](papers/echo/README.md) · [BibTeX](papers/echo/references.bib) · [SHA-256](papers/echo/SHA256SUMS)

## II · The minimax cost of round-limited binary verification on graphs

How many queries suffice if reports can change once while the truth remains fixed? On the specified 25-source ring, 17 queries are necessary and sufficient in three rounds. See §§20–24.

[PDF RU](papers/verification/verification.ru.pdf) · [PDF EN](papers/verification/verification.en.pdf) · [Proofs and code](papers/verification/README.md) · [BibTeX](papers/verification/references.bib) · [SHA-256](papers/verification/SHA256SUMS)

## III · Sharp leaf bounds for certifying the state complexity of deterministic tree automata

Sharp bounds on distinguishing tree size and bounds on test counts. Sections 21–24 derive a consequence for excluding small word automata. For ten states the upper bound is 64. A language on twenty letters needs 62 examples.

[PDF RU](papers/trees/trees.ru.pdf) · [PDF EN](papers/trees/trees.en.pdf) · [Proofs and code](papers/trees/README.md) · [BibTeX](papers/trees/references.bib) · [SHA-256](papers/trees/SHA256SUMS)

## IV · Right prediction, wrong sign

A linear model can predict a change accurately and still get the original sign wrong. The study compares sequential and joint processing and tests a violation of the shared calibration assumption.

[PDF RU](papers/model/model.ru.pdf) · [PDF EN](papers/model/model.en.pdf) · [Proofs and code](papers/model/README.md) · [BibTeX](papers/model/references.bib) · [SHA-256](papers/model/SHA256SUMS)

## Reproduce the studies

After downloading the repository, open the PDF or the local read.en.html file in a study folder. The mathematical checks require CPython 3.10 or later. Full reproduction of I and IV also needs NumPy. This edition was checked with CPython 3.12.16 and NumPy 2.3.5. Run the following commands offline from the repository root.

The first command checks integrity. The second runs study II only. The third runs all 21 programs, including lengthy enumerations.

~~~sh
python3 -IB verify.py
python3 -IB verify.py --paper verification --run
python3 -IB verify.py --run
~~~

Use --strict for byte-level comparison against every available reference output. NumPy results may vary in the last digits across platforms.

[Version history](CHANGELOG.md) · [Terms of use](NOTICE.md)
