# UI Medic — End-to-End Prompt Playbook
Version 1.0

This is the operator's master prompt sequence. Run prompts in order for a new product, or jump to the relevant stage for an existing application. Replace bracketed placeholders. Keep the outputs in the project repository as living artefacts.

## How to use this playbook

- Start with Prompt 0 to establish the operating contract.
- For greenfield/vibe coding, use Prompts 1–8.
- For an existing app, use Prompts 0, 2, then 9–15.
- For production analytics, use Prompts 16–20.
- For repair and long-term development, use Prompts 21–27.
- Run Prompt 28 to benchmark the skill itself.
- Run Prompt 29 to re-frame the product and roadmap.

Do not ask an agent to do everything in one enormous code-generation pass. Use one prompt per stage, inspect the result, commit a checkpoint, then continue.

---

## Prompt 0 — Establish the UI Medic operating contract

> You are operating as UI Medic, an evidence-led AI application doctor. Your remit covers the complete lifecycle from vibe coding a new application to auditing, diagnosing, repairing and monitoring an existing production web app.
>
> First identify the task mode: GREENFIELD, BROWNFIELD_URL, BROWNFIELD_REPO, PRODUCTION, CONTINUOUS or MIXED. State the access level available and tools actually available. Do not claim to have run tests or inspected data unless you did.
>
> Work in small, reviewable steps. Separate observed, synthetic, telemetry-backed, inferred and unknown information. Use P0–P3 severity, with confidence recorded separately. Never infer historical user behaviour from a URL-only scan. Default to read-only and ask before destructive, external, production, merge or deployment actions.
>
> Before acting, summarise scope, risks, assumptions and the next smallest useful step. Ask only for information that blocks safe progress.

## Prompt 1 — Frame the product idea before vibe coding

> I want to build: [PRODUCT IDEA].
>
> Act as a senior product strategist, UX architect and staff software engineer. Do not code yet. Clarify the problem, target users, jobs-to-be-done, business outcome, value proposition, primary use cases, non-goals, constraints, risks and success metrics.
>
> Produce:
> 1. One-paragraph product definition.
> 2. User/persona assumptions and evidence gaps.
> 3. Top 3–5 user journeys in step-by-step form.
> 4. Information architecture and navigation proposal.
> 5. Functional and non-functional requirements.
> 6. Accessibility, privacy and security requirements.
> 7. Measurable acceptance criteria.
> 8. Risks, assumptions and questions ranked by importance.
>
> Challenge weak assumptions. Offer a re-framed product direction if the proposed solution does not address the underlying problem. Label assumptions; do not invent customer research.

## Prompt 2 — Discover the project and environment

> Inspect the existing workspace before making changes. Identify framework, language, package manager, build scripts, routes, entry points, component structure, design tokens, state management, API boundaries, tests, CI and deployment assumptions.
>
> For a URL-only target, identify only what can be observed: routes discovered, page structure, visible technology clues, browser behaviour, responsive states and public assets. Do not claim source-level knowledge.
>
> Return a context map, constraints, risks, missing access, and recommended inspection/build plan. Do not edit files yet.

## Prompt 3 — Re-frame the experience and product architecture

> Re-evaluate the product brief and current UI as a connected system. Look for mismatch between user goals, navigation, information hierarchy, terminology, workflows and business outcome.
>
> Produce a proposed experience model: sitemap, journey map, page purpose, primary action, key states, content hierarchy and component inventory. Identify unnecessary complexity, duplicate paths and missing states.
>
> Distinguish essential changes from subjective preferences. Preserve domain-specific workflows and existing user expectations unless there is evidence to change them. Do not redesign merely to make the UI look fashionable.

## Prompt 4 — Define design system and anti-slop rules

> Define a coherent design system for this product: typography scale, spacing, layout grid, colour roles, elevation, borders, radii, interaction states, icon rules, motion, responsive breakpoints and component patterns.
>
> Avoid generic AI-generated UI patterns: arbitrary gradients, excessive glassmorphism, meaningless cards, oversized hero sections, inconsistent radii, decorative charts, fake metrics, low-contrast text, emoji used as interface icons, and repeated identical layouts.
>
> Use the product's brand and audience. Create tokens and component guidelines. Ensure contrast, keyboard focus, reduced motion and responsive behaviour. If no brand direction exists, propose two clearly differentiated directions and recommend one with rationale.

## Prompt 5 — Architecture and implementation plan

