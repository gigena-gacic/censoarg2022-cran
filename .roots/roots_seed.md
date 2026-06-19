Title: Live Content

Description: Fetched live

Source: https://raw.githubusercontent.com/ctmil/roots_seed/main/roots_seed.md

---

# Roots Seed - Agentic Memory Structure

> Master template for creating a development documentation and memory structure. This file defines the formatting standards, style, and population protocols.

> ⚠️ **Before using or processing this seed, ALWAYS check the latest changes of the upstream source
> [`github.com/ctmil/roots_seed`](https://github.com/ctmil/roots_seed).** This file may be a
> **distributed copy** and out of date with respect to the canonical (compare the `Version` field /
> changelog). The seed evolves — do not assume this copy is the latest. See § "Sync with the canonical upstream".

**Version:** 1.14

**Changelog:**
- **1.14** (12 June 2026) — **English becomes the canonical language of the seed** + a multilingual **glossary system** + a **language-lock**. The spec (`roots_seed.md`, `manual.md`) is now maintained in English (single evolving source). New section **Language & glossary (i18n)**: each `.roots/` deployment carries its own working language in `_meta.json.lang` (`"en"` default, `"es"`, `"fr"`, …) — **independent** of the seed's language; code/technical identifiers stay English regardless. **No-noise rule:** updating/re-distributing the seed NEVER translates or rewrites existing memory; `on-seed-process` gains step **0b** that **auto-detects** the language of an already-deployed `.roots/` and persists it (a Spanish project stays Spanish), and `on-seed-update` only refreshes the canonical `roots_seed.md` copy. New **`glossary/`** subsystem: `glossary.json` (canonical, English key + `es`/`fr` term+def + `category`/`see_also`) → `gen.py` generates `GLOSSARY.{en,es,fr}.md` tables (English primary; missing translations fall back to English, flagged). The per-module `docs/glossary.md` (domain terms, in the deployment's `lang`) is distinct from this Forest-vocabulary glossary. The `**Language**` style rows are now `lang`-driven. Does not change the `.roots/` format.
- **1.13** (08 June 2026) — New folder **`collective/`**: **permanent** memory of third-party influences/references that nourish the project (people, ideas, sites, works, organizations, books). It is the permanent counterpart of `workbench/` (ephemeral) — the difference is **permanence**; whatever in the workbench deserves to stay is **promoted** to collective. It branches inward into emergent subfolders (`code/inspiration` is not forced): for code it works as a **contrib**, for creative projects as attributed **inspiration sources**. First-class **`library/`** subfolder (annotated bibliography as a corpus + graduation to a per-book entry). Each entry carries **attribution/copyright**, **Contact** (email/phone/WhatsApp/IG) and **Media** (images/videos, local or remote) with a privacy rule. The `.roots/` as a **new writing format**: the entry is living text with a follow-up log. The **`forest-dashboard`** surfaces the collective (new **Collective** tab: families → per-project entries, with inline opening of the `.md` + **contact preview** —email/IG— **and image** per entry). Reinforcement of the directive to always check the upstream `ctmil/roots_seed`.
- **1.12** (04 June 2026) — New section **Agents and skills — importable library (on-demand)**. Two layers + base: **store** in `<repo>/.roots/{agents,skills}/` (**tracked** → versioned, evolves, copyable), **activation** in `<repo>/.claude/{agents,skills}/` (local, **not tracked** → you copy there what you want to use generally), and a cross-client **base** in `roots_seed/{agents,skills}/`. Rule: **do not preload everything** — the seed reports what exists; you import on demand. Cycle: design in the workspace's `.roots/agents/` → activate in `.claude/` and test → promote to `roots_seed/` → reference here. Forest-aware subagents by *concern* (e.g. `odoo-architect`, `bug-hunter`, `odoo-migrator`, `designer`).
- **1.11** (03 June 2026) — **`forest-dashboard`** (re-framing of the viewer with the Forest nomenclature; formerly `fleet-dashboard`). The collector reads the new axes of `forest.json` (`groves[]`/`vendors[]`/`relations[]` + `grove`/`vendor`/`kind`/`org` per Tree) and emits them in `state.json`. The view adds a **Forest map** tab (Groves → Trees → Branches with `vendor`/`kind` badges) and an **SVG graph of `relations`** (arc-diagram, edges colored by type). Rebrand: *fleet→Forest · repo→Tree · worktree→Branch*. `fleet.json` remains a symlink→`forest.json` (compat). The `state.json` contract keeps `repos[]` (Odoo port intact).
- **1.10** (02 June 2026) — **Per-domain recipes** + **full manual** + **token economy**. New folder `recipes/` with 4 applied recipes of the `.roots`/Forest model: (1) suite of Odoo extension modules (Grove=suite, Tree=module, relations=depends), (2) design forest (1 vendor-artist > N trees > designs; bridge `ai_context_md`↔`.roots`), (3) narrative/game as a **domain pack** (`working_mode: narrative`: worldbible, entries, arcs=branches, character skills ≡ AI skills), (4) token economy. Cross-cutting thesis: **3 primitives (vendor · `relations[]` · branch) are reused across N domains**. New `manual.md` (navigable front door). New section **Token economy & model benchmarking**: layer ladder L0–L3, readable **CER** formula (useful/loaded) + **FS** (if_I_read_everything/loaded) + budget tiers, internal benchmark (`journal/benchmarks.md`) and a repo of per-AI-model techniques (`skills/model-techniques.md`). Does not change the `.roots/` format.
- **1.9** (02 June 2026) — New section **Forest Model** that formalizes and promotes to canonical the `workspace` working_mode (a coordination layer above N repos, formerly a local extension). Defines the vocabulary **Roots → Forest → Grove → Tree → Branch** and a multi-axis schema: each Tree (repo) carries `grove` (primary product/suite), `also_groves` (tags of genuine co-membership), `vendor` (author/maker — **ownership** with an optional profile in `.roots/vendors/<slug>.md`), `kind` (`producto-suite`/`plataforma`/`agregador`/`external-upstream`/`seed`) and `org` (hosting). **Dependencies are modeled as edges** of a directed graph (`relations[]`: `depends-on`/`extends`/`integrates`/`relates`), NEVER as nesting or tags — golden rule: *grove = what it is · edge = what it uses · tag = also belongs to*. `forest.json` is the structured registry (rename of `fleet.json`, which remains as a symlink for compat with the `forest-dashboard`; keeps the `repos[]` array). Does not change the per-repo `.roots/` format.
- **1.8** (02 June 2026) — New section **Complementary toolkit (`scripts/` + `skills/` + `tools/`)**: systematizes that the `.roots/` memory lives on a substrate of repos and that the seed is distributed alongside tools that mount, improve and visualize it. `scripts/` (mounting/operating the fleet: `setup-module.sh`, `setupbranch.sh`, `dashboard.sh` — bare+worktrees pattern), `skills/` (a **shared** library of well-designed strategies: Odoo module merging, md→PDF reporting — distinct from the local `skills/` of each `.roots`) and `tools/` (apps; first: `forest-dashboard`, a navigable viewer that reads the `.roots` and maps to an Odoo backend). Code is **referenced**, not inlined: each element is self-contained with its README. Does not change the `.roots/` format.
- **1.7** (30 May 2026) — New **Flat mode** (simplified): `.roots/` directly at the root, no namespace, for single-source projects with few/no embedded remote sources — the common case. **Decoupling of two axes** that v1.6 conflated: the *directory layout* (`flat` vs `namespaced`) is now independent of the *context metadata* (`context_format`/`context_parsed`) — a flat repo can declare its context (e.g. Odoo 17.0, dev) in `_meta.json` without encoding it in the path (register without namespacing). New layout **decision rule**: it is defined by "do I need concurrent multi-context memory?" (embed N sources / parallel multi-version-client / migration), NOT "is it Odoo?". New **Migration mode**: a flat repo can *temporarily fork* to namespaced during a migration (e.g. `.roots/17.0/` + `.roots/19.0/` side by side) and *collapse back to flat* on the new version. `_meta.json` extended with `layout`. **Flat is the bootstrap default** — the mode question is only triggered by signals of multi-source/multi-client. Initialization script bumped to v1.7.
- **1.6** (10 May 2026) — Working modes reframed as a hybrid multi-source model. New **Context Format Registry** with per-domain structured context (Odoo as the first format: `{major}.{minor}.{infra}.{project}`). New **embedded sources** system: the client copies the `.roots/` of each source into `sources/`, with `_sources.json` as the linking manifest. **Precedence cascade** formalized: root client > embedded source > original source. **Conflict namespace** with the `source.skill_name` pattern and client overrides. **Semi-automatic promotion** of client discoveries to the original source. New section **Tool Compatibility** with a tool-agnostic philosophy, 5 main tools as a reference and merging strategies. `_meta.json` extended with `context_format`, `context_parsed`, `sources`. Initialization script updated to v1.6.
- **1.5** (30 April 2026) — New "Working modes" section with two modes: **client branch** (`.roots/{version}.{client}/`) and **source** (`.roots/{module}/`). The mode is asked of the user when processing the seed for the first time and persisted in `_meta.json.working_mode`. Updated "Base structure" with both layouts. `on-seed-process` extended with step 0 of mode detection. New merge protocol between namespaces of different clients/branches. `_meta.json` extended with the `working_mode`, `odoo_version`, `repo` fields.
- **1.4** (24 April 2026) — New `workbench/` folder for user reference materials. New section "Sync with the canonical upstream (ctmil/roots_seed)" with a version-comparison protocol and contribution rules. New section "Integration with CLAUDE.md and Claude Code (.claude/)" with a context hierarchy, no-duplication rules, a CLAUDE.md template, and a future-compatibility table. New hook `on-seed-process.md` that consolidates full bootstrap: upstream sync, distribution, CLAUDE.md verification, and workbench creation. `session-start` extended to list `workbench/` at startup.
- **1.3** (18 April 2026) — Seed distribution rule inside each `.roots/`. Each module/project carries a **local copy** of the seed that generated it, so it is self-contained and reprocessable even if extracted to another repo. New hook `on-seed-update` to re-distribute when the canonical bumps version. `session-start` now compares the local copy vs the canonical and warns if they are out of sync.
- **1.2** (18 April 2026) — Added three protocols to the seed, tool-agnostic (applicable to any AI assistant or human developer):
  - Hook `on-topic-shift`: when shifting focus mid-session to a file/system not covered by the bootstrap, re-scan `.roots/docs/` before asking for clarification or deciding.
  - Hook `on-task-done`: when completing each individual task and before reporting it, update at minimum `tasks/todo.md` + `tasks/tasks.md` + `docs/commits.md`. Conditionally `errors-log.md`, `fixes-log.md`, `decisions.md`, `notes.md`, `glossary.md`, `migrations.md`.
  - `session-start` extended: check the seed version against the agent's memory, check git state (`git branch --show-current`, `git log`, `git status`) vs `_meta.json.active_branch`, warn the human if out of sync, read `notes.md` and design docs of the current feature.
