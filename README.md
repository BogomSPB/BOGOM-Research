<a name="bogom-research--01"></a>

# BOGOM Research

[По-русски](README.ru.md) · [BOGOM OS](https://github.com/BogomSPB/BOGOM-OS) · [Download the release (ZIP)](https://github.com/BogomSPB/BOGOM-Research/releases/download/v1.0.0/BOGOM-Research-v1.0.0.zip) · [Support](https://bogom.org/support/)

Our goal is to create an artificial mind. How could it catch a mistake when its sensors report exactly what it expects?

In one simulation, a model predicted changes in a sensor reading almost perfectly. Yet it got the sign of a hidden quantity wrong in **15,522 out of 16,265 answers**. [How did that happen?](#iv--right-prediction-wrong-sign)

[Four papers in two languages](https://github.com/BogomSPB/BOGOM-Research/releases/tag/v1.0.0) · [Reproduce the studies](#reproduce-the-studies) · [How to cite](#how-to-cite)

Andrey Viktorovich Kuznetsov ([ORCID](https://orcid.org/0009-0006-2369-7949)) conceived the project and set the research questions and evaluation criteria. ChatGPT and AI agents developed the models, proofs and software, ran the experiments and wrote the papers. [Contributions and manuscript status](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/CONTRIBUTORS.md)

## I · Two readings for a hidden echo

**Can one sensor tell two objects apart if they sound identical at first?**

In the [acoustic simulation](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/example.json), the first pulse gave the same reading for both objects. The program chose a second signal. This time the sensor read −0.717 for one object and −1.599 for the other.

Across 88 tested configurations, exact recovery without noise required two measurements. With known parameters, one met the specified tolerance. Signal synthesis reduced mean prediction error by 0.59% against a 10% target. The uncertainty interval includes zero.

[Read PDF](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/echo.en.pdf) · [PDF на русском](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/echo.ru.pdf) · [Proofs and code](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/README.md#two-readings-for-a-hidden-echo) · [BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/references.bib)

<a name="ii--the-minimax-cost-of-round-limited-binary-verification-on-graphs"></a>

## II · What does it cost to verify a fact?

**How much more does verification cost if sources can change their answers without warning?**

Consider 25 sources arranged in a ring. In each round, at least one source in every neighbouring pair tells the truth. Every query costs the same. With three rounds and fixed answers, **7 queries** suffice in the worst case. If the reports can change once between rounds while the truth stays fixed, the exact minimum rises to **17**.

These numbers apply to this ring. For fixed reports, the paper also derives the exact minimax cost on arbitrary graphs given query prices and constraints on simultaneous errors.

[The minimax cost of round-limited binary verification on graphs](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/verification.en.pdf) · [PDF на русском](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/verification.ru.pdf) · [Proofs and code](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/README.md#english) · [BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/references.bib)

<a name="iii--sharp-leaf-bounds-for-certifying-the-state-complexity-of-deterministic-tree-automata"></a>

## III · Which test reveals the difference?

**Two programs agree on every small input. When can their answers first differ?**

The paper constructs two automata with five and four states. They process branching inputs. Their answers agree on every tree with up to 43 leaves. The smallest tree that distinguishes them has **44 leaves**.

For tree automata, the paper gives a sharp bound on the size of the largest test. A separate result concerns word automata. If no automaton with at most ten states recognises a language, at most 64 labelled words suffice to show this. One example over a 20-letter alphabet requires 62. The exact maximum for this problem remains open.

[Sharp leaf bounds for certifying the state complexity of deterministic tree automata](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/trees.en.pdf) · [PDF на русском](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/trees.ru.pdf) · [Proofs and code](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/README.md#how-many-leaves-does-a-test-need) · [BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/references.bib)

## IV · Right prediction, wrong sign

**Why can an accurate prediction still leave the system wrong about an object?**

The sensor records a mixture of signals. In the linear model, two explanations of the same intermediate readings can assign opposite signs to a hidden quantity. Even reversing every sign the model issued [leaves 743 errors](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/expected.txt).

In a second test, the verifier was given the mixing structure and calibration constraints. Under those assumptions, joint verification gave **16,383 correct answers out of 16,384**. Two admissible explanations gave opposite signs in the remaining case. The system abstained.

[Read PDF](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/model.en.pdf) · [PDF на русском](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/model.ru.pdf) · [Proofs and code](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/README.md#right-prediction-wrong-sign) · [BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/references.bib)

## Reproduce the studies

[Download release 1.0.0](https://github.com/BogomSPB/BOGOM-Research/releases/download/v1.0.0/BOGOM-Research-v1.0.0.zip) and unzip it. Each study includes a PDF and an offline reading copy. All experiments use synthetic data.

Start in the root of the unpacked release. This check uses only the standard library of CPython 3.10 or later.

~~~sh
python3 -IB papers/model/verify.py
~~~

Look for `wrong 15522` in the [reference output](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/expected.txt). The last line should read `OK`. This checks the recorded data from study IV.

<details>
<summary>Run each study or the full release</summary>

Run these commands from the archive root. Full runs of I and IV require NumPy. The full release was checked with CPython 3.12.16 and NumPy 2.3.5. The 21 programs include lengthy enumerations.

**I** · `python3 -IB verify.py --paper echo --run` · `3/3 passed` · [SHA-256](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/echo/SHA256SUMS)

**II** · `python3 -IB verify.py --paper verification --run` · `6/6 passed` · [SHA-256](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/verification/SHA256SUMS)

**III** · `python3 -IB verify.py --paper trees --run` · `8/8 passed` · [SHA-256](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/trees/SHA256SUMS)

**IV** · `python3 -IB verify.py --paper model --run` · `4/4 passed` · [SHA-256](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers/model/SHA256SUMS)

**Full release** · `python3 -IB verify.py --run` · `21/21 passed`

Run `python3 -IB verify.py` to check file integrity for all four studies. Use `--strict` with `--run` for byte-level comparison against all available reference outputs. The final digits of NumPy results may differ across platforms.

</details>

## How to cite

[All papers in BibTeX](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/references.bib) · [Catalog](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/papers.json) · [Release 1.0.0, January 1, 2027](https://github.com/BogomSPB/BOGOM-Research/releases/tag/v1.0.0)

For an individual paper, choose its **BibTeX** link. Each file has entries for both languages. To cite the [verification software and data](CITATION.cff), use **Cite this repository** on GitHub.

These are public working papers. Independent human peer review is pending.

Found an error or a counterexample? [Email us](mailto:bogom@vk.com?subject=BOGOM%20Research) with the paper number, version and the relevant proof step or command that produced a different result.

## Support BOGOM Research

Donations help us rent servers to run new experiments and reproduce our results.

**[Support the project](https://bogom.org/support/)**

[Version history](CHANGELOG.md) · [Texts and data, CC BY 4.0](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/NOTICE.md) · [Verification code, MIT](https://github.com/BogomSPB/BOGOM-Research/blob/v1.0.0/LICENSES/MIT.txt)