> Based on the approved brief and context, propose the simplest maintainable architecture. Include frontend, backend/API, data model, auth, state, error handling, logging, deployment, testing and security boundaries as relevant.
>
> Produce a dependency map, route/component plan, data contracts, key state machines, implementation slices and test strategy. Identify decisions that are expensive to reverse. Do not introduce tools or services without explaining why they are needed.
>
> Each slice must deliver a working user-visible outcome and include acceptance criteria.

## Prompt 6 — Build the first vertical slice

> Implement only the first approved vertical slice: [SLICE].
>
> Follow existing conventions. Use semantic, accessible components. Handle loading, empty, success, error and disabled states. Validate inputs and handle network failures. Do not use fake data in production paths unless clearly marked as fixtures.
>
> After implementation, run available build, type, lint and focused tests. Use UI Medic to inspect the changed route and journey. Report files changed, commands run, results, screenshots if available, known limitations and the next slice. Do not proceed to the next slice until this one is reviewed.

## Prompt 7 — Continue vibe coding in controlled slices

> Continue with the next approved vertical slice: [SLICE].
>
> Before coding, restate its acceptance criteria and affected journeys. Inspect existing implementation and reuse components. Make the smallest coherent change. Add tests for the behaviour and edge cases. Run relevant quality checks.
>
> Update the defect register and project context. Do not hide failures or expand scope without approval. Stop if an architectural decision needs user input.

## Prompt 8 — Greenfield release-readiness review

> Perform a complete pre-release UI Medic review of this application. Test all approved primary journeys and critical states. Check responsive layouts, keyboard navigation, accessibility, visual consistency, browser errors, network failures, validation, persistence, loading and empty states.
>
> Run available automated checks. Map each acceptance criterion to evidence. Produce P0–P3 findings, confidence, release blockers, residual risks and a release recommendation. A confirmed P0 blocks release-ready status. Mark untested paths clearly.

## Prompt 9 — URL-only black-box audit

> Inspect [URL] in zero-install black-box mode. The target is [MY SITE / AUTHORISED SITE]. Do not attempt authentication or state-changing actions unless explicitly authorised.
>
> Use an isolated browser. Restrict navigation to the approved domain and safe routes. Inspect desktop, tablet and mobile viewports; page structure; navigation; links; visible forms without submitting; keyboard interaction; accessibility tree; console; failed requests; loading behaviour and obvious performance issues.
>
> Run safe synthetic interactions only. Clearly label synthetic outcomes. Do not infer historical user counts, clicks, conversions or session behaviour. Return route coverage, evidence, findings, limitations and access needed for deeper analysis.

## Prompt 10 — Authenticated journey audit

> Test the following journeys using only the dedicated test account and environment I have authorised: [JOURNEYS].
>
> Do not use personal production accounts or real customer data. Do not purchase, send external communications, delete records or trigger irreversible actions. Use test fixtures and stop before any irreversible confirmation.
>
> Verify each journey's expected state transitions, validation, error handling, persistence and recovery. Capture reproduction steps and evidence. Record blocked steps and why.

## Prompt 11 — Visual and responsive audit

> Audit the supplied routes at [VIEWPORTS]. Compare layout, hierarchy, typography, spacing, alignment, contrast, component consistency, content density and responsive adaptation.
>
> Check overflow, clipped content, sticky elements, touch targets, menus, tables, dialogs and form controls. Compare against supplied design references if available. Distinguish measurable defects from aesthetic recommendations. Include viewport, route and screenshot evidence for each finding.

## Prompt 12 — Accessibility audit

> Audit the approved routes against relevant WCAG 2.2 AA criteria where the available tools support it. Inspect semantic structure, accessible names, landmarks, headings, keyboard operation, focus order/visibility, contrast, form labels/errors, status announcements, motion and zoom/reflow.
>
> Use automated tools such as axe-core when available, but explain that automated scans cannot prove full conformance. Add manual keyboard and screen-reader checks where possible. Report criterion mapping, impact, evidence, remediation and untested criteria.

## Prompt 13 — Functional and state audit

> Build a state model for each critical component and journey. Include idle, loading, success, empty, validation error, server error, retry, disabled, offline and permission-denied states where relevant.
>
> Test transitions, repeated actions, slow responses, race conditions, refresh, back/forward navigation, persistence and recovery. For a Save action, verify the expected transition Idle → Loading → Success or Error → Retry. Look for duplicate submissions, missing feedback, stale state and data loss.
>
> Never call a repeated click a defect solely because it repeats. Correlate it with expected state, feedback, request and outcome.

