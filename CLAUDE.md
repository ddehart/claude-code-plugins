# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Claude Code plugin marketplace containing reusable dev workflow agents. The repository distributes plugins that Claude Code can install and use proactively during development sessions.

## Architecture

```
.claude-plugin/marketplace.json     # Marketplace definition (name, owner, plugin list)
plugins/
  dev-workflow/
    .claude-plugin/plugin.json      # Plugin metadata (name, version, keywords)
    agents/
      test-runner.md                # Test execution agent
      branch-creator.md             # Git branch creation agent
      commit-creator.md             # Conventional commits agent
      pr-manager.md                 # Pull request workflow manager
  meta-claude/
    .claude-plugin/plugin.json      # Plugin metadata
    skills/
      session-export/
        SKILL.md                    # Session export skill definition
        scripts/
          export-session.py         # Python export utility
      session-chronicle/
        SKILL.md                    # Session chronicle skill definition
        scripts/
          deep-review-status.py     # Deep-review count, called from Step 6a
```

**Key concepts:**
- Marketplace definition at root level registers this repo as a plugin source
- Each plugin has its own `.claude-plugin/plugin.json` with metadata
- **Agents** are Markdown files in `agents/` with YAML frontmatter (name, description, tools, model)
- **Skills** are Markdown files in `skills/<skill-name>/SKILL.md` with YAML frontmatter (name, description, allowed-tools)

## Agent Definition Format

Agents use YAML frontmatter followed by Markdown instructions:

```yaml
---
name: agent-name
description: PROACTIVELY... (triggers for when Claude should use this agent)
tools: Bash, Read, etc.
model: haiku
---

# Agent instructions in Markdown
```

The `description` field is critical - it tells Claude when to proactively invoke the agent.

## Skill Definition Format

Skills use YAML frontmatter followed by Markdown instructions:

```yaml
---
name: skill-name
description: What the skill does and when to use it (triggers for activation)
allowed-tools: ["Read", "Write", "Bash", "Glob"]
---

# Skill instructions in Markdown
```

Skills differ from agents:
- Skills have dual invocation: users (`/skill-name`) OR Claude auto-loads based on description
- Agents are delegated via Task tool for isolated context work
- Skills support multi-file structure; agents are single Markdown files
- Both can use subagent execution (`context: fork` or `agent:` field)

## Project Tracking

Ideas and enhancements are tracked in [GitHub Issues](https://github.com/ddehart/claude-code-plugins/issues) with tiered priority labels (tier-1 through tier-4).

## No Build System

This is a documentation-only repository. There are:
- No dependencies to install
- No build process
- No tests to run, except the script tests under `plugins/meta-claude/skills/session-export/scripts/` and `plugins/meta-claude/skills/session-chronicle/scripts/` (stdlib `unittest`; run `python3 -m unittest test_<name>.py` from that directory) and `plugins/knowledge-commons/scripts/` (bash; run `./test-scan-secrets.sh`, `./test-check-wikilinks.sh` and `./test-check-version.sh`). After changing `scan-secrets.sh`, also run `./fuzz-scan-secrets.py <old-script> <new-script>` there: it compares two versions on generated lines of fake values and must show no fake secret missed and no rise in flagged placeholder lines (its header says how to get the old version from git)
- No linting configured

Changes are validated by ensuring:
1. JSON files are valid (`marketplace.json`, `plugin.json`)
2. Agent Markdown files have valid YAML frontmatter
3. Agent instructions are clear and actionable

## Development Workflow

Checklist for adding or updating plugin components (agents, skills, hooks):

### 1. Setup
- [ ] Create feature branch: `feat/<component-name>` or `fix/<issue>`

### 2. Implement
- [ ] Create/update component file(s) in appropriate location
- [ ] Follow format for component type (see sections below)

### 3. Update Metadata
- [ ] `plugins/<plugin>/.claude-plugin/plugin.json` - bump version, update description/keywords
- [ ] `.claude-plugin/marketplace.json` - bump version, update description

### 4. Update Documentation
- [ ] `README.md` - update component tables and usage section

### 5. Commit & PR
- [ ] Commit with conventional format: `feat(<scope>): description`
- [ ] Create PR and watch for review feedback

### 6. Merge & Verify
- [ ] Merge PR after checks pass
- [ ] Test component works as expected

## Adding New Agents

1. Create `plugins/<plugin-name>/agents/<agent-name>.md`
2. Include YAML frontmatter with: name, description, tools, model
3. Write clear instructions for the agent's role and workflow
4. Include escalation criteria (when to ask for help)
5. Include quality assurance checks

## Plugin Installation

Users install via Claude Code slash commands:
```bash
/plugin marketplace add ddehart/claude-code-plugins
/plugin install dev-workflow@ddehart-plugins
```

## Session Chronicle

This project maintains a session chronicle at `docs/chronicle/`.
Claude writes entries capturing decisions, learnings, and reflections.
Read recent entries at the start of sessions for continuity.

## Using the Documentation-Syncing Skill

Run `/documentation-syncing` to sync self-documentation reference files with latest Claude Code releases. The skill orchestrates 4 atomic agents with file-based state handoff for reliable execution.
