# Analysing the Dynamics of the Python Enhancement Proposal (PEP) Process

**Pinned `python/peps` snapshot commit:** `11c90dd248b4d144a8ded297c40d14685087730f`

---

## Part 1: Stakeholder Map and Proposal Lifecycle

### 1.1 Roles and Responsibilities

According to [PEP 1 (PEP Purpose and Guidelines)](https://github.com/python/peps/blob/11c90dd248b4d144a8ded297c40d14685087730f/peps/pep-0001.rst), [PEP 13 (Python Language Governance)](https://github.com/python/peps/blob/11c90dd248b4d144a8ded297c40d14685087730f/peps/pep-0013.rst), and the [Python Developer's Guide](https://devguide.python.org/), decision-making and participation in the PEP process are divided across six distinct stakeholder groups:

- **PEP Authors (Anyone in the Community):** PEP 1 (*"Start with an idea for Python"*) explicitly allows *anyone*—not only core developers—to propose a change by drafting a PEP. Authors are responsible for gathering community feedback, maintaining the document, and tracking consensus and dissent.
- **Sponsors (Core Developers):** Under PEP 1 (*"Finding a sponsor"*), any author who is not already a Python core developer must secure a **Core Developer Sponsor** before a PEP can be merged into `python/peps`. The sponsor mentors the author through Python's norms, verifies technical readiness, and opens or approves the pull request.
- **Decision-Makers (Steering Council & PEP Delegates):** Historically, Guido van Rossum held final authority as Benevolent Dictator For Life (BDFL) until stepping down on 12 July 2018. Under [PEP 13](https://github.com/python/peps/blob/11c90dd248b4d144a8ded297c40d14685087730f/peps/pep-0013.rst) (*"The steering council — Mandate, Powers, and Electing the council"*) and [PEP 8016](https://github.com/python/peps/blob/11c90dd248b4d144a8ded297c40d14685087730f/peps/pep-8016.rst), final authority rests with the five-member **Python Steering Council**, elected by Python core developers after every major feature release. For specialized domains (e.g., packaging or typing), the Steering Council may appoint a **PEP Delegate** (historically *BDFL-Delegate*) with authority to accept or reject a specific PEP (PEP 1, *"PEP Review & Resolution"*).
- **Discussion Participants (Community & Core Team):** Discussions take place publicly in the `Discussions-To` venue—historically the `python-ideas` and `python-dev` mailing lists, and today primarily [discuss.python.org](https://discuss.python.org/) (Ideas and PEPs categories). Anyone with an account may critique proposals, though arguments from core developers and domain maintainers carry heavy weight in judging consensus.
- **PEP Editors:** As defined in PEP 1 (*"PEP Editors"* and *"PEP Editor Responsibilities & Workflow"*), editors assign PEP numbers, review pull requests to `python/peps` for reStructuredText formatting, valid RFC-2822 headers, and clarity, and update status metadata—without ruling on technical merit.
- **Implementers & End Users (Affected Without a Formal Role):** Accepted PEPs are implemented via pull requests to `python/cpython` by the PEP authors, core developers, or volunteer contributors, and reviewed by core developers before merging. Millions of downstream Python developers, library authors, Linux distributions, and educators are directly affected by breaking changes or new syntax without holding any formal vote unless they participate in public discussions.

### 1.2 PEP Lifecycle and Statuses

Per [PEP 1 (*"PEP Workflow"* and *"PEP Header Preamble"*)](https://github.com/python/peps/blob/11c90dd248b4d144a8ded297c40d14685087730f/peps/pep-0001.rst), a proposal moves from an informal idea on `discuss.python.org` (or mailing lists) to a sponsored pull request in `python/peps`, undergoes public debate, is submitted to the Steering Council (or Delegate) for pronouncement, and—if accepted—is implemented in CPython:

| Status | Terminal? | Meaning (PEP 1) |
| :--- | :--- | :--- |
| **Draft** | No | Proposal is under active discussion and revision; not yet ready for or awaiting final pronouncement. |
| **Deferred** | No | Proposal is temporarily shelved (e.g., blocked by prerequisites or lack of bandwidth) and may be reopened later. |
| **Accepted** | Yes (decision) | Approved by the Steering Council or Delegate, but implementation in CPython is still in progress. |
| **Provisional** | Yes (decision) | Accepted into a Python release on a trial basis; may still be adjusted or removed before becoming `Final`. |
| **Final** | Yes | Accepted, fully implemented, and shipped in a released version of Python (for Standards Track PEPs). |
| **Active** | Yes | Living Informational or Process PEP (such as PEP 1 or PEP 8) that remains permanently in force. |
| **Rejected** | Yes | Formally turned down by the Steering Council, BDFL, or Delegate; will not be implemented. |
| **Withdrawn** | Yes | Retracted by the PEP author(s) before a formal rejection. |
| **Superseded** | Yes | Replaced by a newer PEP that obsoletes the earlier specification. |

---

## Part 2: The Process in Data

All figures below are generated reproducibly by `python -m pep_analysis.analyze` against `python/peps` commit `11c90dd248b4d144a8ded297c40d14685087730f`.

### 2.1 Data Cleaning Decisions and Limitations

Inspecting `peps/` at commit `11c90dd248b4d144a8ded297c40d14685087730f` yields **825** files, requiring five explicit cleaning rules:

1. **Non-PEP files skipped (`77` files):** Static assets, images, and helper files inside `peps/` that do not match `^peps/pep-(\d{4})\.(rst|txt)$` were excluded.
2. **Index & April Fools' PEPs excluded (`1` PEP):** `PEP 0` is generated dynamically outside `peps/pep-0000.rst` (`0` files excluded in-tree), while [PEP 401](https://github.com/python/peps/blob/11c90dd248b4d144a8ded297c40d14685087730f/peps/pep-0401.rst) (`Status: April Fool!`) was excluded as satire, leaving **747 valid PEPs**.
3. **Author normalization (`1,093` strings cleaned; `10` alias merges):** Email addresses (`<...>`), parenthetical notes, and comma-separated `Jr.` suffixes were stripped, and known spelling variants (e.g., `Barry A. Warsaw` → `Barry Warsaw`, `A.M. Kuchling` → `Andrew Kuchling`) were merged.
4. **Cross-directory Git history tracking:** All PEP files lived at the repository root before moving into `peps/` on 9 September 2023. Tracking `git log` across renames avoids artificially pinning pre-2023 decisions to the 2023 directory-move commit.
5. **Negative-day duration anomalies excluded (`3` PEPs):** Three early PEPs showed a terminal status commit predating their `Created` header due to historical CVS/Subversion migration artifacts and were excluded from duration statistics (`654` valid durations out of `657` decided PEPs).

**Least-trusted metric:** *Time to decision* is the least reliable metric. `Created` reflects when a PEP number was reserved rather than when debate started, and Git commit timestamps for `Status:` updates sometimes lag behind actual mailing-list pronouncements (especially for early 2000s PEPs).

### 2.2 Outcomes, Decision Duration, Participation, and Governance Shift

- **Outcomes (`747` valid PEPs; `657` terminal decisions, `90` open):**
  - **Positive / living terminal (`426`):** `Final` **375** (`50.2%`), `Active` **38** (`5.1%`), `Accepted` **12** (`1.6%`), `Provisional` **1** (`0.1%`).
  - **Negative terminal (`206`):** `Rejected` **131** (`17.5%`) and `Withdrawn` **75** (`10.0%`). Combined, **31.4%** (`206 / 657`) of decided proposals end in a "no"—roughly two formal rejections for every author withdrawal.
  - **Other / non-terminal (`115`):** `Superseded` **25** (`3.3%`), `Draft` **55** (`7.4%`), and `Deferred` **35** (`4.7%`).
- **Time to decision (`Created` → first terminal `Status:` commit):**
  - **Accepted / Final / Active / Provisional (`n=424`):** median **106.5 days** (mean **321.9 days**).
  - **Superseded (`n=25`):** median **230.0 days** (mean **567.6 days**).
  - **Rejected (`n=130`):** median **233.0 days** (mean **810.9 days**).
  - **Withdrawn (`n=75`):** median **609.0 days** (mean **894.1 days**).
  - *Insight:* Successful PEPs move more than twice as fast as rejected ones (106.5 vs. 233.0 median days), whereas withdrawn PEPs linger for nearly two years (609.0 median days) before authors formally abandon stalled ideas.
- **Participation and authorship concentration:**
  - Across **1,165** author-PEP credits, there are **372** distinct authors, of whom **203** (`54.6%`) authored only a single PEP.
  - Authorship is moderately concentrated in a core veteran group: the **top 1 author** (Alyssa Coghlan, `53` PEPs) accounts for **4.5%** of credits, the **top 5** (Alyssa Coghlan `53`, Guido van Rossum `50`, Barry Warsaw `45`, Victor Stinner `35`, Brett Cannon `34`) account for **18.6%** (`217 / 1,165`), and the **top 10** account for **26.5%** (`309 / 1,165`).
  - **New authors over time:** **120** first-time authors appeared in `2000–2008` (Early BDFL), **103** in `2009–2018` (Late BDFL / GitHub transition), and **149** in `2019–2026` (Steering Council era)—showing steady onboarding of new contributors rather than closure.
- **Change over time across governance eras:**

| Governance Era | Total PEPs | Accepted / Final / Active / Prov | Rejected | Withdrawn | Median Decision Time |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **BDFL Era** (`< 2018-07-12`) | 467 | 259 | 96 | 56 | **178.0 days** |
| **Interregnum** (`2018-07-12` – `2019-02-03`) | 12 | 6 | 6 | 0 | **1.0 day** |
| **Steering Council Era** (`>= 2019-02-04`) | 268 | 161 | 29 | 19 | **124.0 days** |

- **Spot-check verification against raw repository headers:**
  - `PEP 8` (`Active`, created `2001-07-05`, decided `2001-07-05`, `0d`) — Style Guide for Python Code.
  - `PEP 20` (`Active`, created `2004-08-19`, decided `2004-08-23`, `4d`) — The Zen of Python.
  - `PEP 484` (`Final`, created `2014-09-29`, decided `2015-05-22`, `235d`) — Type Hints.
  - `PEP 572` (`Final`, created `2018-02-28`, decided `2018-07-11`, `133d`) — Assignment Expressions.
  - `PEP 8016` (`Accepted`, created `2018-11-01`, decided `2018-12-17`, `46d`) — The Steering Council Model.

---

## Part 3: Trace One Change — PEP 572 (Assignment Expressions)

**PEP 572 (*Assignment Expressions*, the `:=` "walrus" operator)** is a pivotal proposal that passed through every lifecycle stage and directly triggered Python's 2018 governance transition.

1. **First Public Idea & Prototype (February – March 2018):** Community discussion on `python-ideas` around [temporary variables in comprehensions (February 2018)](https://mail.python.org/pipermail/python-ideas/2018-February/048998.html) sparked the proposal; Chris Angelico published a working prototype branch ([`Rosuav/cpython` `assignment-expressions`](https://github.com/Rosuav/cpython/tree/assignment-expressions)), and his early March 2018 *PEP 572 version 2* discussion on `python-ideas` drew direct feedback from Guido van Rossum ([March 2018 `python-ideas` reply](https://mail.python.org/pipermail/python-ideas/2018-March/049409.html)).
2. **Formal Draft & Sponsorship (28 February 2018):** Chris Angelico drafted [PEP 572](https://github.com/python/peps/blob/11c90dd248b4d144a8ded297c40d14685087730f/peps/pep-0572.rst), co-authored and sponsored by core developers **Tim Peters** and **Guido van Rossum** (`Created: 28-Feb-2018`), fulfilling PEP 1's *"Finding a sponsor"* requirement for a non-core author.
3. **Public Debate & Revision (March – July 2018):** Intense debate unfolded across `python-ideas` and `python-dev` ([`python-dev` discussion thread](https://mail.python.org/pipermail/python-dev/2018-July/154557.html)), recorded in PEP 572's `Post-History` header (`28-Feb-2018` through `09-Jul-2018`) and *Rejected Alternatives* sections.
4. **Decision / Pronouncement (11 July 2018):** Acting in his role as **BDFL**, Guido van Rossum formally accepted PEP 572 on `python-dev` ([official `Resolution` pronouncement email](https://mail.python.org/pipermail/python-dev/2018-July/154601.html)), 133 days after `Created`—and announced his permanent step-down from the BDFL role the very next day due to the acrimony of the debate.
5. **Implementation in CPython & Final Status:** The grammar, bytecode compiler, and parser changes were implemented by Emily Morehouse, Chris Angelico, and core developer reviewers in CPython issue [`bpo-35224`](https://bugs.python.org/issue35224), and PEP 572 was formally marked `Final` in [`python/peps#2870`](https://github.com/python/peps/pull/2870).
6. **Public Release (14 October 2019):** End users first received assignment expressions in **Python 3.8.0** ([Python 3.8.0 Release Notes](https://www.python.org/downloads/release/python-380/) and [What's New in Python 3.8 — Assignment Expressions](https://docs.python.org/3/whatsnew/3.8.html#assignment-expressions)).

**Match vs. Departure from Part 1:** PEP 572 followed PEP 1's formal path—external author (`Chris Angelico`), core developer sponsors (`Tim Peters`, `Guido van Rossum`), `python-ideas`/`python-dev` debate, and CPython PR review. However, it departed from routine consensus-driven acceptance: strong core developer opposition made the BDFL's unilateral pronouncement the breaking point that replaced single-person authority with the elected Steering Council ([PEP 8016](https://github.com/python/peps/blob/11c90dd248b4d144a8ded297c40d14685087730f/peps/pep-8016.rst)).

---

## Part 4: Interpretation — Governance Dynamics

Bringing Parts 1 to 3 together reveals a two-tier governance system that balances broad ideation with strict gatekeeping:

1. **Where decision-making power actually sits:** While PEP 1 grants every community member the right to propose a PEP—and **149** new authors entered during the Steering Council era alone (Part 2.2)—actual gatekeeping power is concentrated in three quality gates: (a) securing a **Core Developer Sponsor** before a draft is even numbered (Part 1.1), (b) surviving peer critique from a tight-knit core group where the **top 10 authors** alone account for **26.5%** of all PEP credits (Part 2.2), and (c) winning formal pronouncement from the **five-member Steering Council** or its Delegate (PEP 13).
2. **Openness in practice vs. documentation:** The process is genuinely open at the *ideation* stage (`372` distinct authors, `54.6%` of whom wrote a single PEP), yet selective at the *acceptance* gate: **31.4%** of decided proposals fail (`131` rejected, `75` withdrawn). Moreover, withdrawn PEPs take a median of **609.0 days** compared to **106.5 days** for accepted PEPs (Part 2.2), showing that the primary failure mode for contested ideas is often attrition—stalling in `Draft` until the author gives up—rather than an immediate council veto.
3. **Why the process changed and whether the data shifted as intended:** As traced in Part 3, PEP 572 exposed the fragility of concentrating final authority in a single BDFL: without a formal voting or legitimacy mechanism, controversial decisions created unsustainable personal pressure. Replacing the BDFL with an elected five-member Steering Council in February 2019 (PEP 8016) distributed accountability across a recurring release-cadence election cycle. In the data, median decision times actually **dropped from 178.0 days** in the BDFL era **to 124.0 days** under the Steering Council, while **149** new authors joined—demonstrating that collective governance eliminated the single-person bottleneck without slowing down language evolution.
