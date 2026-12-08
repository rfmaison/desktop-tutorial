#!/usr/bin/env python3
"""Chat with the Happy Hive Assistant (Muslim EduHive Sdn Bhd) and its specialists.

The agents and environment are defined in agents/ and environments/ and
created once with `ant apply` (see README.md). This script only starts and
drives sessions, so the agent is never re-created on each run.

Usage:
    python team_agent.py                          # new chat
    python team_agent.py --upload notes.xlsx       # new chat with files attached
    python team_agent.py --session sesn_...        # resume an earlier chat
    python team_agent.py --ask "Tulis iklan jawatan guru tadika untuk cawangan Bangi"
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parent
LOCK_FILE = ROOT / "claude-lock.json"
LEAD_KEY = "./agents/team-lead.md"
ENV_KEY = "./environments/team.yaml"
OUTPUTS_DIR = ROOT / "outputs"
BRAND_PROFILE = ROOT / "company" / "brand-profile.md"
BRAND_CACHE = ROOT / ".brand-profile-upload.json"  # avoids re-uploading an unchanged profile
# Set to your workspace ID if your API key is not in the Default workspace.
WORKSPACE = os.environ.get("ANTHROPIC_WORKSPACE", "default")

DIM, BOLD, CYAN, YELLOW, RED, RESET = "\033[2m", "\033[1m", "\033[36m", "\033[33m", "\033[31m", "\033[0m"


def load_ids() -> tuple[str, str]:
    """Read the agent and environment IDs that `ant apply` wrote to claude-lock.json."""
    agent_id = os.environ.get("TEAM_AGENT_ID")
    env_id = os.environ.get("TEAM_ENV_ID")
    if not (agent_id and env_id):
        if not LOCK_FILE.exists():
            sys.exit(
                "claude-lock.json not found. Create the agents first:\n"
                "  ant apply agents/team-lead.md environments/team.yaml\n"
                "(or set TEAM_AGENT_ID and TEAM_ENV_ID)."
            )
        resources = json.loads(LOCK_FILE.read_text())["resources"]
        agent_id = agent_id or resources[LEAD_KEY]["id"]
        env_id = env_id or resources[ENV_KEY]["id"]
    return agent_id, env_id


def upload_files(client: anthropic.Anthropic, paths: list[str]) -> list[dict]:
    """Upload local files and return session resources that mount them under /mnt/session/uploads/."""
    resources = []
    for p in paths:
        path = Path(p).expanduser()
        with path.open("rb") as f:
            uploaded = client.beta.files.upload(file=f)
        resources.append({"type": "file", "file_id": uploaded.id, "mount_path": f"/{path.name}"})
        print(f"{DIM}Uploaded {path.name} -> /mnt/session/uploads/{path.name}{RESET}")
    return resources


def brand_profile_resource(client: anthropic.Anthropic) -> dict:
    """Mount company/brand-profile.md at /mnt/session/uploads/company/brand-profile.md.

    The profile is uploaded again only when its contents change.
    """
    data = BRAND_PROFILE.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    cache = json.loads(BRAND_CACHE.read_text()) if BRAND_CACHE.exists() else {}
    file_id = cache.get("file_id") if cache.get("sha256") == digest else None
    if file_id is None:
        file_id = client.beta.files.upload(file=("brand-profile.md", data, "text/markdown")).id
        BRAND_CACHE.write_text(json.dumps({"sha256": digest, "file_id": file_id}))
    return {"type": "file", "file_id": file_id, "mount_path": "/company/brand-profile.md"}


def approve(event) -> bool:
    """Ask the person at the terminal whether a paused tool call may run."""
    who = getattr(event, "session_thread_id", None)
    print(f"\n{YELLOW}Approval needed{' (from a specialist)' if who else ''}: {event.name}{RESET}")
    print(f"{DIM}{json.dumps(event.input, indent=2)[:2000]}{RESET}")
    try:
        return input("Allow this tool call? [y/N] ").strip().lower() in ("y", "yes")
    except EOFError:
        return False  # no one to ask: deny


def run_turn(client: anthropic.Anthropic, session_id: str, text: str) -> None:
    """Send one message and stream the team's work until the Lead has finished its answer."""
    seen: set[str] = set()
    open_runs: set[str] = set()
    thread_names: dict[str, str] = {}
    sent = False

    for attempt in range(4):  # reconnect if the stream drops
        try:
            with client.beta.sessions.events.stream(session_id=session_id) as stream:
                if not sent:
                    client.beta.sessions.events.send(
                        session_id=session_id,
                        events=[{"type": "user.message", "content": [{"type": "text", "text": text}]}],
                    )
                    sent = True
                    history = []
                else:
                    # Reconnected: replay this turn's events we missed (deduped by ID),
                    # i.e. everything after our latest user.message.
                    history = list(client.beta.sessions.events.list(session_id=session_id))
                    starts = [i for i, e in enumerate(history) if e.type == "user.message"]
                    history = history[starts[-1] + 1:] if starts else history
                for event in _chain(history, stream):
                    if event.id in seen:
                        continue
                    seen.add(event.id)
                    if handle_event(client, session_id, event, open_runs, thread_names):
                        print()
                        return
            return
        except (anthropic.APIConnectionError, anthropic.APITimeoutError) as err:
            print(f"\n{DIM}Stream dropped ({err.__class__.__name__}); reconnecting...{RESET}")
    print(f"{RED}Could not reconnect. Resume later with --session {session_id}{RESET}")


def _chain(history, stream):
    yield from history
    yield from stream


