# Team Agent: one AI assistant for your whole team

This project sets up a team of Claude agents that anyone on your team can talk to. The **Team Lead** (Claude Opus 5.5) answers questions and plans the work. It hands substantial jobs to **11 specialists** (Claude Sonnet 5.5), checks what they produce, and gives you the combined result, including files such as DOCX, XLSX, PPTX, CSV, charts and code.

| Specialist | What to ask it for |
|---|---|
| Engineering | code, code review, debugging, system design, tests, runbooks, post-mortems |
| Sales | account and call briefs, outreach emails, objection handling, proposals, deal and pipeline reviews |
| Marketing | campaign plans, blog posts, ad and landing-page copy, social posts, SEO outlines, performance reports |
| Customer Support | ticket replies, ticket triage, knowledge-base articles, escalation summaries |
| People & HR | job descriptions, interview kits, onboarding plans, policies, review drafts, org plans |
| Finance | budgets, forecasts, variance analysis, P&L and cash summaries, unit economics, reconciliation |
| Operations | SOPs, project plans, status reports, vendor comparisons, risk registers, meeting minutes |
| Product | PRDs, user stories, RICE prioritisation, sprint plans, research synthesis, release notes |
| Legal | first-pass contract and NDA review, compliance checklists, policy summaries (not legal advice) |
| Data Analyst | data cleaning, metrics, trends, charts, SQL |
| Writer & Editor | announcements, memos, reports, slide decks, translation, editing |

The agents run on **Claude Managed Agents** (beta). Anthropic hosts the agent loop and a private sandbox for each chat, where the agents can run code and create files. Billing is per token plus session runtime ($0.08/hour). Each chat has a spend cap (default $10). Session history is kept until you delete it.

## Layout

```
agents/team-lead.md        # coordinator: its system prompt plus the list of specialists it can call
agents/<specialist>.md     # one file per specialist: model, tools, system prompt
environments/team.yaml     # the sandbox the agents run in
team_agent.py              # terminal chat client your team uses
claude-lock.json           # written by `ant apply`; commit it
```

## Setup (once)

1. Install the Anthropic CLI (`ant`, version 1.40.0 or later) and the Python SDK. On macOS:

   ```bash
   brew install anthropics/tap/ant
   ```

   On Linux, download a release from github.com/anthropics/anthropic-cli/releases. Then install the SDK:

   ```bash
   pip install -r requirements.txt
   ```

2. Sign in. You need a Claude Console account, which is separate from claude.ai. Alternatively, set `ANTHROPIC_API_KEY`.

   ```bash
   ant auth login
   ```

3. Preview what will be created, then create the agents and the environment:

   ```bash
   ant apply --dry-run agents/team-lead.md environments/team.yaml
   ```

   ```bash
   ant apply agents/team-lead.md environments/team.yaml
   ```

   This also creates every specialist that the Team Lead lists. The IDs are recorded in `claude-lock.json`; commit that file.

## Use it

```bash
python team_agent.py
```

```bash
python team_agent.py --upload sales_q3.csv contract.pdf
```

```bash
python team_agent.py --ask "Write a job description for a senior backend engineer"
```

```bash
python team_agent.py --session sesn_...
```

The four commands start a chat, start one with files attached (the agents see them under `/mnt/session/uploads/`), ask a single question, and resume an earlier chat.

In a chat, type `/files` to download everything the team created to `./outputs/<session>/`. Ctrl+C interrupts the agents, and `/quit` leaves (you can resume later). Each chat prints a Console link where you can watch every agent work live.

Example requests:
- "Plan the launch of our new mobile app: PRD, marketing campaign, support FAQ and a launch budget." The Lead runs Product, Marketing, Support and Finance in parallel and merges the results.
- "Here are 60 support tickets (tickets.csv). Triage them and draft replies." The Lead starts a batch workflow run.
- "Review this NDA and list the risky clauses." (Legal)

## Changing the team

Edit a file in `agents/`, then run `ant apply agents/team-lead.md environments/team.yaml` again. Each agent gets a new version, and new chats use it. To add a specialist, create `agents/<name>.md` (copy an existing one) and add `- ./<name>.md` to `predefined_agents` in `team-lead.md`. The team can have at most 20 specialists.

**Web access is off.** The agents work only from what you paste or upload. To let them research online, set `web_search` and `web_fetch` to `enabled: true` in the agents that need it. Then either list the allowed sites under `networking.allowed_hosts` in `environments/team.yaml`, or set `networking.type: unrestricted`. Unrestricted gives the sandbox full internet access, so keep secrets out of uploads if you choose it.

**Connecting company tools** (Slack, Google Drive, Jira, HubSpot, GitHub and others) works through MCP servers. Add them to an agent's `mcp_servers`, and store their credentials in a vault.

**Cost controls.** Use `--budget` to set the cap for each chat. Workflow runs (batch jobs over many items) use more tokens. To turn them off, set `workflows: {type: disabled}` in `team-lead.md`. To lower specialist cost further, switch their `model` to `claude-haiku-5-5`.