- **1.1** — Base version.

---

## Concept

The `.roots/` folder works as the project's **persistent memory**, organized to:
- Document decisions and progress
- Keep logs of errors and fixes
- Record ideas and reflections
- Track pending tasks
- Define reusable skills and workflows per module

This structure is designed to be used by **AI agents** and **human developers** alike.

---

## Working modes

**Rule:** when processing the seed for the first time in a repo, the agent determines the mode. The **default is Flat** (the simplest — `.roots/` directly). The agent only **asks** if it detects signals of a multi-source / multi-client setup (see "When flat vs namespaced?"). The mode determines whether `.roots/` carries an internal namespace and how merges behave. It is persisted in `_meta.json` (`layout` + `working_mode`) and is not asked again.

### The modes

| Mode | Layout | Namespace | When to use | Example |
|------|--------|-----------|-------------|---------|
| **Flat** (default) | `flat` | none — `.roots/` directly | Single project, few/no embedded remote sources. The common case. | `.roots/context.md`, `.roots/tasks/` |
| **Source** | `namespaced` | `.roots/{module}/` | Multi-module source repo (source of truth of several modules) | `.roots/meli_oerp/` |
| **Client branch** | `namespaced` | `.roots/{context}.{project}/` | Client branch that consumes/embeds one or more sources | `.roots/17.0.sh.acme/` |
| **Workspace** | `flat` root + `geoecon/` etc. | coordinates N repos | The `.roots/` lives in the folder that **contains** several repos and indexes/relates them (it does not document a project). | `.roots/forest.json`, `.roots/<grove>/` |

