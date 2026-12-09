# Weekly Challenge TODO

This checklist tracks work needed to keep the Weekly Challenge module aligned with
the Mid-Term Django project rubric and ready for integration, deployment, and live
demonstration.

## Completed

- [x] Define Challenge, ChallengeTask, and ChallengeSubmission models.
- [x] Add database constraints for valid date ranges, task day ranges, unique task days,
      one submission per Post, and one submission per user per Challenge.
- [x] Add transactional Challenge creation with its Badge, system Tag, and task rows.
- [x] Add current-Challenge and submission lookup services.
- [x] Add permanent Badge awarding based on net Post score.
- [x] Add Challenge form validation, native date inputs, overlap validation, and the
      seven-task limit.
- [x] Add Challenge create, read, update, and delete routes.
- [x] Add Challenge directory filtering, search, pagination, and leaderboard sorting.
- [x] Add moderator permission checks to management routes.
- [x] Show the create button to users with `weeklychallenge.add_challenge`, including
      superusers.
- [x] Add responsive Tailwind templates and reusable Challenge components.
- [x] Add HTMX task-row controls, Challenge filtering, and submission-list updates.
- [x] Add `Post` and `Vote` signals for submissions and Badge evaluation.
- [x] Register signals through `WeeklychallengeConfig.ready()`.
- [x] Add focused tests for models, services, forms, views, permissions, HTMX behavior,
      signals, and Badge persistence.
- [x] Enforce one Badge per Challenge and preserve earned Badges after submission or
      Challenge deletion.
- [x] Add shared HTMX request detection, redirects, event triggers, canonical URL
      headers, CSRF handling, indicators, and accessible error feedback.
- [x] Add HTMX list/detail navigation, filter/search updates, leaderboard updates,
      create/edit form swaps, and delete confirmation modal with non-HTMX fallbacks.

## Highest-priority implementation

### Posts and Challenge integration

- [x] Use the shared `Weekly Challenge` tag for challenge submissions.
- [x] Associate a tagged Post with the current Challenge automatically.
- [x] Stop creating per-challenge system tags.
- [x] Require `challenge_image` for `Weekly Challenge` Posts.
- [ ] Preserve the shared `Weekly Challenge` tag when a Post is edited and ordinary
      tags are replaced.
- [ ] Keep the second `post.save()` after `form.save_m2m()` so the `post_save` signal
      sees the completed tag set.
- [ ] Add end-to-end Posts tests covering valid submission, missing image, inactive
      Challenge, duplicate submission, and Post editing.

### Challenge deletion policy

- [x] A Challenge has exactly one Badge, and a Badge belongs to at most one Challenge.
- [x] Deleting a Challenge deletes its submissions but preserves its Badge and all
      previously earned UserBadge records.
- [x] Deleting a submission or its Post does not revoke an earned UserBadge.

### Authorization consistency

- [x] Ensure every management route checks the intended rule server-side, not only
      through hidden buttons.
- [x] Test anonymous users, normal users, users with individual permissions,
      Moderator-group users, and superusers.
- [x] Ensure unauthorized responses provide an understandable 403 or login flow.

## Rubric: CRUD and MVT quality

- [x] Test successful and invalid POST requests for Challenge creation.
- [x] Test successful and invalid POST requests for Challenge editing.
- [x] Test confirmation and failure behavior for Challenge deletion.
- [x] Test Challenge detail, empty states, unknown IDs, and missing tasks.
- [x] Test list filters for open, upcoming, past, and all Challenges.
- [x] Test title search, pagination boundaries, and leaderboard score/newest sorting.
- [ ] Review all management views for explicit error handling and transaction safety.
- [ ] Confirm the templates use the shared base template and design-system classes.

## Rubric: HTMX and responsive interactivity

- [x] Decide whether create, edit, and delete should also use HTMX or whether the
      current full-page flow is sufficient for the target rubric score. Decision: Use HTMX to go the extra mile
- [x] Test HTMX requests and ordinary browser requests separately where behavior differs.
- [ ] Verify task-row controls preserve management-form values and form data.
- [ ] Test the mobile layout at the target presentation viewport.
- [ ] Test keyboard focus, labels, error display, and accessible loading/update states.
- [ ] Confirm the pinned HTMX CDN dependency is available in the deployed environment.

## Known concerns to resolve or explicitly accept

- [x] The shared `Weekly Challenge` tag is the only tag used for new submissions.
- [x] The nullable `Challenge.tag` relation is deprecated and retained for legacy
      data compatibility.
- [ ] The `post_save` submission signal depends on the Post being saved after M2M tags
      are assigned.
- [ ] `Badge.__str__` should be implemented if the Users module requires readable Badge
      values in admin or templates.
- [ ] `Vote.__str__` should safely handle comment Votes with no Post.
- [ ] Challenge overlap is protected by form validation but not by a database-level
      exclusion constraint against concurrent creation.
- [x] Challenge deletion preserves protected Badges and permanent UserBadge history.

## Checkpoint 1 API and Flutter handoff

### Django REST API

- [x] Add DRF and mount the API at `/api/v1/challenges/`.
- [x] Implement public list, current, capabilities, detail, and submissions endpoints.
- [x] Implement moderator-only create, update, and delete permissions.
- [x] Add nested task serialization, validation parity, overlap checks, and atomic writes.
- [x] Implement cumulative task reveal and upcoming-challenge teaser responses.
- [x] Add pagination, filtering, search, leaderboard sorting, and absolute image URLs.
- [x] Use the project's `CsrfExemptSessionAuthentication` for Flutter API writes,
      matching the Users/Posts APIs.
- [x] Add read, create, validation, CSRF-exemption, update, delete, and query-count API tests.
- [x] Document the REST API contract, examples, dependencies, and open auth question.

### Flutter work deferred to the next round

- [ ] Add the Weekly Challenge main page under `lib/weeklychallenge/` using the existing
      authenticated HTTP client.
- [ ] Load the current challenge from `/api/v1/challenges/current/` with loading, retry,
      and no-active-challenge states.
- [ ] Add the challenge list with open/upcoming/past/all filters, debounced search,
      pagination, and load-more behavior.
- [ ] Add a drawer or bottom-navigation entry for Weekly Challenge.
- [ ] Add Flutter model and widget tests using real API response shapes.
- [ ] Add the Weekly Challenge section to the Flutter README.
