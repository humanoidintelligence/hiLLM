"""hiLLM command-line entry point.

    hillm list                      registered checkpoints
    hillm show NAME                 one entry as YAML
    hillm serve NAME [--engine vllm|sglang] [--dry-run] [-- ENGINE_ARGS...]
                                    exec the engine (default vLLM) with the entry's flags
    hillm check NAME [--base-url]   probe a running endpoint (/v1/models)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import List, Optional

import yaml

from hillm import __version__
from hillm.engines import build_engine_command, exec_engine, resolve_engine
from hillm.launcher import ServeOptions, format_command
from hillm.registry import get_entry, load_registry


def _extra_dirs(args: argparse.Namespace) -> List[Path]:
    dirs = [Path(d) for d in (args.config_dir or [])]
    env = os.environ.get("HILLM_CONFIG_DIR")
    if env:
        dirs.extend(Path(p) for p in env.split(os.pathsep) if p)
    return dirs


def cmd_list(args: argparse.Namespace) -> int:
    reg = load_registry(_extra_dirs(args))
    rows = [("NAME", "FAMILY", "OUTPUT", "WEIGHTS", "ENGINES", "RECIPE")]
    for e in sorted(reg.values(), key=lambda e: (e.family, e.name)):
        engines = ",".join(e.engines())
        rows.append((e.name, e.family, e.output, e.weights.status, engines, e.recipe or "-"))
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    for r in rows:
        print("  ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip())
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    entry = get_entry(args.name, _extra_dirs(args))
    data = entry.model_dump(mode="json", exclude_none=True)
    data["engines"] = entry.engines()
    print(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), end="")
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    entry = get_entry(args.name, _extra_dirs(args))
    engine = resolve_engine(args.engine)
    opts = ServeOptions(
        host=args.host,
        port=args.port,
        model_path=args.model_path,
        served_model_name=args.served_model_name,
        tensor_parallel_size=args.tensor_parallel_size,
        max_model_len=args.max_model_len,
        gpu_memory_utilization=args.gpu_memory_utilization,
        max_num_seqs=args.max_num_seqs,
        api_key=os.environ.get("HILLM_API_KEY"),
        extra_args=list(args.vllm_args or []),
    )
    cmd = build_engine_command(entry, opts, engine)
    if entry.weights.status == "unreleased" and not args.model_path:
        print(
            f"warning: {entry.name}: upstream weights are marked unreleased; "
            "pass --model-path if you have them locally",
            file=sys.stderr,
        )
    print(format_command(cmd), file=sys.stderr)
    if args.dry_run:
        return 0
    exec_engine(cmd, engine)
    return 0  # unreachable


def cmd_check(args: argparse.Namespace) -> int:
    entry = get_entry(args.name, _extra_dirs(args))
    served = args.served_model_name or entry.name
    url = args.base_url.rstrip("/") + "/models"
    req = urllib.request.Request(url)
    key = os.environ.get("HILLM_API_KEY")
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    try:
        with urllib.request.urlopen(req, timeout=args.timeout) as resp:
            body = json.load(resp)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        print(f"FAIL {url}: {exc}", file=sys.stderr)
        return 1
    ids = [m.get("id") for m in body.get("data", [])]
    if served not in ids:
        print(f"FAIL {url}: model {served!r} not served (got {ids})", file=sys.stderr)
        return 1
    print(f"OK {url}: {served}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hillm", description="hiLLM: serve robot LLM agents behind OpenAI endpoints."
    )
    parser.add_argument("--version", action="version", version=f"hillm {__version__}")
    parser.add_argument(
        "--config-dir",
        action="append",
        help="extra directory of *.yaml model configs (repeatable; also $HILLM_CONFIG_DIR)",
    )
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("list", help="list registered checkpoints")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("show", help="print one registry entry")
    p.add_argument("name")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("serve", help="launch a serving engine for a registered checkpoint")
    p.add_argument("name")
    p.add_argument(
        "--engine",
        help="serving engine: vllm (default) or sglang; also $HILLM_ENGINE",
    )
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--model-path", help="local weights directory (default: the HF repo id)")
    p.add_argument("--served-model-name", help="name on the endpoint (default: registry name)")
    p.add_argument("--tensor-parallel-size", type=int)
    p.add_argument("--max-model-len", type=int)
    p.add_argument("--gpu-memory-utilization", type=float)
    p.add_argument(
        "--max-num-seqs", type=int, help="max concurrent sequences (SGLang: --max-running-requests)"
    )
    p.add_argument("--dry-run", action="store_true", help="print the engine command and exit")
    p.set_defaults(func=cmd_serve)

    p = sub.add_parser("check", help="probe a running endpoint for a checkpoint")
    p.add_argument("name")
    p.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    p.add_argument("--served-model-name")
    p.add_argument("--timeout", type=float, default=5.0)
    p.set_defaults(func=cmd_check)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    argv = list(sys.argv[1:] if argv is None else argv)
    vllm_args: List[str] = []
    if "--" in argv:  # everything after `--` is passed to the engine verbatim
        i = argv.index("--")
        argv, vllm_args = argv[:i], argv[i + 1 :]
    args = parser.parse_args(argv)
    args.vllm_args = vllm_args
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except (KeyError, ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
