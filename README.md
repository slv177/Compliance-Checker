[English](README.en.md) | Русский

Проект для лучшего понимания работы с LLM.

Мы создаем систему проверки договоров формальным требованиям. Каждое требование называется клаузула.  Их три - законом какой страны регулируется договор, минимальный лимит ответственности, GDPR.

Работаем с pdf договором в папке data. Этот pdf проходит по шагам:
- retriever, для разбития договора на чанки, хранения их в vectorstore, подбора релевантных чанков. подбор выполняется в цикле, по одному прогону для каждой клаузулы.
- presence, детектор наличия клаузулы. Сравнивает чанки договора с облаком эталонных формулировок (reference_clauses.py) по косинусной близости эмбеддингов: если максимальная близость ниже порога - клаузулы в договоре нет. Это защита от галлюцинаций: без нее extractor "находил" клаузулу там, где ее нет.
- extractor, для приведения к структуре "клауза" -> "точная цитата из договора, по смыслу связанная с клаузой" 
- checker, который выносит вердикт, соответствует ли договор клаузе. Вердикт presence имеет право вето: если детектор говорит "клаузулы нет", checker не может поставить "соответствует".
- reporter, который собирает итоговый отчет. Секции с вердиктами и цитатами собирает код, а не LLM - критичные факты нельзя отдавать на пересказ модели. LLM пишет только резюме и рекомендации.

Добавлен один tool, чтоб сравнить суммы по лимиту ответственности - мы не доверяем llm математические операции.

LLM работает на AWS Bedrock - Claude Haiku 4.5 через ChatBedrockConverse. Эмбеддинги пока на OpenAI (text-embedding-3-small).

Оценка качества
- eval.py прогоняет систему по 5 размеченным договорам в data (разметка в ground_truth.json) и считает precision / recall / f1.
- Позитивный класс - нарушение: пропустить нарушение хуже, чем поднять ложную тревогу, поэтому главная метрика - recall.
- Текущий результат: precision = recall = f1 = 1.0. Набор маленький (15 проверок), так что это не "идеальная система", а "на этом наборе ошибок нет".
- Прогон асинхронный (asyncio.gather + ainvoke), договоры проверяются параллельно - примерно в 3 раза быстрее последовательного.

Как запустить
(если кто-то захочет повторить 😊) 
  - pip install -r requirements.txt
  - cp .env.example .env + вписать ключ OpenAI (нужен для эмбеддингов)
  - aws configure + доступ к Bedrock в us-east-1 (нужен для LLM)
  - python run.py - проверка одного договора
  - python eval.py - метрики по всем пяти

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

## Пример работы

Вход: `data/sample_contract.pdf` — есть применимое право и лимит 5M, GDPR-клаузулы нет (специально).

Детектор наличия:

```python
{'applicable_law': True, 'responsibility_limit': True, 'data_protection': False}
```

<details>
<summary>Отчёт системы (кликни, чтобы развернуть)</summary>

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
