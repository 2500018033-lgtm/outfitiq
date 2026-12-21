import json
def pretty_json(value):
    return json.dumps(value,ensure_ascii=False,indent=2)
def moneyless_date(value):
    return str(value)[:19]
