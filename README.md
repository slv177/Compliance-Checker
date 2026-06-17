Проект для лучшего понимания работы с LLM.

Мы создаем систему проверки договоров формальным требованиям. Каждое требование называется клаузула.  Их три - законом какой страны регулируется договор, минимальный лимит ответственности, GDPR.

Работаем с pdf договором в папке data. Этот pdf проходит по шагам:
- retriever, для разбития договора на чанки, хранения их в vectorstore, подбора релевантных чанков. подбор выполняется в цикле, по одному прогону для каждой клаузулы.
- extractor, для приведения к структуре "клауза" -> "точная цитата из договора, по смыслу связанная с клаузой" 
- checker, который выносит вердикт, соответствует ли договор клаузе.
- reporter, который формирует человекопонятный текст на основании checker'ов.

Добавлен один tool, чтоб сравнить суммы по лимиту ответственности - мы не доверяем llm математические операции.

Как запустить
(если кто-то захочет повторить 😊) 
  - pip install -r requirements.txt
  - cp .env.example .env + вписать ключ
  - python run.py

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        extractor(extractor)
        checker(checker)
        retriever(retriever)
        reporter(reporter)
        __end__([<p>__end__</p>]):::last
        __start__ --> retriever;
        checker --> reporter;
        extractor --> checker;
        retriever --> extractor;
        reporter --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc
`````