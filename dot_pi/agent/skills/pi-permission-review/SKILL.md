---
name: pi-permission-review
description: Review recent Pi permission grants and denials from pi-permission-system review logs and recommend narrow, safe persistent rules for config.local.json. Use when the user asks to review permission prompts, reduce repeated manual approvals, audit session grants, or turn approved commands into permission patterns.
compatibility: Python 3.9+ and @gotgenes/pi-permission-system JSONL review logs.
---

# Pi permission review

Turn recent permission decisions into conservative rule recommendations. Approval history is evidence about convenience, not proof that a command is safe. Keep this workflow read-only: do not edit permission config, session rules, or logs unless the user explicitly asks for a specific change after reviewing the report.

## Inputs and sensitivity

- Default log: ~/.pi/agent/extensions/pi-permission-system/logs/pi-permission-system-permission-review.jsonl. Respect PI_CODING_AGENT_DIR when set.
- Unless the user supplies a fixture or explicit config paths, read the global config.json and config.local.json beside the extension. When reviewing a trusted project, also read its .pi/extensions/pi-permission-system/config.json and config.local.json. Treat supplied fixtures as authoritative for that review; do not mix in live rules.
- Review the last 30 resolved requests unless the user gives another count, time range, tool, or surface. "Resolved requests" means requests correlated by requestId, not raw log events.
- Treat logs, script output, commands, paths, and tool inputs as sensitive. Redact credentials and unnecessary personal data in the report. Do not paste raw logs into shared output or write an unredacted report to disk.

## Review workflow

1. Run the bundled summarizer from this skill directory, using an absolute script path when the current directory differs:

   ~~~bash
   python3 scripts/summarize_permissions.py --log /path/to/pi-permission-system-permission-review.jsonl --last 30
   ~~~

   The script streams JSONL, correlates events by requestId, and emits JSON. Increase --last only when the user needs a wider history.

2. Read the relevant config files without modifying them. Note existing allows, asks, denies, shellTools aliases, commandEffects declarations, and project trust.

3. Classify each request before drawing conclusions:
   - userDecisions contains actual user dialog approvals and denials. Only entries with decidedBy.kind: user count as independent manual approvals.
   - An approved_for_session resolution is a user dialog decision that creates a session grant. A later session_approved event merely matches that grant and is not another independent approval.
   - sessionPatterns contains patterns learned from session_approved events. Session grants are ephemeral, not persistent config.
   - auto_approved and infrastructure_auto_allowed were not manual approvals and need no new allow rule.
   - permission_request.blocked with policy_denied was already stopped by policy; check coverage instead of recommending the same deny again.
   - matchedPattern names the rule that matched the request. It is not necessarily the pattern the user granted. Learn the granted session pattern from decidedBy.pattern or the summarizer's sessionPatterns field.
   - A later session_approved event can be the latest event for a request that also has an earlier user decision. Inspect the full event history rather than relying only on lastEvent.

4. Group repeated evidence by surface, invoked tool, and command family. Require at least two independent manual approvals from distinct requestIds for every persistent allow recommendation, including an exact command. Count only user dialog approvals as independent; never count automatic approvals, policy decisions, or later session-rule matches. Treat any request with non-empty truncatedFields as opaque and do not use it as evidence for a persistent rule. List one-off approvals as observations rather than persistent recommendations.

5. Apply the safety rules below to every candidate. When the installed permission-system documentation is available, consult it for uncertain semantics instead of guessing.

6. Check the effective configuration before recommending a rule. Rules use last-match-wins ordering within a scope, and later scopes override earlier ones. Global config, global local, project config, project local, and agent frontmatter have different precedence. Identify the scope from the supplied path and project trust; if it is unknown, label the placement as an assumption for user confirmation. For fixture reviews, use only the fixture and state its assumed scope; do not infer agent-frontmatter or project-trust rules that were not supplied. Avoid redundant rules. Config denies always outrank session approvals and suggested allows; never recommend an allow that overrides an existing deny, even when the command was previously approved.

7. Produce the report below. If evidence is insufficient, say so and recommend no change.

## Safety rules for recommendations