def handle_event(client, session_id, event, open_runs, thread_names) -> bool:
    """Print or answer one event. Returns True when the turn is finished."""
    t = event.type
    if t == "agent.message":
        for block in event.content:
            if block.type == "text":
                print(block.text, end="", flush=True)
    elif t == "session.thread_created":
        thread_names[event.session_thread_id] = event.agent_name
        if not getattr(event, "workflow_run_id", None):
            print(f"\n{CYAN}-> {event.agent_name} is on it{RESET}", flush=True)
    elif t == "agent.thread_message_received":
        print(f"\n{CYAN}<- {event.from_agent_name or thread_names.get(event.from_session_thread_id, 'A specialist')} reported back{RESET}", flush=True)
    elif t == "workflow_run.created":
        open_runs.add(event.workflow_run_id)
        print(f"\n{CYAN}== Started a batch workflow run: {event.name}{RESET}", flush=True)
    elif t == "workflow_run.status_ended":
        open_runs.discard(event.workflow_run_id)
        print(f"\n{CYAN}== Workflow run finished ({event.result.type}){RESET}", flush=True)
    elif t in ("agent.tool_use", "agent.mcp_tool_use") and getattr(event, "evaluated_permission", None) == "ask":
        result = "allow" if approve(event) else "deny"
        try:
            client.beta.sessions.events.send(
                session_id=session_id,
                events=[{"type": "user.tool_confirmation", "tool_use_id": event.id, "result": result}],
            )
        except anthropic.BadRequestError as err:  # e.g. the thread was archived meanwhile
            print(f"{DIM}Answer refused: {err.message}{RESET}")
    elif t == "session.error":
        msg = getattr(getattr(event, "error", None), "message", None) or "unknown error"
        print(f"\n{RED}[error] {msg}{RESET}")
    elif t == "session.status_idle":
        reason = event.stop_reason.type
        if reason == "end_turn" and not open_runs:
            return True
        if reason == "budget_reached":
            print(f"\n{RED}Session budget reached. Raise it with:\n"
                  f"  ant beta:sessions update --session-id {session_id} "
                  f"--budget '{{type: limit, max_list_cost: {{amount: \"5000\", currency: USD}}}}'{RESET}")
            return True
        if reason == "retries_exhausted":
            print(f"\n{RED}The agent stopped after repeated errors. Send another message to let it continue.{RESET}")
            return True
        # requires_action: approvals are answered as they arrive; keep streaming.
    elif t == "session.status_terminated":
        print(f"\n{RED}Session terminated.{RESET}")
        return True
    return False


def download_outputs(client: anthropic.Anthropic, session_id: str) -> None:
    """Save everything the team wrote to /mnt/session/outputs/ into ./outputs/<session>/."""
    dest = OUTPUTS_DIR / session_id
    files = client.beta.files.list(scope_id=session_id, betas=["managed-agents-2026-04-01"])
    count = 0
    for f in files:
        dest.mkdir(parents=True, exist_ok=True)
        client.beta.files.download(f.id).write_to_file(dest / f.filename)
        print(f"  saved {dest / f.filename}")
        count += 1
    if not count:
        print("  No output files yet (it can take a few seconds after a turn ends).")


HELP = """Commands:
  /files   download files the team created to ./outputs/<session>/
  /help    show this help
  /quit    leave (the session is kept; resume it with --session)
Anything else is sent to the Happy Hive Assistant."""


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with the Happy Hive AI team.")
    parser.add_argument("--session", help="resume an existing session ID")
    parser.add_argument("--upload", nargs="*", default=[], help="files to attach to a new session")
    parser.add_argument("--budget", type=float, default=10.0, help="spend cap in USD for a new session (default 10)")
    parser.add_argument("--ask", help="send one message, print the answer and exit")
    parser.add_argument("--title", default="Happy Hive chat", help="title for a new session")
    args = parser.parse_args()

    client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY or an `ant auth login` profile

    if args.session:
        session_id = args.session
        if args.upload:
            print(f"{YELLOW}--upload only applies to new sessions; ignoring it.{RESET}")
    else:
        agent_id, env_id = load_ids()
        session = client.beta.sessions.create(
            agent=agent_id,
            environment_id=env_id,
            title=args.title,
            resources=[brand_profile_resource(client), *upload_files(client, args.upload)],
            budget={"type": "limit", "max_list_cost": {"amount": str(round(args.budget * 100)), "currency": "USD"}},
        )
        session_id = session.id

    print(f"{BOLD}Session {session_id}{RESET}")
    print(f"{DIM}Watch live: https://platform.claude.com/workspaces/{WORKSPACE}/sessions/{session_id}{RESET}")

    if args.ask:
        run_turn(client, session_id, args.ask)
        download_outputs(client, session_id)
        return

    print(HELP)
    while True:
        try:
            text = input(f"\n{BOLD}you>{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            text = "/quit"
        if not text:
            continue
        if text == "/quit":
            print(f"Bye. Resume with: python team_agent.py --session {session_id}")
            return
        if text == "/help":
            print(HELP)
            continue
        if text == "/files":
            download_outputs(client, session_id)
            continue
        print(f"{BOLD}team>{RESET} ", end="", flush=True)
        try:
            run_turn(client, session_id, text)
        except KeyboardInterrupt:
            client.beta.sessions.events.send(session_id=session_id, events=[{"type": "user.interrupt"}])
            print(f"\n{YELLOW}Interrupted.{RESET}")


if __name__ == "__main__":
    main()