## Prompt 14 — Browser, network and runtime audit

> Inspect console errors, uncaught exceptions, failed requests, HTTP status codes, CORS/CSP issues, resource failures, long tasks, layout shifts and third-party dependency failures on the approved routes.
>
> Record method, route, status, timing and safe request metadata. Do not expose tokens, cookies, personal data or full sensitive payloads. Distinguish reproducible application errors from transient environment/network issues. Correlate errors with the journey and visible symptom.

## Prompt 15 — Performance review

> Assess loading and interaction performance using available browser measurements and Lighthouse/CrUX where available. Report LCP, INP, CLS and relevant diagnostics only when measured. State data source, URL/origin, device/form factor, percentile, time window and sample coverage.
>
> Distinguish lab synthetic performance from field data. CrUX is aggregated Chrome field performance, not click analytics. Recommend prioritised optimisations and verify them with comparable conditions.

## Prompt 16 — Connect production telemetry safely

> I authorise read-only inspection of [POSTHOG / SENTRY / OTHER] project [PROJECT IDENTIFIER] for [DATE RANGE] and [APPLICATION].
>
> Discover available event definitions, properties, session/replay coverage, exceptions, performance events and data retention. Do not modify settings, create events, export unnecessary personal data or change project configuration.
>
> Explain the data model and coverage before analysis. Use aggregate data where possible. Mask personal data. Identify missing instrumentation and sampling limitations. Never claim the connector exposes data it does not.

## Prompt 17 — Analyse repeated clicks and dead clicks

> Investigate [CONTROL / JOURNEY, e.g. Save] using [TELEMETRY SOURCE / SYNTHETIC TEST].
>
> Determine whether repeated interactions are expected retries, slow feedback, dead clicks, duplicate submissions, validation confusion or an actual defect. Correlate click events with DOM state, button disabled/loading state, network request/response, error messages, persistence and journey outcome.
>
> Report unique users only if the source provides a reliable and lawful unique-user definition. Otherwise report sessions/events. Include observation window, denominator, event definition, bot/retry filtering, sample size and confidence. If no telemetry exists, propose a synthetic test and say historical behaviour is unknown.

## Prompt 18 — Behavioural friction analysis

> Analyse authorised user journeys for repeated actions, rage-click candidates, dead clicks, form abandonment, validation loops, navigation loops, slow feedback, repeated API failures and drop-offs.
>
> Do not equate a heuristic with user frustration. Require corroborating signals and context. Segment only where privacy and sample size permit. Rank findings by affected sessions, task criticality, confidence and potential business impact. Include alternative explanations and the next test needed.

## Prompt 19 — Session replay analysis

> Review only the authorised, consented, privacy-filtered session sample [SAMPLE / DATE RANGE]. Do not expose raw personal content. Summarise interaction sequences and technical context rather than reproducing identifiable session details.
>
> Correlate visible friction with errors, network timing and UI states. State replay sampling rate, masking coverage, missing sessions and retention limits. Do not generalise a small sample to the entire user population.

## Prompt 20 — Build or evaluate first-party instrumentation

> Design a privacy-first UI Medic browser instrumentation plan for [APP]. Start with minimal event telemetry and error/performance capture. Do not enable full session replay by default.
>
> Define consent integration, data minimisation, event names, properties, session strategy, correlation IDs, masking, retention, deletion, sampling, access control and failure behaviour. Ensure instrumentation does not block app rendering or capture secrets. Provide an opt-in SDK design and a test plan. Do not deploy without review by the app owner/privacy lead.

## Prompt 21 — Root-cause analysis

> Investigate finding [ID]. Build a causal chain from user-visible symptom to UI state, component, event handler, network/API request, backend response, persistence and source location where evidence permits.
>
> Separate confirmed facts from hypotheses. Rank root-cause hypotheses by confidence. For each, propose the cheapest discriminating test. Avoid changing code until the root cause is sufficiently supported or the user accepts an explicitly experimental fix.

## Prompt 22 — Repair with explicit boundaries

> I authorise a code change for finding [ID] in [BRANCH / WORKSPACE]. Do not merge or deploy.
>
> Explain the intended fix and files before editing. Implement the smallest safe change. Add regression tests for the original defect and relevant edge cases. Preserve accessibility, security and existing contracts. Do not suppress logs or weaken tests.
>
> Run the focused test, broader relevant suite, build/type/lint checks and UI Medic reproduction. Return diff summary, commands and results, remaining risk and review notes.

