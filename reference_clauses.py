"""Эталонные примеры клаузул для детекта НАЛИЧИЯ пункта через близость к облаку.
Это РЕФЕРЕНСНЫЕ ДАННЫЕ (не логика): по несколько реальных формулировок на каждый
clause_type, разные юрисдикции/стили. Из них строится "облако" эмбеддингов класса,
и чанк договора проверяется на близость к облаку.
"""

REFERENCE = {
    "applicable_law": [
        "This Agreement shall be governed by and construed in accordance with the laws of Switzerland.",
        "This contract is governed by the laws of England and Wales, and the parties submit to the exclusive jurisdiction of the English courts.",
        "The validity, interpretation and performance of this Agreement shall be governed by the laws of the State of New York.",
        "Any dispute arising out of this Agreement shall be subject to the laws of the Federal Republic of Germany.",
        "This Agreement and any non-contractual obligations arising from it shall be governed by Swiss substantive law, excluding its conflict-of-law rules.",
        "The governing law of this contract is the law of Singapore, and disputes shall be resolved in the courts of Singapore.",
        "Cet accord est régi par le droit français et relève de la compétence exclusive des tribunaux de Paris.",
    ],
    "responsibility_limit": [
        "The total liability of the Reinsurer under this Agreement shall not exceed USD 5,000,000 in the aggregate.",
        "In no event shall either party's aggregate liability exceed the total premiums paid under this treaty.",
        "The Reinsurer's maximum liability per occurrence is limited to EUR 10,000,000.",
        "Liability of the parties is capped at the amount of fees paid in the twelve months preceding the claim.",
        "Notwithstanding anything to the contrary, the aggregate liability of the Reinsurer shall be limited to CHF 2,500,000 per treaty year.",
        "The maximum amount recoverable under this Agreement shall in no circumstances exceed the limit of indemnity stated in the Schedule.",
        "Each party's total liability arising out of or in connection with this Agreement shall not exceed GBP 1,000,000.",
    ],
    "data_protection": [
        "The parties shall process all personal data in accordance with the General Data Protection Regulation (EU) 2016/679 (GDPR).",
        "Each party shall comply with applicable data protection and privacy laws when handling personal information under this Agreement.",
        "The Processor shall implement appropriate technical and organisational measures to ensure the security of personal data.",
        "Personal data shall be processed only for the purposes set out herein and in compliance with the GDPR and local data protection legislation.",
        "The parties agree to act as independent controllers and to safeguard personal data in line with Regulation (EU) 2016/679.",
        "Any transfer of personal data outside the EEA shall be subject to appropriate safeguards as required by data protection law.",
        "The Reinsurer warrants that it maintains a data protection programme consistent with GDPR requirements and industry standards.",
    ],
}
