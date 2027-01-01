# BOGOM Research · 01

[Русский](README.ru.md) · [Contributions and status](CONTRIBUTORS.md) · [Manuscript records](references.bib) · [Catalog](papers.json)

**Open research edition 1.0.0.** Four manuscripts in English and Russian with proofs, Python programs, and synthetic data or generators. Each study is self-contained.

Research questions, directions and criteria by **Andrey Viktorovich Kuznetsov** · [ORCID](https://orcid.org/0009-0006-2369-7949). ChatGPT and AI agents developed the models, proofs, programs and texts, ran the computational experiments and performed cross-checks. Independent human review is pending.

[Release and publication date](https://github.com/BogomSPB/BOGOM-Research/releases/tag/v1.0.0) · [Texts and data, CC BY 4.0](NOTICE.md) · [Verification code, MIT](LICENSES/MIT.txt)

## I · Two readings for a hidden echo

In an acoustic model a second signal distinguishes objects indistinguishable to the direct probe. Synthesis improved mean prediction error by 0.59% over the best control against a 10% target. The uncertainty interval includes zero. Exact noiseless recovery needs two runs on the 88 configurations tested. With known parameters a single run met the tolerance in the experiment.

[PDF RU](papers/echo/echo.ru.pdf) · [PDF EN](papers/echo/echo.en.pdf) · [Proofs and code](papers/echo/README.md) · [BibTeX](papers/echo/references.bib) · [SHA-256](papers/echo/SHA256SUMS)

## II · The minimax cost of round-limited binary verification on graphs

For static reports, known tariffs and explicit restrictions on joint errors, the paper derives the exact minimax cost. A separate example allows a single unobserved change of reports while the truth remains fixed. On the specified 25-source ring, 17 queries are necessary and sufficient in three rounds.

[PDF RU](papers/verification/verification.ru.pdf) · [PDF EN](papers/verification/verification.en.pdf) · [Proofs and code](papers/verification/README.md) · [BibTeX](papers/verification/references.bib) · [SHA-256](papers/verification/SHA256SUMS)

## III · Sharp leaf bounds for certifying the state complexity of deterministic tree automata

The paper gives a sharp bound on the largest test tree. For a language outside the class of word automata with at most ten states, 64 labelled words suffice to exclude that class. One language on twenty letters needs 62. The exact general maximum is open.

[PDF RU](papers/trees/trees.ru.pdf) · [PDF EN](papers/trees/trees.en.pdf) · [Proofs and code](papers/trees/README.md) · [BibTeX](papers/trees/references.bib) · [SHA-256](papers/trees/SHA256SUMS)

## IV · Right prediction, wrong sign

In a linear model, accurate prediction of changes coexists with 15,522 errors in 16,265 issued signs. After the model structure was disclosed, joint verification recovered 16,383 of 16,384 signs correctly. The paper tests what happens when shared calibration fails.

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
