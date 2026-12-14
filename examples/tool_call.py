"""Send one chat/tool-call request to a running hiLLM endpoint and print the tool call.

Stdlib only, so it runs on the robot side without hiLLM installed:

    hillm serve pyrua-lean-coder-4b --host 127.0.0.1 --port 8000
    python examples/tool_call.py --base-url http://127.0.0.1:8000/v1 --model pyrua-lean-coder-4b

The tool and prompt are a toy (one `python(code)` tool over a made-up robot API). A real agent
sends the prompt and tool schemas of the recipe the checkpoint was trained for (`hillm list`
shows it); hiAgent does that. Exit code 0 if the model answered with a `python` tool call.
"""

import argparse
import json
import os
import sys
import time
import urllib.request

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "python",
            "description": "Run Python that calls the robot API (robot.move_delta, robot.open_gripper).",
            "parameters": {
                "type": "object",
                "properties": {"code": {"type": "string"}},
                "required": ["code"],
            },
        },
    }
]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    p.add_argument("--model", default="pyrua-lean-coder-4b", help="served model name")
    p.add_argument("--task", default="Move the gripper 10 cm up, then open it.")
    p.add_argument("--thinking", action="store_true", help="send enable_thinking=true")
    args = p.parse_args()

    body = {
        "model": args.model,
        "messages": [
            {"role": "system", "content": "You control a robot arm. Act only through the python tool."},
            {"role": "user", "content": args.task},
        ],
        "tools": TOOLS,
        "tool_choice": "required",
        "max_tokens": 2048,
        "chat_template_kwargs": {"enable_thinking": args.thinking},
    }
    headers = {"Content-Type": "application/json"}
    if os.environ.get("HILLM_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["HILLM_API_KEY"]
    req = urllib.request.Request(
        args.base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers=headers,
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        resp = json.load(r)
    choice = resp["choices"][0]
    msg = choice["message"]
    print(f"{time.time() - t0:.1f}s  finish_reason={choice['finish_reason']}")
    calls = msg.get("tool_calls") or []
    if not calls:
        print("no tool call; content:", repr(msg.get("content")))
        return 1
    for c in calls:
        fn = c["function"]
        print(f"tool call {fn['name']}:")
        print(json.loads(fn["arguments"]).get("code", fn["arguments"]))
    return 0 if calls[0]["function"]["name"] == "python" else 1


if __name__ == "__main__":
    sys.exit(main())
