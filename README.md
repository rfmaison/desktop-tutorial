# Happy Hive AI Team: Muslim EduHive Sdn Bhd

An AI assistant for the whole Happy Hive team: directors, principals, teachers, ustazah, therapists, admin and marketing. You talk to the **Happy Hive Assistant** (Claude Opus 5.5) in Bahasa Melayu or English. It answers quick questions itself, hands bigger jobs to **9 specialist agents** (Claude Sonnet 5.5), checks their work, and gives you the result, often as ready-to-use files (DOCX, XLSX, PPTX, PDF, charts).

| Specialist | Example requests |
|---|---|
| Curriculum & Teaching | "Rancangan pengajaran mingguan tema 'Haiwan Ciptaan Allah' untuk kelas 5 tahun", Iqra' and doa activities, worksheets, assessment checklists |
| Parent Relations & Admissions | WhatsApp replies to enquiries, admissions follow-ups, welcome packs, circulars, newsletters, complaint replies |
| Marketing & Social Media | intake-season campaigns, monthly content calendars, Instagram/TikTok scripts, ads, flyers, Google review replies |
| Child Development & Therapy Support | progress reports from teacher notes, report cards, individual goals, home activities (drafts for the therapist to review) |
| People & Teacher Development | job ads for teachers, caregivers and ustazah; interview kits; onboarding; training modules; rosters; appraisals |
| Finance & Fees | fee schedules, arrears tracking, branch budgets and P&L, cash flow, break-even for a new branch |
| Operations & Compliance | SOPs (pick-up, illness, incidents, fire drills), JKM/KPM inspection checklists, halal weekly menus, branch-opening plans |
| Data & Reports | enrolment, attendance, enquiry conversion, fee collection, branch comparisons, dashboards |
| Writer, Translator & Designer | official letters, certificates, graduation and majlis khatam Iqra' programmes, emcee scripts, slides, BM/English translation |

Built-in safeguards for an Islamic childcare business:
- **Islamic content:** verses, hadith and doa must come with their source and are marked for the ustazah to check.
- **Children's privacy:** drafts use first names only, and nothing about a child goes into public content without parental consent (PDPA 2010).
- **No diagnosis:** therapy documents are drafts for the therapist to review.
- **No unauthorised commitments:** the agents won't promise discounts, refunds or places in class.
- **Regulation:** licensing and staffing points are flagged for checking with JKM, KPM or the relevant authority.

## Fill in the brand profile first

`company/brand-profile.md` is the agents' only source of facts about Muslim EduHive and Happy Hive. I drafted it from public listings (branches at Mutiara Heights, Bangi and Petaling Utama, Taman OUG; taska, preschool and therapy services; a parent app). Fill in every `<placeholder>` and check every **[CONFIRM]** line: branches, programmes and fees, contacts, brand colours and voice. The chat client attaches this file to every new chat automatically, so updates take effect in the next chat.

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

3. Preview, then create the agents and environment:

   ```bash
   ant apply --dry-run agents/team-lead.md environments/team.yaml
   ```

   ```bash
   ant apply agents/team-lead.md environments/team.yaml
   ```

   This creates all 9 specialists as well. Commit the `claude-lock.json` it writes.

## Use it

```bash
python team_agent.py
```

```bash
python team_agent.py --upload pemerhatian-kelas-5-tahun.xlsx
```

```bash
python team_agent.py --ask "Tulis 3 caption Instagram untuk open day intake 2027 cawangan Bangi"
```

```bash
python team_agent.py --session sesn_...
```

These commands start a chat, start one with files attached (the agents see them under `/mnt/session/uploads/`), ask a single question, and resume an earlier chat.

In a chat, `/files` downloads what the team created to `./outputs/<session>/`, Ctrl+C interrupts, and `/quit` leaves. Each chat prints a Console link where you can watch every agent work live.

Ideas to try:
- "Upload: teacher observation notes for 25 children. Write each child's end-of-year progress report in BM." This runs as a batch, one report per child.
- "Plan our 2027 intake open day at Mutiara Heights: Instagram campaign, WhatsApp follow-up messages, event programme, budget and SOP for the day."
- "Our Petaling Utama branch has 38 children and fee arrears of RM 9,400 (spreadsheet attached). Analyse it and draft polite reminder messages."
- "Draft a halal 4-week menu for the taska, for ages 2–4, with allergy notes."
- "Buat modul latihan 1 jam untuk guru baharu tentang cara mengajar doa harian melalui permainan."

## Things to know

- **Cost:** this runs on Claude Managed Agents (beta), where Anthropic hosts the agents and their sandbox. You pay per token plus $0.08/hour of chat time. Each chat has a spend cap (default USD 10; change it with `--budget`). Batch jobs over many items use more. To turn them off, set `workflows: {type: disabled}` in `agents/team-lead.md`. To cut specialist cost, switch their `model` to `claude-haiku-5-5`.
- **Data:** chat history and uploaded files are kept on Anthropic's platform until you delete them. Only upload children's and staff data you are allowed to process under PDPA and your parent agreements. Prefer first names or initials.
- **Web access is off.** The agents work only from the brand profile and what you give them. To let them research online (for example, current JKM guidelines), set `web_search` and `web_fetch` to `enabled: true` in the agents that need it. Also list the allowed sites under `networking.allowed_hosts` in `environments/team.yaml`.
- **Changing the team:** edit any file in `agents/` and run the `ant apply` command again. New chats use the new version.
- **Connecting your tools** (Google Drive, Gmail, WhatsApp Business, Canva and others) works through MCP servers added to an agent's `mcp_servers`, with credentials stored in a vault.
