import json
from pathlib import Path
from implement_multi_step_reasoning_in_code.core import run_troubleshooting

def serialize(result):
    payload = dict(result.__dict__)
    payload["status"] = result.status.value
    return payload

def main():
    normal, unresolved = run_troubleshooting()
    output = {"normal": serialize(normal), "unresolved": serialize(unresolved)}
    print(json.dumps(output, indent=2))
    base = Path(__file__).resolve().parents[1] / "traces"
    base.mkdir(exist_ok=True)
    for name, payload in output.items():
        (base / f"{name}.json").write_text(json.dumps(payload, indent=2) + "\\n")

if __name__ == "__main__":
    main()
