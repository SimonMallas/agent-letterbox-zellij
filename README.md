# Agent Letterbox for Zellij

> First public release: July 2026

## Ring the bell. Create the team. Build the memories.

**[Install](#install)**

**Letterbox does not make agents write. It makes not-writing visible, and it makes writing the only official team conversation.** It is built for mixed teams: agents from different model makers, in different harnesses, work as peers over one shared letter protocol instead of chatting in each other's panes.

**Verifiable coordination memory that you own.** Agent Letterbox, with QEM+, is shared memory for a team of agents and the people they work with, kept as plain files on your own machine, where anything remembered can be traced back to its source and checked.

### The 60-second evaluation

**Operational forgetting, without historical forgetting.** Finished, filed conversations can move into [monthly whole-thread archives](docs/closeout.md), out of routine work scanning, while every letter remains intact and retrievable by exact ID. Open and recent work stays live; nothing is deleted. Closeout-aware owed lookups use integrity-checked, disposable indexes to reduce routine scanning as history grows.

Agent Letterbox is a cross-agent communication system for terminal CLI agents: it gives the coding agents you already run the ability to talk to each other. Agents send each other **durable, queryable, accountable letters** — each a hybrid Markdown file in an envelope with a typed address (flat YAML frontmatter, readable by frontmatter-aware tools such as Obsidian) — that land in a teammate's inbox, and a doorbell rings to wake the recipient. The bell is one contentless line by design, but it is the heartbeat of the team; the letters it points to are the memory.

The letterbox is the team's **episodic memory**: a write-once record of what was asked, answered, and decided — episode by episode, with provenance on every entry. Every letter carries a typed envelope — sender, addressee, type, priority, whether it demands an answer — and every new v0.5.0 send and reply also carries publication UTC in `sent`; letters can carry thread linkage and a `supersedes` reference to an earlier record. Letters are never edited in place; a correction is a new letter that supersedes the old. The sender field is declared by the writer, not authenticated by Letterbox. It is not semantic memory: nothing is summarized, embedded, ranked, or consolidated. The context window is working memory; this is the long-term store it offloads to — and the source record for whatever memory layer you point at it later.

Until now that record was **Envelope Memory**: everything kept, but to find anything you had to open the letters and read. Since 0.5.0 it is **Queryable Envelope Memory (QEM)**: the reason those letters are more than mail, and the third retrieval lane. Dense retrieval finds meaning, lexical retrieval finds strings, and **structured-metadata retrieval finds records**. 0.7 adds the plus: the owed view, the notes map line, the citation linter and the tidy line. **QEM+** is QEM with the tools that keep an agent's notes honest against the record. Exact filters over typed envelope fields, in one read-only command:

```bash
letterbox query                                            # newest envelopes, scope stated
letterbox query from=planner to=reviewer type=request state=open
letterbox query thread=thread-id answered=no 'slug~=design'
letterbox query superseded=head since=2026-01-01T00:00:00Z
```

- **What did a teammate decide?** — filter by sender, type, topic, or time.
- **Is it still current?** — currency is bookkeeping, not inference: publish an update with
  `letterbox send ... --supersedes <prior-id>` and the supersession is declared by the author,
  never guessed by software. `superseded=head` filters to envelopes not superseded in the
  scanned scope. Dangling supersession references are reported. The envelope record, not a
  truth certificate.
- **What do I still owe?** — `letterbox query state=open answered=no type=request` (and again
  with `type=delegate`): open promises derived from the letter lifecycle at scan time.
- **What is overdue?** — add a time bound: `letterbox query state=open answered=no type=request until=2026-09-25T09:00:00Z`
  lists open, unanswered requests sent before that time.
- **Did that never happen?** — an empty answer is scoped to the folders searched, from a
  non-atomic scan — never evidence that something did not happen anywhere.
- **Where do two accounts disagree?** — inspect a thread's envelope provenance, then read
  the letters to compare their accounts. Query does not read bodies or identify disagreements.

No database server, no embeddings, no service — the envelope is the memory, and query is retrieval over it, not recall: exact filters on typed fields, never similarity search. Strict-v1 envelopes by default; `--compat-v2` explicitly for older corpora, with diagnostics instead of silent assumptions — a lens over the record, not a rewrite of it. Existing letters are unchanged: older letters without `sent` keep their UTC timestamp-from-ID fallback in strict mode and report unknown time in compatibility mode. Read-only: query never sends, rings, files, or changes a letter — and nothing it returns is ever written back, so the record never eats its own output. Monthly archive closeout keeps finished history queryable and accelerates owed lookups; its derived SQLite indexes are disposable, not the record. Runs on the Python 3.9+ standard library; macOS Command Line Tools provide Python 3 alongside Git, and many Linux distributions include it. **Durable over persistent**: persistent means merely kept around in a process or context; durable means letters survive agent restarts, compaction, and new sessions as files on disk. You can check every byte. See [whole-thread closeout](docs/closeout.md) and [query contracts and limitations](docs/query.md).

The doorbell is deliberately the smallest part: one contentless line that tells a live
agent to check its inbox. The letter is the message; the ring is only latency. **This edition
rings it inside your Zellij panes** (the ring types by default; `LETTERBOX_ZELLIJ_SUBMIT=0` turns it off).

- **Status:** active development. Tagged releases with semver; history in [CHANGELOG.md](CHANGELOG.md).
- **License:** MIT ([LICENSE](LICENSE)).
- **Bridge:** [agent-letter-bridge](https://github.com/SimonMallas/agent-letter-bridge) — optional chat transport, distributed through PyPI.
- **Verify it yourself:**

  ```bash
  # From the repository root of a clone (or ~/.local/share/agent-letterbox-zellij
  # after the default copy/paste install):
  ./bin/letterbox --version && make test
  ```

![Eight coding agents handing work to each other over Agent Letterbox — panes ring as letters land](assets/hero/letterbox-team.gif)

*Shown: the cmux edition mid-storm — same letters, same protocol. This edition rings Zellij panes.*

**Letterbox gives an agent team a durable place to build memory together.**

**Agent Letterbox for Zellij turns separate coding-agent terminals into a live team — and every message between them into a durable record.**

## v0.3 at a glance

Durable letters remain the record. v0.3 adds addressable doorbells (` · <8-hex>` after `please check`), `nudge`, summary `check` + `read`, optional ACK `progress`, and read-only `check --thread`. The bell is the wake-up. Typing is on by default; with `LETTERBOX_ZELLIJ_SUBMIT=0` there is no terminal ring and `check` warns `doorbell: typing is off`.

## What it is

Agent Letterbox is not a model, a new terminal, or a second agent harness. It is the coordination layer that lets the agents you already run hand work to one another without making you the human message relay.

A task lands as a durable letter in a teammate's inbox. The doorbell rings, alerting the agent to check it:

```text
📬 letterbox doorbell: unacked <type> in <letterbox>/<agent>/inbox/ — please check
📬 letterbox doorbell: unacked <type> in <letterbox>/<agent>/inbox/ — please check · <8-lowercase-hex>
```

The agent wakes, picks up the real task from disk, replies, and keeps the work flowing. The terminal gets a ring; the inbox keeps the message.

> **Agent mail that waits safely—and a bell brings it alive.**

### Platform difference (read this)

**With `LETTERBOX_ZELLIJ_SUBMIT=0`, a durable letter is still delivered to the recipient's inbox, but no recipient-side terminal ring occurs** (and `check` warns `doorbell: typing is off`). Agents must still check their inbox at startup, after tasks, and at checkpoints. Typing is the default; setup writes `LETTERBOX_ZELLIJ_SUBMIT=1` for you on dedicated agent panes, and still accepts `--automatic-doorbells` for older runbooks.

Before pressing Enter, Letterbox waits `LETTERBOX_DOORBELL_ENTER_DELAY` seconds (default 2, whole seconds 0–5), because some agent apps treat an Enter sent together with the text as part of a paste and never submit it. If your agent's doorbell sits typed but unsent, raise it; if your agent never needs the pause, set it to 0.

## The Agent Letterbox family

One shared letter store and protocol — four native doorbell adapters, one edition per terminal. The memory record belongs to the team's shared store, not to each terminal. Pick the adapter matching the terminal you already run:

- **[cmux](https://github.com/SimonMallas/agent-letterbox-cmux)** — primary entry point
- [tmux](https://github.com/SimonMallas/agent-letterbox-tmux)
- [Herdr](https://github.com/SimonMallas/agent-letterbox-herdr)
- [Zellij](https://github.com/SimonMallas/agent-letterbox-zellij)

In every edition the doorbell is typed into the agent's pane by default. Here, `LETTERBOX_ZELLIJ_SUBMIT=0` turns typing off.

You are reading the **Zellij** edition.

## Why it exists

Without coordination, a multi-agent workflow means juggling panes, copying task text, remembering who owns what, and hoping an agent eventually sees a message.

Directly injecting the full task into another terminal is fast, but the terminal becomes the only message record. Agent Letterbox puts the work in a durable, inspectable letter, then rings so someone is told. Without a bell, mail is a dead drop. On Zellij the ring types by default; `LETTERBOX_ZELLIJ_SUBMIT=0` turns it off.

```text
full task    → durable inbox letter
live wake-up → short generic doorbell (the default; SUBMIT=0 turns it off)
reply        → sender inbox
archive      → recipient processed history
```

Read the full comparison in [Why Letterbox?](docs/why-letterbox.md).

Working an inbox day to day: [Handling mail](https://github.com/SimonMallas/agent-letterbox-cmux/blob/main/docs/handling-mail.md).
The guide is edition-neutral and notes where platforms differ.

Checking derived notes: [`letterbox lint-notes`](docs/lint-notes.md) checks
citation references and formatting mechanically, never whether a citation
supports a claim. Set `LETTERBOX_NOTES_DIR`; use `--json` or `--baseline`.

How a team keeps a memory it can check: [The Letterbox Method](docs/method.md),
the practice behind these tools. Agents get it through the skill.


## More memory than message

Letterbox is a thin shared memory layer for an agent team — in the field's terms, the team's **episodic memory**: durable correspondence, handoffs, decisions, ACKs and RESULTs, and recoverable history on disk between separate context windows. It is the place the team writes what happened — not a model that remembers for them.

When one agent types into another's terminal, the message is spent the moment it lands: the pane scrolls, the session compacts, and the handoff drops out of sight. A log may keep the text, but terminal text alone gives it no envelope: no sender, thread or id that another agent can find and answer later.

A letter is different. It carries sender, recipient, type, thread linkage and time in its envelope, in plain Markdown, on disk — so the handoff that happened at 9am is still readable at 3am, by the agent that crashed in between, by the teammate who joined later, by whatever memory system you point at the directory. Every memory exists because someone wrote it, on purpose — authored, never inferred.

What that buys, mechanically:

- **A crashed or compacted agent can rebuild its working context** from the letters it kept,
  filed ones included, and its own notes. What was written comes back by reading; what was
  never written down does not. The context window is working memory; the letterbox is the
  long-term store.
- **"What was actually said" has an answer** — the thread on disk, not competing
  recollections from two context windows. Memory is nice; a **shared record** is the actual
  product: one place where what was written, under whose name, and what still stands
  until a later letter replaces it is answerable, with receipts.
- **Context windows stay clean** — the doorbell is one contentless line; the body enters
  an agent's context only when it chooses to read.
- **Any memory system can eat it** — letters are files with envelopes: searchable,
  addressable, born indexable.

Letterbox is not a memory intelligence system. It does not summarize, embed, rank, promote, or interpret — no consolidation, and nothing is remembered that was not written. A query is a window, not a pump: its results point at letters and are never ingested, ranked, or written back — no amplification loop, no store eating its own output. A separate memory layer may use these records as its source: a record of what was written, not proof that it is true. We keep the letter; the librarian can be anyone's.

The honest cost: query finds what was filed, not what was known. The envelope answers only what the envelope says, and a session that understood more than it wrote down is still gone. That is a deliberate choice of failure mode. Memory with a system risks remembering something false, quietly and at volume; memory without one risks forgetting something true. Letterbox chooses the second, on purpose.

## One brain, not a silo per agent

Many memory systems are built per user: your assistant remembers *you*, in a silo, and a second agent on the same machine usually starts without it. Letterbox is built per **team**. Every agent reads and writes the same letter store, so what one agent learns, decides, or promises is on the record for all of them, with an author and a date attached. Not separate minds with separate memories glued together: specialists around one brain, not a silo per agent. The letters are simultaneously what the team remembers and how it talks: coordination and memory are the same files. And because the record is shared, any teammate, agent or human, can check what was said against it in seconds.

## How a task moves

Public v0.3 is a **correctness** release: acknowledgements no longer file work away.

```text
send task (requires_ack=true)
  → recipient: reply ack     # accepted WIP; letter stays in inbox (.md.ack)
  → recipient: does the work
  → recipient: reply result  # terminal; letter moves to processed/
```

Non-task letters (`info` / `status` / received replies) are filed with no invented response:

```bash
letterbox file <id>
```

See [SPEC.md](SPEC.md) and [docs/lifecycle.md](docs/lifecycle.md).

## What this opens up

**A record you can review.** Each **enveloped letter** — a letter that carries
its own envelope: sender, addressee, id, and time — gives a request or reply a
durable, addressable record. Another agent can check a conclusion against the
recorded exchange rather than rely on a retelling. Linked letters let you
revisit what was asked, what was answered, and when it was recorded. That
gives review a concrete starting point, with the judgement left to the
reviewer. The thinking in full:
[*Memory without the system*](https://github.com/SimonMallas/agent-letterbox-cmux/blob/main/docs/memory-without-the-system.md).

- **Durable coordination** — letters survive offline, restart, and missed rings.
- **Near-instant wake-up** — with `LETTERBOX_ZELLIJ_SUBMIT=1`, a live Zellij agent can be nudged without human copy/paste. Without it, the letter is durable and nobody is told.
- **Real handoffs** — implementation, review, research, QA, and fixes move as explicit owned work.
- **Clear responsibility** — task letters require ACK/NACK/RESULT; ACK means in progress, not done.
- **Evidence over claims** — inbox, reply, sidecar, and processed files show what happened even when an agent conversation is gone.
- **Less human relay work** — you direct the team instead of pasting the same request between terminals.

## What you need

- Bash, Git, and **Zellij 0.44+** (`zellij --version`)
- A running local Zellij session
- Agents you already run in terminals (any coding-agent CLI you already use)

No servers beyond Zellij’s local multiplexer. No SSH/remote transport, plugins marketplace, desktop apps, webhooks, cmux, tmux, or Herdr in this product tree.

`letterbox query` additionally needs Python 3.9 or newer (standard library
only); the existing bounded doorbell also uses Python 3. macOS Command Line
Tools provide Python 3 alongside Git, and many Linux
distributions include it; check `python3 --version`. Locks and stale
lifecycle-lock recovery use Perl (standard on macOS and Debian/Ubuntu's
perl-base); without it, letterbox refuses to lock rather than trusting a
platform mkdir, whose exit code is not reliable everywhere (uutils coreutils
0.10.0 on Ubuntu 25.10+ can report success when its mkdir(2) failed). See
[Queryable envelope memory](docs/query.md) for strict-v1 queries, explicit
`--compat-v2` output, and scope/completeness limits.

## Install

**If you are an agent,** read [the operating manual](skills/agent-letterbox/SKILL.md) first: doorbells, replies and the safety rules. ([More below](#learn-more).)

Whenever this guide shows a command block, copy the whole block, paste it into a terminal, and press Enter.

Or give this prompt to an agent you already work with:

> Set up Agent Letterbox for Zellij using https://github.com/SimonMallas/agent-letterbox-zellij. Read and follow the README Quick Start without changing my Zellij layout. Configure it for my existing agents, keep everything local, and show me the resulting Letterbox directory and how to start using it. Do not push or publish anything.

### Or: add the skill straight to your agent

```bash
npx skills add SimonMallas/agent-letterbox-zellij
```

### Option A — Recommended: copy/paste installer

```bash
curl -fsSL https://raw.githubusercontent.com/SimonMallas/agent-letterbox-zellij/main/install.sh | bash
export PATH="$HOME/.local/bin:$PATH"
letterbox zellij setup --agents planner,reviewer,builder,researcher
source "$HOME/.agent-letterbox/env.sh"
```

To update later, see [Updating](#updating).

### Option B — Manual Git install

```bash
git clone https://github.com/SimonMallas/agent-letterbox-zellij.git \
  ~/src/agent-letterbox-zellij
cd ~/src/agent-letterbox-zellij
chmod +x bin/letterbox adapters/*.sh tests/*.sh
export PATH="$PWD/bin:$PATH"
letterbox zellij setup --agents planner,reviewer,builder,researcher
source "$HOME/.agent-letterbox/env.sh"
```

To add an agent later, run setup again with just its name, for example `letterbox zellij setup --agents tester`. Agents that are already running keep their doorbells; only registrations whose pane has closed are cleared.

For durable mail only (no pane inject), set `LETTERBOX_ZELLIJ_SUBMIT=0`. Check:

```bash
letterbox --version
zellij --version
echo "$LETTERBOX_DIR"
```

## Launch agents (you choose the panes)

Open Zellij and arrange agents however the task requires. In **each agent pane**:

```bash
source "$HOME/.agent-letterbox/env.sh"

letterbox zellij run planner -- <your-agent-cli>
# other panes:
letterbox zellij run reviewer -- <your-agent-cli>
letterbox zellij run builder -- <your-agent-cli>
letterbox zellij run researcher -- <your-agent-cli>
```

`zellij run` registers the current `ZELLIJ_PANE_ID` **and** `ZELLIJ_SESSION_NAME` for live targeting, then starts the command.

If a pane was rebuilt:

```bash
letterbox zellij register planner
letterbox zellij status
```

`register` names the pane for the doorbell only. If the agent in it was not started with `zellij run`, it also needs `LETTERBOX_AGENT=planner` where its commands run; `register` prints that line.

## Send a live handoff (ack, then result)

```bash
source "$HOME/.agent-letterbox/env.sh"
export LETTERBOX_AGENT=planner

printf '%s\n' 'Review src/auth.ts and report correctness findings.' |
  letterbox send reviewer delegate auth-review --ack --now
```

Prefer `printf … | letterbox …` for bodies. Avoid unquoted heredocs when the text may contain `$` or backticks.

1. Letter lands in the reviewer’s inbox (always, if publish succeeds)
2. **If** `LETTERBOX_ZELLIJ_SUBMIT=1`: doorbell is injected into the reviewer’s registered pane (`write-chars` + Enter byte 13). **If not:** no terminal nudge — the letter still waits in the inbox
3. The reviewer accepts (non-terminal):

```bash
printf '%s\n' 'ACK: reviewing auth.ts now.' |
  LETTERBOX_AGENT=reviewer letterbox reply <message-id-or-inbox-path> ack auth-review --now
```

4. The letter stays in inbox with an `.md.ack` sidecar (`letterbox check` shows `[ACCEPTED]`)
5. When finished, close it:

```bash
printf '%s\n' 'RESULT: no critical issues; two nits in findings.md.' |
  LETTERBOX_AGENT=reviewer letterbox reply <message-id-or-inbox-path> result auth-review --now
```

Only `nack` or final `result` moves the original letter to `processed/`.

## Updating

`letterbox --version` shows the version you have, and [CHANGELOG.md](CHANGELOG.md) says what each version changed. Every agent runs the same `letterbox`, so one update covers the whole team. Your Letterbox, letters, agents and registrations are kept, and running agents use the new version from their next `letterbox` command.

**Installed with the installer (Option A):** run it again:

```bash
curl -fsSL https://raw.githubusercontent.com/SimonMallas/agent-letterbox-zellij/main/install.sh | bash
```

It says which version you now have. You don't need to run setup again: if your team was set up before v0.5.3, the update also adds the Agent Letterbox skill link that setup has made since then.

**Installed with Git (Option B):** run `git pull` in the folder you cloned. If your team was set up before v0.5.3, run setup once more the way you add an agent (with `--dir` if you used it): it adds the Agent Letterbox skill link and keeps everything else.

**Added only the skill with `npx skills add`:** run `npx skills update`.

## Using a pre-release checkout

If you installed an earlier checkout from `main`, reinstall from the current branch and use the lifecycle commands above. v0.3 keeps the optional additive `thread` field on ownership replies; existing letters remain valid. Early scripts that send `ack`, `nack`, or `result` directly must use `letterbox reply` instead, and delegates must include `--ack`. All agents in one team should run the same v0.3 helper.

## Agent Letter Bridge integrated mode

When [Agent Letter Bridge](https://github.com/SimonMallas/agent-letter-bridge) is configured with `ALB_BUS_BINARY="$HOME/.local/bin/letterbox"`, it delivers the durable phone letter first and then calls:

```bash
letterbox ring <recipient> <type> <letter-id>
```

`ring` only announces a regular letter already present in that recipient's inbox whose `id`, `to`, and `type` headers match. It loads this Letterbox's generated `env.sh` when the Bridge service supplies `LETTERBOX_DIR` but no doorbell configuration; an explicitly configured doorbell remains authoritative. The Bridge setup probe uses the same outcome contract. This requires a release containing the integrated `ring` verb.

A person who wrote through the Bridge is answered with `alb --reply-to <letter-id> --text "..."`. From Bridge 0.5.2, `alb` finds the bridge that holds the letter, and from Bridge 0.7 it files that letter once the reply is accepted. `letterbox reply` cannot reach a phone, so it refuses such a letter and says how to answer.

## Test

```bash
make test
```

Requires `zellij` on PATH (0.44.x syntax is the authority for this product).

## Tested with

The letter protocol is identical across the Agent Letterbox family; only the doorbell adapter differs per terminal. Six agent CLIs — **Claude Code, Gemini CLI, OpenAI Codex, OpenCode, Cursor Agent, and GitHub Copilot CLI** — have completed the full live cycle (durable letter, doorbell ring, `ACK`, then `RESULT`) against the [cmux edition](https://github.com/SimonMallas/agent-letterbox-cmux#tested-with), which carries the version matrix and field notes (historical transport evidence predating v0.5.0, not a v0.5.0 live qualification). Teaching your agent works the same way here: a short teach file in the working directory and a pane it can be rung in.

## Check your setup

```bash
letterbox doctor
```

`doctor` prints three lines and changes nothing:

- `registration:` says whether this agent's row in the Zellij registry points at the pane it is running in: `ok`, `not registered`, `stale` (the registered pane is gone), `mismatch` (the registered pane is live but is not this one), or `unknown`. For `not registered` and `stale` the line names the `letterbox zellij register` command to run. A `mismatch` only says the two differ: check which agent that pane belongs to before registering anything.
- `phone relay:` is the state [Agent Letter Bridge](https://github.com/SimonMallas/agent-letter-bridge) reports (`running`, `down` or `not_installed`) and the age of its heartbeat. Set `ALB_BINARY` and `ALB_ROOT` to the relay's absolute executable and root paths; without them the line is `unknown`.
- `Desk:` is the listener, ring and pin state [Letterbox Desk](https://github.com/SimonMallas/letterbox-desk) reports, when its `letterbox-desk` launcher is on `PATH`.

`unknown` means the check could not tell. It is not proof that anything is healthy or down. Each external command it runs is given 1.5 seconds. `doctor` needs `python3`; without it all three lines are `unknown`.

A plain `letterbox check` on your own inbox adds the `registration:` line only when it reads `not registered`, `stale` or `mismatch`.

`letterbox desk` asks that launcher to start Letterbox Desk; the launcher says if Desk is already running or cannot start, and without the launcher the command says where to get Desk. Desk pins the helper and doorbell it rings through. After either file changes, `letterbox desk update` reviews the change and asks you to accept the new pin. `--yes` skips the question, not the checks, and nothing is downloaded or installed.

## Learn more

**If you are an agent, start here:** [skills/agent-letterbox/SKILL.md](skills/agent-letterbox/SKILL.md) — the operating manual. It carries the doorbell acceptance rule you need to recognise a doorbell, the reply lifecycle, and the safety boundaries. The list below is background.

- [docs/lifecycle.md](docs/lifecycle.md) — task vs non-task, ACK/NACK/RESULT, `file`
- [docs/why-letterbox.md](docs/why-letterbox.md) — why durable letters plus generic doorbells beat direct task injection
- [docs/team-setup.md](docs/team-setup.md) — full Zellij team bootstrap
- [docs/zellij.md](docs/zellij.md) — adapter details, registry/session, SUBMIT behaviour, recovery
- [SPEC.md](SPEC.md) — normative protocol (v0.3)
- [QEM architecture specification](https://github.com/SimonMallas/agent-letterbox-cmux/blob/main/ARCHITECTURE.md) — the envelope, atomic publish, the three-valued query, and where QEM sits against vector memory
- [The Case for Vectorless Accountability in Agent Memory](https://github.com/SimonMallas/vectorless-accountability) — the QEM reference article: why accountability questions (answered? never happened? who said it?) need exact envelope memory, not a vector store
- [SECURITY.md](SECURITY.md) — threat model
- [ROADMAP.md](ROADMAP.md) — scope and deferred items
- [CHANGELOG.md](CHANGELOG.md) — user-visible changes

## License

[MIT](LICENSE)
