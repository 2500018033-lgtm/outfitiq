from engine.knowledge_base import RULES

def _condition_matches(condition, facts):
    parts = [part.strip() for part in condition.split(" AND ")]
    for part in parts:
        if "=" not in part:
            return False
        key, expected = [x.strip() for x in part.split("=",1)]
        actual = facts.get(key)
        if expected == "TRUE":
            if actual not in (True,"TRUE","True",1):
                return False
        elif actual != expected:
            return False
    return True

def forward_chain(initial_facts, rules=None):
    """Forward chaining sederhana: aturan dievaluasi berulang sampai tidak ada fakta baru."""
    rules = rules if rules is not None else RULES
    facts = dict(initial_facts)
    trace = []
    fired = set()
    changed = True
    while changed:
        changed = False
        for rule in rules:
            code = rule["kode"]
            if code in fired:
                continue
            if _condition_matches(rule["if"], facts):
                key, value = rule["then"].split("=",1)
                key, value = key.strip(), value.strip()
                old_value = facts.get(key)
                facts[key] = value
                fired.add(code)
                trace.append({"kode":code,"if":rule["if"],"then":rule["then"],
                              "status":"TERPENUHI","fakta_baru":f"{key} = {value}"})
                if old_value != value:
                    changed = True
    for rule in rules:
        if rule["kode"] not in fired:
            trace.append({"kode":rule["kode"],"if":rule["if"],"then":rule["then"],
                          "status":"TIDAK TERPENUHI","fakta_baru":"-"})
    return facts, trace