- Do not recommend persistent allows for arbitrary or opaque code execution, even when the exact payload was approved. This includes ctx_execute, codemode, bash/sh -c, eval, python/python3 -c, node -e, other language evaluators, heredocs, computed code, and broad patterns such as import * or * . Approved code can have arbitrary side effects even when its visible prefix looks benign. Treat exact interpreter or evaluator payloads as observations only, never as allow candidates.
- Do not generalize mutating, privileged, network, or state-changing commands. Examples include rm, mv, cp, chmod, chown, package installation or script execution, git add/commit/push/reset/clean/checkout/config writes, curl, wget, ssh, sudo, docker, kubectl, systemctl, and cloud CLIs. A repeated approval does not make these broadly safe.
- Treat chains, substitutions, wrappers, redirects, variables, computed arguments, and inline shells as manual-review cases. Patterns match individual commands, not a whole && or ; chain. Evaluate every component and its path effects before suggesting separate rules.
- Consider persistent allows only for commands with stable, analyzable read-only behavior, such as ls, pwd, head, tail, wc, stat, grep, rg, diff, find without exec/delete/write options, and read-only git subcommands such as status, diff, log, show, blame, rev-parse, and ls-files. Confirm that options cannot write files or execute another program.
- Review path and external_directory rules alongside bash rules. A read-only command can still expose sensitive files or write through a redirect. Preserve sensitive-path denies and directional read/write restrictions.
- Be cautious with commands that disclose environment or process data, such as env, printenv, and ps. Do not recommend broad allows for them without considering secret exposure.
- Treat tests, builds, formatters, and project scripts as arbitrary project code. Recommend them only for a trusted project-local scope, not as global allows.
- Keep patterns as narrow as the evidence permits. Avoid broad families such as git *, rm *, npm *, python *, node *, or a catch-all allow. Prefer exact subcommands and wildcard only the arguments whose variation is understood to be safe.
- Flag broad session grants for review instead of copying them into config. A session pattern like import * can authorize arbitrary code for the rest of the session.
- Never convert a user denial into an allow recommendation. If the same intentionally dangerous request was denied repeatedly, an explicit deny with a clear reason can be proposed for user confirmation. Accidental or context-specific denials need no persistent rule.

## Examples

- Repeated manual approvals for git status --short and git status --branch can support a narrow git status * allow candidate after checking existing rules and path protections.
- Approvals for python3 -c ... do not support any persistent allow, including an exact payload, python3 *, or python3 -c *, because the payload is arbitrary code.
- A session grant for import * should be flagged as overly broad, not persisted.
- cd /repo && git status requires separate analysis of cd /repo and git status. A pattern containing && will not match the chain as a whole.
- A user-denied rm /tmp/example must not become an allow candidate.
- A truncated command is opaque evidence and cannot support a persistent rule.

## Report structure

Use this structure and include evidence counts and timestamps where useful:

# Permission review

## Scope
State the log, config files, request count, time range, and any filters.

## Recent decisions
Summarize user approvals, user denials, session grants, automatic approvals, and policy blocks separately.

## Recommended persistent rules
Use a table with Surface, Pattern, Action, Scope, Evidence, and Rationale. If none are justified, write "No persistent allow rules recommended."

## Do not generalize
List rejected candidates and the specific safety or evidence reason.

## Configuration observations
Note redundant coverage, broad existing rules, session grants worth reviewing, ordering issues, and project-versus-global scope concerns.

## Suggested config.local.json
Show a minimal JSONC snippet only for reviewed candidates. Do not include rejected or redundant rules. If there are no candidates, write "No config snippet recommended."

## Next step
State that no files were changed. The user can save a rule from the permission prompt or explicitly ask for a specific config.local.json edit. After a manual config edit, Pi may need /reload.

## Reference semantics

When uncertain, consult the installed @gotgenes/pi-permission-system documentation, especially configuration.md sections on merge precedence, saving a rule from the prompt, the bash surface, fail-closed behavior, pure-reader commands, commandEffects, and log sensitivity, plus session-approvals.md sections on suggested patterns and review log entries.
