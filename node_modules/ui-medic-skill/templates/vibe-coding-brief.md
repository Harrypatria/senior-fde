# Vibe-coding brief

Fill every field. If a field is genuinely empty, write `N/A — <reason>`. Do not leave blanks. The agent will refuse to continue past phase 1 if this brief is incomplete.

## Goals

- **Primary outcome** (one sentence — what the application does for the user):
- **Business outcome** (one sentence — why building it is worth it):
- **Timeframe** (when does phase 7 need to be done):

## Users

- **Primary persona**:
- **Known constraints** (accessibility, language, device, connectivity):
- **Expected scale** (users, sessions, requests per day):

## Non-goals

- Explicitly list what this build does NOT do. Empty is not acceptable here.

## Critical journeys

At least three. Each journey must have an acceptance criterion the agent can test.

1. **Journey**: <!-- e.g. "a signed-in user saves a preference" -->
   - **Acceptance**: <!-- e.g. "preference persists across reload, no console error, success state announced" -->
2. **Journey**:
   - **Acceptance**:
3. **Journey**:
   - **Acceptance**:

## Constraints

- **Framework / runtime**:
- **Hosting**:
- **Supported browsers**:
- **Supported viewports** (list): <!-- e.g. "360x640, 768x1024, 1280x800" -->
- **Authentication**: <!-- none, OAuth provider, custom -->
- **Data constraints** (what personal data is in scope, what is forbidden):
- **Brand / design references**:

## Success definition

- A release is `READY` when:
- A release is `READY_WITH_RISKS` when:

## Failure definition

- A finding is P0 when:
- A finding is P1 when:
- A finding is P2 or P3 when:

## Approvals

- **Write permission for `ui-autofix`**: `YES` / `NO`
  - If `YES`, target branch name:
  - If `YES`, who approves each push:
- **Telemetry consent state in effect**:
- **Who approves a release**:
