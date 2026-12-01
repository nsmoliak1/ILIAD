"""ILIAD on the TDC ADMET dataset set by DATASET in config.py.

Run with:
    python main.py                                      # four LLM iterations, then the submission
    python main.py reproduce                            # rebuild the submission, no API call
    python main.py run --replay runs/<dataset>/<run>    # re-run saved hypotheses, no API call

A dataset key after `run` or `reproduce` overrides DATASET, e.g. `python main.py run herg`.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import config  # noqa: E402
import config_llm  # noqa: E402
from iliad import data, endpoints, submission  # noqa: E402
from iliad.descriptors.cache import DescriptorCache  # noqa: E402
from iliad.layout import RunLayout  # noqa: E402
from iliad.llm.author import llm_author, replay_author  # noqa: E402
from iliad.llm.client import LLMClient, LLMSettings  # noqa: E402
from iliad.loop import run_session  # noqa: E402

logger = logging.getLogger("iliad")


def main(argv: list[str] | None = None) -> int:
    """Parse the command line and run it; returns the exit code."""
    args = _parser().parse_args(argv)
    args.command = args.command or "run"
    try:
        endpoint = endpoints.get(args.endpoint or config.DATASET)
    except KeyError as exc:
        print(exc.args[0])
        return 1
    client = None
    if args.command == "run" and not args.replay:
        client = LLMClient(LLMSettings(
            base_url=config_llm.BASE_URL, model=config_llm.MODEL, key_file=Path(config_llm.KEY_FILE),
            max_tokens=config_llm.MAX_TOKENS, temperature=config_llm.TEMPERATURE, thinking=config_llm.THINKING,
            effort=config_llm.EFFORT, system=config_llm.SYSTEM,
        ))
        try:
            client.key()
        except RuntimeError as exc:
            print(exc)
            return 1
        if not args.yes and not _confirm(endpoint.name, client.settings):
            return 1

    _configure_threads()
    layout = RunLayout.new(config.RUNS_DIR, endpoint.name, "reproduce" if args.command == "reproduce" else "")
    _configure_logging(layout.root / "run.log")
    logger.info("Starting the ILIAD in-silico experimentation on %s (%s, scored by %s). Outputs to %s",
                endpoint.name, endpoint.task, endpoint.metric_key, layout.root)
    try:
        _execute(args, endpoint, layout, client)
    except Exception:
        logger.exception("The run stopped with an error. Anything finished before it is still in %s", layout.root)
        return 1
    logger.info("Thanks for using ILIAD.")
    return 0


def _execute(
    args: argparse.Namespace, endpoint: endpoints.Endpoint, layout: RunLayout, client: LLMClient | None
) -> None:
    group = data.load_group(config.DATA_DIR)
    cache = DescriptorCache(config.CACHE_DIR, endpoint.name) if config.CACHE_DIR else None

    if args.command == "reproduce":
        card_path = Path(args.card) if args.card else _latest_submitted_card(endpoint.name)
        cards = [json.loads(line) for line in card_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        _write_settings(layout, endpoint.name, {"command": "reproduce", "card": str(card_path)})
        submission.run(endpoint, group, cache, cards, layout.submission)
        logger.info("Finished. Submission in %s", layout.submission)
        return

    if client is None:
        author = replay_author(Path(args.replay))
        logger.info("Replaying the hypotheses from %s (no API call)", args.replay)
        _write_settings(layout, endpoint.name, {"command": "run", "replay": str(args.replay)})
    else:
        s = client.settings
        author = llm_author(client, layout, config_llm.MAX_INPUT_TOKENS)
        _write_settings(layout, endpoint.name, {"command": "run", "llm": {
            "base_url": s.base_url, "model": s.model, "max_tokens": s.max_tokens, "temperature": s.temperature,
            "thinking": s.thinking, "effort": s.effort, "system": s.system,
        }})
    submit_cards = run_session(endpoint, group, cache, layout, author)
    submission.run(endpoint, group, cache, submit_cards, layout.submission)
    logger.info("Finished. Runs in %s", layout.root)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python main.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.set_defaults(endpoint=None, replay=None, yes=False, card=None)
    commands = parser.add_subparsers(dest="command")
    run = commands.add_parser("run", help="run the four LLM iterations, then the submission")
    run.add_argument("endpoint", nargs="?", help="dataset key (default: DATASET in config.py)")
    run.add_argument("--replay", metavar="RUN_DIR",
                     help="reuse the hypotheses of an earlier run instead of calling the LLM")
    run.add_argument("--yes", action="store_true", help="do not ask for confirmation before calling the LLM")
    reproduce = commands.add_parser("reproduce", help="rebuild the submission from a saved SUBMIT hypothesis")
    reproduce.add_argument("endpoint", nargs="?", help="dataset key (default: DATASET in config.py)")
    reproduce.add_argument("--card",
                           help="hypothesis file (default: the newest submitted hypothesis in results/, then runs/)")
    return parser


def _latest_submitted_card(endpoint: str) -> Path:
    for root in (config.RESULTS_DIR, config.RUNS_DIR):
        folder = Path(root) / endpoint
        #note runs/ holds one timestamped folder per run, results/ one submission per endpoint: both depths count
        found = sorted(folder.glob("*/submission/card.ndjson")) or sorted(folder.glob("submission/card.ndjson"))
        if found:
            return found[-1]
    raise FileNotFoundError(
        f"Could not find a submitted hypothesis for {endpoint} in {config.RESULTS_DIR} or {config.RUNS_DIR}. "
        "Point to one with --card."
    )


def _confirm(endpoint: str, settings: LLMSettings) -> bool:
    print(f"\nILIAD is about to run on {endpoint}.\n"
          f"  Model:       {settings.model} ({settings.base_url})\n"
          f"  Calls:       4 paid LLM calls, one per iteration (up to 8 if a reply needs a retry)\n"
          f"  Output cap:  {settings.max_tokens:,} tokens per call\n")
    print("Confirm? [y/N] ", end="", flush=True)
    try:
        answer = input().strip().lower()
    except EOFError:
        answer = ""
        print()
    if answer == "y":
        print("Stand by for ILIAD\n")
        return True
    print("No API call made")
    return False


def _write_settings(layout: RunLayout, endpoint: str, extra: dict) -> None:
    from importlib.metadata import version

    packages = ["rdkit", "mordred", "catboost", "scikit-learn", "numpy", "pandas", "scipy", "PyTDC", "anthropic"]
    payload = {"endpoint": endpoint, **extra, "python": sys.version.split()[0],
               "packages": {name: version(name) for name in packages}}
    (layout.root / "config.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")


def _configure_threads() -> None:
    if config.THREADS:
        from threadpoolctl import threadpool_limits

        threadpool_limits(limits=config.THREADS)


def _configure_logging(log_file: Path) -> None:
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s", "%H:%M:%S")
    handlers: list[logging.Handler] = [logging.StreamHandler(), logging.FileHandler(log_file, encoding="utf-8")]
    for handler in handlers:
        handler.setFormatter(formatter)
    logging.basicConfig(level=config.LOG_LEVEL, handlers=handlers, force=True)
    logging.getLogger("rdkit").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


if __name__ == "__main__":
    raise SystemExit(main())
