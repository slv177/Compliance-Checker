import json
from graph import app
from config import REQUIRED_RULES
import asyncio

ground_truth = json.load(open("data/ground_truth.json"))


RULE_KEYS = ["applicable_law", "responsibility_limit", "data_protection"]
#             REQUIRED_RULES[0]   REQUIRED_RULES[1]       REQUIRED_RULES[2]

async def make_prediction():

    async def predict_one(filename, expected):
        result = await app.ainvoke({"pdf_path": f"data/{filename}"})
        predicted = {key: res.passed for key, res in zip(RULE_KEYS, result["results"])}
        return (filename, {"эталон": expected, "предсказано": predicted})

    corutine_items = [predict_one(fn, exp) for fn, exp in ground_truth.items()]
    pairs = await asyncio.gather(*corutine_items)

    prediction = dict(pairs)

    return prediction


def indicatiors_are_correct(indicators: dict)-> bool:
    result = 0.0
    for indicator in indicators:
        result += indicators[indicator]

    if result == 0.0:
        return True
    else:
        return False

async def main():
    tp, fp, tn, fn = 0.0, 0.0, 0.0, 0.0
    predictions_list = await make_prediction()

    for contract_name in predictions_list:
        print(contract_name)
        expected = predictions_list[contract_name]["эталон"]  # {key: bool}
        predicted = predictions_list[contract_name]["предсказано"]  # {key: bool}

        print(expected)
        print(predicted)

        for key in RULE_KEYS:
            e = expected[key]
            p = predicted[key]


            if e == False and p == False:
                tp += 1
                print(e, p)
            elif e == True and p == False:
                fp += 1
                print(e, p)
            elif e == False and p == True:
                fn += 1
                print(e, p)
            else : # true true
                tn += 1
                print(e, p)

    print(f"tp = {tp}, fp = {fp}, tn = {tn}, fn = {fn}")

    precision = tp / (tp + fp)
    recall = tp / (tp + fn)
    f1 = (2 * precision * recall) / (precision + recall)

    print(f"precision = {precision}, recall = {recall}, f1 = {f1}")

if __name__ == "__main__":
    asyncio.run(main())







