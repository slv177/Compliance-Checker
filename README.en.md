English | [Русский](README.md)

A project for getting a better understanding of how to work with LLMs.

We are building a system that checks contracts against formal requirements. Each requirement is called a clause.  There are three of them - which country's law governs the contract, a minimum liability limit, GDPR.

We work with a pdf contract in the data folder. The pdf goes through these steps:
- retriever, splits the contract into chunks, stores them in a vectorstore, picks the relevant ones. The search runs in a loop, one pass per clause.
- presence, a clause-presence detector. Compares the contract chunks against a cloud of reference clause wordings (reference_clauses.py) by cosine similarity of embeddings: if the maximum similarity is below a threshold - the clause is not in the contract. This is a guard against hallucinations: without it the extractor "found" clauses where there were none.
- extractor, converts the text into the structure "clause" -> "exact quote from the contract related to that clause" 
- checker, gives a verdict on whether the contract complies with each clause. The presence verdict has veto power: if the detector says "the clause is absent", the checker cannot say "compliant".
- reporter, assembles the final report. The sections with verdicts and quotes are built by code, not by the LLM - critical facts must not be handed to the model to retell. The LLM only writes the summary and recommendations.

There is one tool to compare the liability limit amounts - we don't trust LLMs with math.

The LLM runs on AWS Bedrock - Claude Haiku 4.5 via ChatBedrockConverse. Embeddings are still on OpenAI (text-embedding-3-small).

Evaluation
- eval.py runs the system over 5 labeled contracts in data (labels in ground_truth.json) and computes precision / recall / f1.
- The positive class is a violation: missing a violation is worse than a false alarm, so the key metric is recall.
- Current result: precision = recall = f1 = 1.0. The set is small (15 checks), so this is not "a perfect system" but "no errors on this set".
- The run is async (asyncio.gather + ainvoke), contracts are checked in parallel - roughly 3x faster than sequential.

How to run
(in case anyone wants to reproduce 😊) 
  - pip install -r requirements.txt
  - cp .env.example .env + put in your OpenAI key (needed for embeddings)
  - aws configure + Bedrock access in us-east-1 (needed for the LLM)
  - python run.py - check a single contract
  - python eval.py - metrics over all five

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        extractor(extractor)
        presence(presence)
        checker(checker)
        retriever(retriever)
        reporter(reporter)
        check_liability_limit[[check_liability_limit]]:::tool
        __end__([<p>__end__</p>]):::last
        __start__ --> retriever;
        retriever --> presence;
        presence --> extractor;
        extractor --> checker;
        checker --> reporter;
        reporter --> __end__;
        checker -.->|tool| check_liability_limit;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
        classDef tool fill:#fff7e6,stroke-dasharray: 5 5
```

## Example

Input: `data/sample_contract.pdf` — has governing law and a 5M liability limit, no GDPR clause (on purpose).

Presence detector:

```python
{'applicable_law': True, 'responsibility_limit': True, 'data_protection': False}
```

<details>
<summary>System report (click to expand)</summary>

### Contract Compliance Report

**Result: 2 of 3 requirements met**

---

##### Applicable Law (Governing Law)

**Verdict:** ✅ PASSED

**Assessment:** The contract clearly specifies that it shall be governed by and construed in accordance with the laws of Switzerland, with exclusive jurisdiction of the courts of Zurich

**Contract quote:**
> "This Agreement shall be governed by and construed in accordance with the laws of Switzerland, and the parties submit to the exclusive jurisdiction of the courts of Zurich."

---

##### Liability Limit

**Verdict:** ✅ PASSED

**Assessment:** The contract defines a total liability limit of USD 5,000,000, which exceeds the minimum required threshold of USD 1,000,000

**Contract quote:**
> "The total liability of the Reinsurer under this Agreement shall not exceed USD 5,000,000 (five"

---

##### Data Protection / GDPR

**Verdict:** ❌ FAILED

**Assessment:** No data protection or GDPR clause was found in the extracted contract clauses provided

*Clause not found in the contract.*

---

#### Summary & Recommendations

**Summary:**
The contract demonstrates strong compliance in governing law and liability provisions; however, it contains a critical gap in data protection requirements. Given the applicability of GDPR to Swiss operations and cross-border data flows, this omission presents significant legal and operational risk.

**Recommendations:**
1. **Immediately add a comprehensive Data Protection clause** that explicitly addresses GDPR compliance, including data processing roles (controller/processor), lawful basis for processing, data subject rights, and breach notification procedures aligned with GDPR Article 33 timelines.
2. **Include a Data Processing Addendum (DPA)** as a binding schedule to the contract, specifying technical and organizational security measures, sub-processor authorization, and data transfer mechanisms (such as Standard Contractual Clauses if transfers occur outside the EEA).
3. **Conduct a data audit** to identify all personal data flows under this contract and ensure appropriate legal mechanisms are in place before contract execution.

</details>