> The **Source** and **Client branch** modes are both `namespaced` and share the multi-source machinery described below (embedded sources, `_sources.json`, precedence cascade, conflict namespace, promotion). The **Flat** mode does NOT use any of that — jump to "Flat mode" if your repo is a single project. The **Workspace** mode operates *above* the repos (each with its own mode) — see "Forest Model".

### Flat mode (simplified — default)

The most common case: **one repo, one project, one memory**. `.roots/` carries the files directly, without a namespace subdirectory:

```
.roots/
├── _meta.json
├── roots_seed.md
├── context.md
├── journal/        (diary, notes, changelog)
├── tasks/          (todo, tasks)
├── debug/          (errors-log, fixes-log, migrations)
├── design/         (decisions, sketchbook)
├── docs/           (architecture, glossary, commits, ...)
├── hooks/
├── skills/
└── workbench/
```

**When to use Flat:**
- The repo is a bespoke project/product, not a source module consumed by N clients.
- You won't **embed the `.roots/` of other sources** (`sources/`) — or there are very few and you reference them by hand.
- You don't maintain **multiple versions/clients in parallel** in the same working tree.

**What Flat does NOT bring** (and doesn't need): the `{context}.{project}/` subdir, the `sources/` + `_sources.json` system, the precedence cascade, the conflict namespace. All that is machinery for multi-source; in flat it is ceremony without value.

**Context in Flat:** a flat repo **can still declare** its `context_format` / `context_parsed` in `_meta.json` (e.g. "Odoo 17.0, dev") so the agent can reason about the environment — **without** encoding it in the path. Context is *metadata*, not *layout* (see "Context Format Registry").

`_meta.json` includes `"layout": "flat"` + `"working_mode": "source"` (a flat is a source collapsed to a single project).

### When flat vs namespaced? — the rule

The layout is NOT decided by the framework ("it's Odoo → namespaced"). It is decided by **a single question: do I need to keep the memory of multiple contexts alive at the same time?**

- **No** → **Flat.** A project that evolves forward. The old version becomes history (git + `journal/changelog` + `debug/migrations.md`), not a parallel namespace you keep consulting.
- **Yes** → **Namespaced.** Three typical triggers:
  1. **Multi-source:** you embed the `.roots/` of N source modules (hybrid client).
  2. **Parallel multi-version/client:** the same code maintained on Odoo 16 for client A and 17 for B, simultaneously.
  3. **Migration** (see "Migration mode"): during the window, two versions coexist.

Most bespoke repos (one product, one version, going forward) are **Flat**. Namespaced is for reusable sources and for software houses that maintain many clients/versions in parallel.

### Migration mode (flat → temporary namespaced → collapse)

A migration (e.g. Odoo 17 → 19) is a *temporary* case of "concurrent multi-context memory". A normally **flat** repo can **temporarily fork** to namespaced for the transition, and **collapse back** when finished:

```
# Before (flat, in production on 17):
.roots/                          ← live project memory on 17

# During the migration (temporary namespaced):
.roots/17.0.{infra}/             ← fork of the 17 memory (reference: "how it works today")
.roots/19.0.{infra}/             ← new memory accumulated while migrating

# After (collapse to flat on 19):
.roots/                          ← 19 promoted to flat; 17 archived (git history + migrations.md)
```

**Why the namespace helps here:** `{major}.{minor}` is exactly the axis the migration changes. Splitting the memory along that axis lets you:
- Keep `.roots/17.0/` **intact as the source-of-truth of the current behavior** while you build 19.
- Let the agent read **both** without confusing them (don't apply a 17 fix to a 19 case; the ADRs stay tagged by version).
- Treat the migration as a **memory fork**: the decisions that survive are migrated, the version-specific ones are re-evaluated.

When closing the migration, **you collapse back to flat**: you promote `19.0/` to the `.roots/` root and archive `17.0/` (its historical value lives in git + `debug/migrations.md`). You don't stay namespaced forever if you have no other trigger (multi-source / multi-client).

### Hybrid multi-source model

> Applies to the **namespaced** modes (Source / Client branch). It does NOT apply to **Flat**.

A client project is always a **hybrid of one or more sources**. The client's `.roots/` is not an island — it references and embeds the `.roots/` of each source it consumes:

```
.roots/17.0.sh.acme/                    ← client branch
    _meta.json                           ← client manifest
    _sources.json                        ← registry of linked sources
    roots_seed.md                        ← self-contained seed
    journal/                             ← client's own journal
    tasks/                               ← client's own tasks
    debug/                               ← errors of the client context
    sources/                             ← copies of each source's .roots/
        meli_oerp/                       ← copy of .roots/meli_oerp/
            context.md
            journal/
            debug/
            skills/
            docs/                        ← manuals, technical documentation
        odoo_moldeo_sync/                ← copy of another source
            context.md
            journal/
            ...
```

**Why embed the sources?** Because the client's agent has full access to the source's knowledge:
- Reads `docs/` → knows how the module works for the end user
- Reads `debug/errors-log.md` → knows already-diagnosed errors and their fixes
- Reads `skills/patterns.md` → knows which patterns to follow and which anti-patterns to avoid
- Reads `tasks/` → sees whether there is work in progress in the source that could collide
- Reads `journal/diary.md` → knows whether a recurring topic was already discussed and what was decided
- Reads `design/decisions.md` → understands WHY an architecture decision was made

### `_sources.json` — Manifest of linked sources

Each client branch maintains a `_sources.json` file that registers its sources:

```json
{
  "sources": [
    {
      "source_id": "meli_oerp",
      "source_version": "1.6",
      "linked_at": "2026-05-10",
      "linked_by": "claude",
      "upstream_url": "github.com/ctmil/meli_oerp",
      "roots_path": "sources/meli_oerp/",
      "sync_include": ["docs/", "debug/", "journal/", "tasks/", "skills/", "design/"],
      "sync_exclude": ["workbench/"],
      "last_sync": "2026-05-10"
    },
    {
      "source_id": "odoo_moldeo_sync",
      "source_version": "1.6",
      "linked_at": "2026-05-08",
      "linked_by": "claude",
      "upstream_url": "github.com/ctmil/odoo_moldeo_sync",
      "roots_path": "sources/odoo_moldeo_sync/",
      "sync_include": ["docs/", "debug/", "skills/"],
      "sync_exclude": ["workbench/", "journal/"],
      "last_sync": "2026-05-10"
    }
  ]
}
```

| Field | Description |
|-------|-------------|
| `source_id` | Name/path of the source module |
| `source_version` | Seed version of the source at the time of linking |
| `linked_at` | Linking date |
| `linked_by` | Who linked it (agent or user) |
| `upstream_url` | Public repository of the source (if any) |
| `roots_path` | Relative path inside the client `.roots/` where the copy lives |
| `sync_include` | Folders to sync (empty = all) |
| `sync_exclude` | Folders to exclude from the sync |
| `last_sync` | Last synchronization date |

### Precedence cascade

When there are conflicts between the client and its sources, precedence is top to bottom:

```
Level 1 (highest priority):  .roots/17.0.sh.acme/            ← root client
Level 2:                      .roots/17.0.sh.acme/sources/X/  ← embedded source
Level 3 (base):               X/.roots/                       ← original source
```

The client **always wins**. If the client defines a pattern or skill that contradicts the source, the client's applies.

### Conflict namespace

When two sources define hooks, skills or patterns with the same name, a **namespace prefixed with the source** is used:

```
meli_oerp.discount_pattern        → PAT-001 of meli_oerp
meli_oerp_accounting.tax_rule     → pattern of the invoicing module
odoo_moldeo_sync.git_workflow     → workflow of the sync module
```

The agent that processes the repo's root `.roots/` (meta level) can:
1. **Compare** — did the `meli_oerp.patterns` of one client and another diverge?
2. **Promote** — if a client discovered a useful pattern, push it up to the original source
3. **Detect** — if a client skill overrides one from the source, the agent warns

### Discovery promotion

When the client discovers something valuable (pattern, fix, decision) that applies to all users of the source:

```
source .roots/  ──→  client .roots/sources/  ──→  client uses and adapts
                                                        │
                                                        ▼
root repo .roots/ ← aggregates all clients ← reviews with namespace
        │
        ▼
    worth it?  ──yes──→  promotes to the original source .roots/
               ──no──→   stays as a client override
```

**Rule:** promotion is **semi-automatic**. The agent suggests ("this pattern from acme applies to all clients, should I promote it to the source?"), the user decides.

When the client overrides a skill or pattern from the source, the agent records the override in the client's journal with the reason.

### Client Branch mode

The developer works on a branch derived from the source, adapting and configuring it for a specific client. The namespace isolates that client's history.

**Characteristics:**
- The namespace `{context}.{project}` follows the Context Format Registry format (see § below)
- Multiple clients can coexist: `.roots/17.0.sh.acme/`, `.roots/17.0.premise.farmacia/`
- When merging to the source, each client brings its `.roots/` without overwriting others'
- `_meta.json` includes `"working_mode": "client"`, `"context_format"`, `"context_parsed"`

**When it is used:**
- Implementation branches for specific clients
- Forks with customizations
- Testing/staging branches that capture environment context

### Source mode

The developer works directly on the module's source. It is the source of truth.

**Structure:**
```
.roots/
├── _meta.json
├── roots_seed.md
├── {module_a}/
│   ├── context.md
│   ├── journal/
│   ├── debug/
│   └── ...
└── {module_b}/
    └── ...
```

**Characteristics:**
- No extra namespace — modules go directly under `.roots/`
- It is the project's canonical `.roots/`
- `_meta.json` includes `"working_mode": "source"`
- Can receive contributions promoted from client branches

**When it is used:**
- Main development branch (e.g.: `19.0`, `main`)
- Canonical repository of the module
- Source maintenance without client context

### Mode detection on seed-process

When running `on-seed-process` for the first time (bootstrap), the agent determines the layout. **The default is Flat** — it does NOT ask if the repo is a single project. The agent only asks when it detects **namespaced signals**:
- The repo is a **reusable source module** (consumed by other projects/clients), or
- It will **embed the `.roots/` of other sources** (`sources/`), or
- It maintains **multiple versions/clients in parallel**, or
- It is entering a **migration** (see Migration mode).

Without those signals → Flat directly, without asking. With signals, the agent asks:

```
I detected signals of a multi-source/multi-client setup. Which layout do I use?

0. Flat (default) — One project, one memory. .roots/ directly, no namespace.
   → No subdir is created. (Optional: declare context_format in _meta.json.)

1. Source — Multi-module source repo (source of truth of several modules).
   → .roots/{module}/ is created per module.

2. Client branch — Client branch that consumes/embeds sources.
   → .roots/{context}.{project}/ is created with an isolated namespace.
   → It will ask: context_format (Odoo/generic/custom) + sources to link.
```

The answer is persisted in `_meta.json` (`layout` + `working_mode`) and **is not asked again** in later sessions. A Flat repo can become namespaced later (e.g. when starting a migration) — see Migration mode.

### Merge between modes

| Scenario | Behavior |
|-----------|----------------|
| Client A → Source | `.roots/{context}.{client_a}/` coexists with `.roots/{module}/` — they don't overwrite each other |
| Client A + Client B | Each client has its namespace, they coexist without conflict |
| Client → Client (same namespace) | Standard git merge — the append-only files (diary, errors-log) resolve naturally |
| Source → Client | The client embeds the source's `.roots/` in `sources/` — it is a reference copy |
| Source updates → Client | The agent detects a diff between the embedded source and the original source, proposes a sync |

**Merge rule:** when detecting multiple namespaces in `.roots/`, **do not consolidate automatically**. Each namespace is an independent history. If the user wants to consolidate (e.g.: close a client branch and bring the learnings to the source), it must be explicit:

```
"Consolidate .roots/17.0.sh.acme/ → .roots/meli_oerp/"
```

The agent then:
1. Reads both `.roots/`
2. Proposes what to migrate (decisions, patterns, glossary are good candidates; diary and errors-log are contextual)
3. The user approves item by item
4. The selected content is merged
5. The client's namespace can be archived or deleted

---

## Context Format Registry

The `{context}` in `.roots/{context}.{project}/` (**namespaced** layout) is not a free string — it has **semantic structure per domain**, which agents parse to reason about the environment.

> **Layout vs metadata (v1.7):** the Context Format describes TWO independent things — (1) how the subdir is *named* when the layout is `namespaced`, and (2) the `context_format`/`context_parsed` *metadata* of `_meta.json`. A **Flat repo does NOT use the subdir**, but **can still declare** `context_format`/`context_parsed` in its `_meta.json` so the agent knows "this is Odoo 17.0, dev" without encoding it in the path. In other words: context can be **registered without namespacing**. The Registry below defines the formats; they apply to the metadata in any layout and to the subdir name only in namespaced.

### Registered formats

#### Odoo Context

**Pattern:** `{major}.{minor}.{infra}`

| Segment | Values | Description |
|----------|---------|-------------|
| `major` | `16`, `17`, `18`, `19` | Odoo major version |
| `minor` | `0`, `1`, ... | Odoo minor version |
| `infra` | `sh`, `premise`, `cp`, `vps`, `docker`, `dev` | Deployment infrastructure |

**Recommended infrastructure codes:**

| Code | Meaning |
|--------|-------------|
| `sh` | Odoo.sh (official PaaS) |
| `premise` | On-premise (client's own server) |
| `cp` | CloudPepper (third-party PaaS) |
| `vps` | Generic VPS |
| `docker` | Docker / containers |
| `dev` | Development / local |

**Examples:**
```
.roots/17.0.sh.acme/              → Odoo 17.0, SH, client Acme
.roots/16.0.premise.farmacia/     → Odoo 16.0, on-premise, client Farmacia
.roots/17.0.cp.tienda/            → Odoo 17.0, CloudPepper, client Tienda
.roots/18.0.vps.coop/             → Odoo 18.0, VPS, client Coop
.roots/19.0.dev.testing/          → Odoo 19.0, development, testing environment
```

The infrastructure codes are **semi-open**: the common ones are defined above, but the user can use custom ones (e.g.: `aws`, `gcp`, `hetzner`).

#### Generic Context (default)

**Pattern:** `{version}`

For non-Odoo projects or projects without a domain-specific structure:
```
.roots/v2.acme/                   → Version 2, project Acme
.roots/main.internal/             → main branch, internal project
```

#### Custom Contexts

Domains can register their own context format in `_meta.json`. The seed does not pretend to cover all frameworks — the community can contribute formats for Django, Rails, Next.js, etc.

### `context_parsed` in `_meta.json`

The `_meta.json` of each `.roots/` explicitly declares its context format so the agent can parse it:

```json
{
  "context_format": "odoo",
  "context_parsed": {
    "major": 17,
    "minor": 0,
    "infra": "sh",
    "project": "acme"
  }
}
```

This way the agent can reason about the environment (it knows it is Odoo 17 on SH) without guessing.

---

## Extended _meta.json

**Flat (default)** — the simple case; `context_format`/`context_parsed` are optional (metadata to reason about the environment, without namespacing):

```json
{
  "seed_version": "1.7",
  "created_at": "2026-05-30T00:00:00",
  "layout": "flat",
  "working_mode": "source",
  "lang": "en",
  "context_format": "odoo",
  "context_parsed": { "major": 17, "minor": 0, "infra": "dev" },
  "project": "mi_proyecto",
  "modules": ["mi_proyecto"]
}
```

**Namespaced (Client branch / multi-module Source)** — uses the subdir + multi-source machinery:

```json
{
  "seed_version": "1.7",
  "created_at": "2026-05-10T00:00:00",
  "layout": "namespaced",
  "working_mode": "client",
  "lang": "es",
  "context_format": "odoo",
  "context_parsed": {
    "major": 17,
    "minor": 0,
    "infra": "sh",
    "project": "acme"
  },
  "project": "17.0.sh.acme",
  "modules": ["meli_oerp", "meli_oerp_stock", "odoo_moldeo_sync"],
  "sources": ["meli_oerp", "odoo_moldeo_sync"]
}
```

| Field | Flat (default) | Source | Client branch |
|-------|----------------|--------|---------------|
| `layout` | `"flat"` | `"namespaced"` | `"namespaced"` |
| `working_mode` | `"source"` | `"source"` | `"client"` |
| `lang` | working language (default `"en"`; **auto-detected** on existing deployments) | same | same |
| `context_format` | optional (metadata) | optional | `"odoo"`/`"generic"`/custom |
| `context_parsed` | optional (metadata) | optional | parsed object |
| `project` | project name | project name | `"{context}.{project}"` |
| `modules` | project modules | source modules | client modules |
| `sources` | usually absent / `[]` | not applicable (it is the source) | linked source_ids (ref. `_sources.json`) |

> `layout` absent ⇒ assume `"flat"` (back-compat: pre-v1.7 `.roots/` without `layout` that have files directly under `.roots/` are already flat in fact).

---

## Language & glossary (i18n)

> **The canonical seed is written in English.** But the language of the *memory you write into a `.roots/`* is a **per-deployment** choice that the seed must never override. This section defines that contract. The goal is **zero noise**: updating the seed must not change the language a project already writes in.

### Two separate things

1. **The seed's language** — `roots_seed.md`, `manual.md` and the rest of the toolkit are **canonical in English** (single source that evolves; one language to maintain).
2. **A deployment's working language** — each `.roots/` writes its memory (context, journal, decisions, glossary…) in **one** working language, recorded in `_meta.json.lang` (BCP-47 short code: `"en"` default, `"es"`, `"fr"`, …). **Code and technical identifiers are always English regardless of `lang`** (field names, module names, commands).

These are independent: an English canonical seed can drive a `.roots/` that is written entirely in Spanish.

### The language-lock rule (no noise)

- **New deployments** are born in **`en`** by default (the seed is English). The agent only asks if the user signals another language up front.
- **Existing deployments** keep their language. On seed-process the agent **auto-detects** the language of the existing `.roots/` content and **persists** it to `_meta.json.lang` if absent. A `.roots/` already written in Spanish stays `"es"` — the agent keeps writing Spanish in that project.
- **Updating / re-distributing the seed NEVER translates or rewrites existing memory.** `on-seed-update` only refreshes the canonical `roots_seed.md` copy (English) and the `glossary/` tables. Prose already written in a project is left untouched. The English-ification of the canonical seed is **not** a migration of your projects.
- **Switching language** of a deployment is **explicit and rare** (`"set this .roots/ to en"`); it is never implied by a seed bump.

### Auto-detection (on seed-process, step 0b)

```
if _meta.json.lang exists        → use it, do not ask, do not re-detect
elif .roots/ already has content → detect dominant language of existing
                                    *.md prose (context.md, journal/, decisions…)
                                    → persist to _meta.json.lang  (NO rewrite of content)
else (brand-new .roots/)         → default "en"  (ask only if the user signals otherwise)
```

The detection is a one-time stamp: once `lang` is set it is authoritative and the content is never machine-translated as a side effect.

### The glossary system (`glossary/`)

The cross-language **Forest vocabulary** lives in the seed's `glossary/`:

| File | Role |
|---|---|
| `glossary.json` | **Canonical** source of truth. Key = English slug; each term has `en`/`es`/`fr` (`term` + `def`), a `category`, and `see_also`. |
| `gen.py` | Generator (stdlib only) → emits one `GLOSSARY.<lang>.md` table per language. `--check` guards staleness. |
| `GLOSSARY.{en,es,fr}.md` | **Generated** tables — do not edit by hand. |

English is primary (the key); `es`/`fr` are translations and may lag (a missing one falls back to the English term, flagged). This gives an agent or human writing a project's `.roots/` in any `lang` a **consistent rendering of the model's terms** (Roots, Grove, Tree, modes, axes…). It is distinct from a project's own `docs/glossary.md`, which holds **domain** terms in that deployment's `lang`.

> **To add/curate vocabulary:** edit `glossary/glossary.json`, run `python3 gen.py`, commit the regenerated tables. To add a language: extend `meta.languages` + `gen.py` headings.

---

## Tool Compatibility

### Philosophy

`.roots/` is **tool-agnostic by design**. The structure is plain files and directories — any AI tool that can read files can use it. Portability comes from the **simplicity and clarity of the description**, not from automatic translations.

### Main tools with known compatibility

| Tool | Integration point | Merge strategy |
|-------------|---------------------|---------------------|
| **Claude Code** | `.claude/` + `CLAUDE.md` | File-based — reads `.roots/` directly. Bridge via `CLAUDE.md` (see § Integration) |
| **Codex** | `codex.md` / `.codex/` | Hybrid — map `context.md` → `codex.md`, has native support + config |
| **Antigravity** | native | File-based — direct support of `.roots/` |
| **VS Code + Copilot** | `.github/copilot-instructions.md` | Instruction-based — reference `.roots/` from instructions |
| **Cursor** | `.cursorrules` | Instruction-based — reference `.roots/` from rules |

### Merging Strategies

Each tool integrates context differently:

- **File-based**: The tool reads files from `.roots/` directly at session start (Claude Code, Antigravity)
- **Instruction-based**: The tool needs a pointer file that references `.roots/` (Copilot, Cursor)
- **Hybrid**: The tool has native support + a configuration file (Codex)

### Extensibility

- **Maximum 5 main tools**, 10 cap in the seed — the rest is community
- Additional integrations can be contributed as skills in the upstream (`ctmil/ro