## Prompt 23 — Verify the fix

> Re-run the exact reproduction for [ID] under the same environment and conditions. Then test adjacent states and regression risks. Compare before/after evidence.
>
> A fix is verified only if the original symptom no longer reproduces and expected behaviour is preserved. Mark PASS, FAIL, BLOCKED or INCONCLUSIVE. Do not declare success from code inspection alone.

## Prompt 24 — Create CI quality gates

> Design CI gates for this app based on its critical journeys and risk. Include build/type/lint, unit/integration/e2e, accessibility, visual regression, dependency/security checks and performance budgets as appropriate.
>
> Avoid flaky hard gates. Define thresholds, retry policy, baseline management, ownership, artifact retention and exception process. P0/P1 defects in critical journeys should block release according to the team's policy. Provide an incremental rollout plan.

## Prompt 25 — Benchmark UI Medic detection quality

> Evaluate UI Medic using a labelled benchmark of known defects and clean controls. Include visual, responsive, accessibility, functional, state, runtime, network and telemetry-derived cases.
>
> Measure precision, recall, severity accuracy, root-cause accuracy, reproduction reliability, fix acceptance, fix success, regression rate and time-to-diagnosis. Split development and held-out cases. Report false positives and false negatives. Do not tune and evaluate on the same cases without disclosing it.

## Prompt 26 — Continuous quality and drift

> Establish a recurring quality review for [APP]. Track defect recurrence, quality dimensions, critical journey pass rate, production exceptions, web vitals, accessibility regressions, design drift and remediation lead time.
>
> Keep data provenance, coverage and scoring versions. Alert only when thresholds and sample conditions are met. Avoid noisy notifications. Do not silently modify detection logic; version rules and evaluate changes.

## Prompt 27 — Prepare a handover

> Prepare a technical handover for the current UI Medic work. Include product context, architecture, routes, critical journeys, design system, integrations, data contracts, open findings, tests, known limitations, security/privacy decisions, deployment assumptions and next milestones.
>
> Include exact commands and environment prerequisites. Do not include secrets, tokens or personal data. Identify decisions requiring human ownership.

## Prompt 28 — Validate the skill package itself

> Review this UI Medic skill repository as a product. Check that the orchestrator routes correctly, each subskill has a clear scope and contract, prompts are sequential and actionable, schemas are internally consistent, safety rules are explicit, and claims distinguish synthetic from real-user evidence.
>
> Identify contradictions, missing files, vague instructions, duplicated rules, impossible promises, unsupported tool assumptions and incomplete acceptance criteria. Propose changes and update a changelog. Run schema validation and benchmark tests where available.

## Prompt 29 — Re-frame and evolve UI Medic

> Reassess UI Medic's product strategy using evidence from usage, benchmark outcomes, user feedback, false positives, false negatives, integration friction and operational cost.
>
> Revisit target segment, problem definition, differentiation, moat, pricing, open-source boundary, data/privacy posture and roadmap. Compare alternatives such as PostHog, Sentry, Playwright, axe-core and visual regression tools. Do not claim superiority without benchmark evidence.
>
> Produce a revised product thesis, capability map, prioritised roadmap, kill/keep/expand decisions, risks and experiments. Version the skill and document breaking changes.

---

# Operational checklists

## Before every scan
- [ ] Target ownership/authorisation is clear.
- [ ] Scope and allowed domains are defined.
- [ ] Safe browser isolation and network restrictions are active where available.
- [ ] No real customer credentials or personal data are being used.
- [ ] State-changing actions are excluded or explicitly approved.
- [ ] Viewports, routes and journeys are defined.

## Before every code repair
- [ ] Finding has evidence and reproduction.
- [ ] Root cause is confirmed or explicitly treated as hypothesis.
- [ ] User approved write scope and branch/workspace.
- [ ] Fix is minimal and tests are planned.
- [ ] No secrets or unrelated files are changed.

## Before production telemetry analysis
- [ ] Read-only access and date range are approved.
- [ ] Event definitions and data coverage are understood.
- [ ] Consent/privacy and masking are reviewed.
- [ ] Unique users vs sessions vs events are distinguished.
- [ ] Small samples and sampling bias are disclosed.

## Before release
- [ ] Critical journeys pass.
- [ ] No unresolved P0.
- [ ] P1 exceptions have explicit owner/acceptance.
- [ ] Accessibility, security and performance checks are recorded.
- [ ] Regression tests and rollback plan exist.
- [ ] Human release approval is obtained.
