# Weekly Challenge Flutter API contract

This contract is based on the current Weekly Challenge serializers, views,
models, and API tests. It describes behavior after D1's manually applied
authentication change. Logged-in session writes do not require a CSRF token.
This behavior takes effect on PWS only after the code is manually pushed there.

## Base URL, authentication, and permissions

The root URL configuration mounts `minlife.api_urls_v1` under `/api/v1/`, and
that URL configuration mounts this API at `/challenges/`.

Use the Django session cookie for authenticated writes. The API's current
authentication class is `users.authentication.CsrfExemptSessionAuthentication`.
No bearer token is used by these endpoints.

“Manager” below means a user for whom
`request.user.has_perm("weeklychallenge.change_challenge")` is true. The code
does not check the group name directly. The project's Moderator group is how
the test fixtures assign that permission.

| Method | Path | Authentication | Permission | Purpose |
| --- | --- | --- | --- | --- |
| GET | `/api/v1/challenges/` | Public | None | Paginated list |
| POST | `/api/v1/challenges/` | Logged-in session | `weeklychallenge.add_challenge` | Create challenge and tasks |
| GET | `/api/v1/challenges/current/` | Public | None | Current challenge, or 404 |
| GET | `/api/v1/challenges/capabilities/` | Public | None | Return current user's create/change/delete capabilities |
| GET | `/api/v1/challenges/<id>/` | Public | None | Challenge detail |
| PUT | `/api/v1/challenges/<id>/` | Logged-in session | `weeklychallenge.change_challenge` | Update challenge; send full writable payload |
| PATCH | `/api/v1/challenges/<id>/` | Logged-in session | `weeklychallenge.change_challenge` | Partial update |
| DELETE | `/api/v1/challenges/<id>/` | Logged-in session | `weeklychallenge.delete_challenge` | Delete challenge |
| GET | `/api/v1/challenges/<id>/submissions/` | Public | None; upcoming results are hidden from non-managers | Paginated submissions |

There are no `/update` or `/delete` aliases. Unsupported methods receive 405.
For detail writes, `PUT` requires the full set of required writable fields and
the complete `tasks` list; `upvote_threshold` is optional because the model
defines a default. `PATCH` accepts partial data. If `tasks` is present on
`PATCH`, it replaces the complete task list; if omitted, existing tasks remain.

## List query parameters, ordering, and pagination

`GET /api/v1/challenges/` accepts:

| Parameter | Type | Behavior |
| --- | --- | --- |
| `status` | String | `open` (default), `upcoming`, `past`, or `all`. Any other value falls back to `open`. |
| `q` | String | Trimmed, case-insensitive substring search in challenge title; omitted/blank means no title filter. |
| `page` | Positive integer | DRF page-number pagination. |
| `page_size` | Positive integer | Defaults to 6; maximum is 50. |

Ordering is fixed, not a query parameter: `week_start` descending, then primary
key descending. List and submissions endpoints use the same DRF pagination
wrapper:

```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": []
}
```

`count` is an integer; `next` and `previous` are URL strings or `null`;
`results` is an array of endpoint-specific items.

## Response fields and examples

### Ordinary list item

```json
{
  "id": 1,
  "title": "Digital reset",
  "week_start": "2026-11-16",
  "week_end": "2026-11-22",
  "status": "open",
  "upvote_threshold": 10,
  "submission_count": 3,
  "badge": {
    "id": 4,
    "name": "Digital reset Badge",
    "description": "Selesaikan challenge: Digital reset",
    "icon_url": ""
  }
}
```

List fields:

| Field | Type | Nullable | Presence/meaning |
| --- | --- | --- | --- |
| `id` | Integer | No | Challenge primary key. |
| `title` | String | No | Challenge title. |
| `week_start` | Date string (`YYYY-MM-DD`) | No | First challenge date. |
| `week_end` | Date string (`YYYY-MM-DD`) | No | `week_start` plus six days. |
| `status` | String | No | `open`, `upcoming`, or `past`. |
| `upvote_threshold` | Integer | No | Minimum net vote score used by badge award logic. |
| `submission_count` | Integer | No | Annotated number of submissions. |
| `badge` | Object or `null` | Yes | Badge serializer output below. Model relation permits null; normal API-created challenges receive a badge. |

Badge fields:

| Field | Type | Nullable | Notes |
| --- | --- | --- | --- |
| `id` | Integer | No in the documented sample | Badge primary key. |
| `name` | String | No in the documented sample | The create service names a new badge `<challenge title> Badge`. |
| `description` | String | No in the documented sample | The create service sets `Selesaikan challenge: <challenge title>`. |
| `icon_url` | String | Not established by Weekly Challenge tests | The README response example is the empty string `""`; an empty string is valid. |

### Teaser list item

For upcoming challenges, a requester without `weeklychallenge.change_challenge`
receives exactly these five fields:

```json
{
  "id": 2,
  "title": "Future reset",
  "week_start": "2026-11-23",
  "status": "upcoming",
  "is_teaser": true
}
```

`id` is an integer; `title`, `week_start`, and `status` are non-null strings;
`is_teaser` is a non-null boolean. All ordinary list fields not shown above,
including `week_end`, `upvote_threshold`, `submission_count`, and `badge`, are
absent from a teaser. `is_teaser` is also absent from ordinary, non-teaser list
items.

### Detail response

An ordinary user's open-challenge response uses this shape. Tests establish
that an ordinary user sees tasks through `current_day`; example task values
below follow the API test fixtures. Generated IDs and timestamps are
placeholders.

```json
{
  "id": 1,
  "title": "Open challenge",
  "week_start": "<today minus 2 days, YYYY-MM-DD>",
  "week_end": "<today plus 4 days, YYYY-MM-DD>",
  "status": "open",
  "upvote_threshold": 2,
  "submission_count": 2,
  "badge": {
    "id": "<badge id>",
    "name": "Open challenge badge",
    "description": "<badge description>",
    "icon_url": ""
  },
  "background": "Open challenge background",
  "description": "Open challenge description",
  "goal": "Open challenge goal",
  "created_by": {
    "id": "<moderator UUID>",
    "username": "moderator-api-user"
  },
  "created_at": "<ISO-8601 datetime with timezone>",
  "current_day": 3,
  "has_submitted": false,
  "tasks": [
    {
      "id": "<task id>",
      "day_number": 1,
      "date": "<week_start, YYYY-MM-DD>",
      "title": "Open challenge task 1",
      "description": "Task description 1"
    },
    {
      "id": "<task id>",
      "day_number": 2,
      "date": "<week_start plus 1 day, YYYY-MM-DD>",
      "title": "Open challenge task 2",
      "description": "Task description 2"
    },
    {
      "id": "<task id>",
      "day_number": 3,
      "date": "<week_start plus 2 days, YYYY-MM-DD>",
      "title": "Open challenge task 3",
      "description": "Task description 3"
    }
  ],
  "is_teaser": false
}
```

For a manager, the same full detail shape is returned, but an open challenge's
`tasks` contains all seven tasks. `current_day` is `null` for a manager viewing
an upcoming challenge. A non-manager viewing an upcoming challenge receives
only the teaser shape, not the full detail fields.

Full manager detail example:

```json
{
  "id": 1,
  "title": "Open challenge",
  "week_start": "<today minus 2 days, YYYY-MM-DD>",
  "week_end": "<today plus 4 days, YYYY-MM-DD>",
  "status": "open",
  "upvote_threshold": 2,
  "submission_count": 2,
  "badge": {
    "id": "<badge id>",
    "name": "Open challenge badge",
    "description": "<badge description>",
    "icon_url": ""
  },
  "background": "Open challenge background",
  "description": "Open challenge description",
  "goal": "Open challenge goal",
  "created_by": {
    "id": "<moderator UUID>",
    "username": "moderator-api-user"
  },
  "created_at": "<ISO-8601 datetime with timezone>",
  "current_day": 3,
  "has_submitted": false,
  "tasks": [
    {"id": "<task id>", "day_number": 1, "date": "<week_start>", "title": "Open challenge task 1", "description": "Task description 1"},
    {"id": "<task id>", "day_number": 2, "date": "<week_start plus 1 day>", "title": "Open challenge task 2", "description": "Task description 2"},
    {"id": "<task id>", "day_number": 3, "date": "<week_start plus 2 days>", "title": "Open challenge task 3", "description": "Task description 3"},
    {"id": "<task id>", "day_number": 4, "date": "<week_start plus 3 days>", "title": "Open challenge task 4", "description": "Task description 4"},
    {"id": "<task id>", "day_number": 5, "date": "<week_start plus 4 days>", "title": "Open challenge task 5", "description": "Task description 5"},
    {"id": "<task id>", "day_number": 6, "date": "<week_start plus 5 days>", "title": "Open challenge task 6", "description": "Task description 6"},
    {"id": "<task id>", "day_number": 7, "date": "<week_start plus 6 days>", "title": "Open challenge task 7", "description": "Task description 7"}
  ],
  "is_teaser": false
}
```

Detail fields:

| Field | Type | Nullable | Presence/meaning |
| --- | --- | --- | --- |
| `id`, `title`, `week_start`, `week_end`, `status`, `upvote_threshold`, `submission_count`, `badge` | Same as ordinary list item | Same as list item | List fields are included in full detail. |
| `background`, `description`, `goal` | String | No in serializer output | Challenge text values. |
| `created_by` | Object or `null` | Yes | `{ "id": "<UUID>", "username": "<string>" }`; model FK allows null. |
| `created_at` | ISO-8601 datetime string | No | Timezone-aware; settings use `Asia/Jakarta`, normally `+07:00`. |
| `current_day` | Integer or `null` | Yes | `null` for upcoming manager detail; integer 1-7 otherwise. |
| `has_submitted` | Boolean | No | False for anonymous users; otherwise checks a submission by this user for this challenge. |
| `tasks` | Array | No | Array of task objects; full details have cumulative tasks for ordinary users or all tasks for managers. |
| `is_teaser` | Boolean | No | False on full detail. A teaser detail omits all detail fields and contains only the five teaser fields. |

Task object fields:

| Field | Type | Nullable | Notes |
| --- | --- | --- | --- |
| `id` | Integer | No | Task primary key. |
| `day_number` | Integer | No | 1 through 7. |
| `date` | Date string (`YYYY-MM-DD`) | No | `week_start + day_number - 1`. |
| `title` | String | No | Task title. |
| `description` | String | No | May be an empty string. |

`GET /api/v1/challenges/current/` returns the full detail serializer shape for
the active challenge. A logged-in non-manager sees tasks through the current
day; a manager sees all seven. `has_submitted` reflects the requesting session.
If there is no active challenge, it returns status 404 and:

Current response example (the ordinary-user detail fixture shape, served by
this endpoint):

```json
{
  "id": 1,
  "title": "Open challenge",
  "week_start": "<today minus 2 days, YYYY-MM-DD>",
  "week_end": "<today plus 4 days, YYYY-MM-DD>",
  "status": "open",
  "upvote_threshold": 2,
  "submission_count": 2,
  "badge": {
    "id": "<badge id>",
    "name": "Open challenge badge",
    "description": "<badge description>",
    "icon_url": ""
  },
  "background": "Open challenge background",
  "description": "Open challenge description",
  "goal": "Open challenge goal",
  "created_by": {
    "id": "<moderator UUID>",
    "username": "moderator-api-user"
  },
  "created_at": "<ISO-8601 datetime with timezone>",
  "current_day": 3,
  "has_submitted": false,
  "tasks": [
    {"id": "<task id>", "day_number": 1, "date": "<week_start>", "title": "Open challenge task 1", "description": "Task description 1"},
    {"id": "<task id>", "day_number": 2, "date": "<week_start plus 1 day>", "title": "Open challenge task 2", "description": "Task description 2"},
    {"id": "<task id>", "day_number": 3, "date": "<week_start plus 2 days>", "title": "Open challenge task 3", "description": "Task description 3"}
  ],
  "is_teaser": false
}
```

The test suite asserts the current ID and day, but not this complete JSON body.
The current view uses the same detail serializer as the tested detail route.

```json
{"detail": "No active challenge."}
```

### Capabilities response

```json
{
  "can_create": false,
  "can_change": false,
  "can_delete": false
}
```

All three fields are non-null booleans. Each is true only when the requester is
authenticated and has the corresponding Django model permission:
`weeklychallenge.add_challenge`, `weeklychallenge.change_challenge`, or
`weeklychallenge.delete_challenge`.

### Submissions response

`GET /api/v1/challenges/<id>/submissions/` is paginated with the wrapper above.
An item has this shape (IDs, timestamp, and absolute media URL are generated):

```json
{
  "id": 1,
  "score": 2,
  "created_at": "<ISO-8601 datetime with timezone>",
  "user": {
    "id": "<user UUID>",
    "username": "submission-one"
  },
  "post": {
    "id": "<post UUID>",
    "title": "First submission",
    "image_url": "http://localhost/media/challenge_images/first.jpg"
  }
}
```

| Field | Type | Nullable | Notes |
| --- | --- | --- | --- |
| `id` | Integer | No | Submission primary key. |
| `score` | Integer | No | Sum of the Post's Vote values; defaults to zero with no votes. |
| `created_at` | ISO-8601 datetime string | No | Timezone-aware. |
| `user` | Object | No | `id` is UUID string; `username` is string. |
| `post.id` | UUID string | No | Post primary key. |
| `post.title` | String | No | Post title. |
| `post.image_url` | Absolute URL string or `null` | Yes | Built using the request host when an image exists. |

`sort` accepts `score` (default) or `newest`; invalid values fall back to
`score`. `score` orders by score descending, then creation time newest first.
`newest` orders by creation time newest first. An upcoming challenge's
submissions endpoint returns an empty 404 response to a non-manager; a manager
can access them.

## Request bodies and validation

Create and update accept JSON. The writable fields are:

| Field | Type | Required | Validation and behavior |
| --- | --- | --- | --- |
| `title` | String | Create and PUT: yes. PATCH: no. | Maximum 150 characters. HTML tags and surrounding whitespace are removed; the resulting title cannot be blank. |
| `background` | String | Create and PUT: yes. PATCH: no. | HTML tags and surrounding whitespace are removed. No model max length. |
| `description` | String | Create and PUT: yes. PATCH: no. | HTML tags and surrounding whitespace are removed. No model max length. |
| `goal` | String | Create and PUT: yes. PATCH: no. | HTML tags and surrounding whitespace are removed. No model max length. |
| `upvote_threshold` | Integer | No; defaults to 10 on create. | Must be at least 1. No upper bound is set here. |
| `week_start` | Date string (`YYYY-MM-DD`) | Create and PUT: yes. PATCH: no. | Required date. No Monday-only or non-past check exists. Must not overlap another challenge's seven-day window. |
| `tasks` | Array of task objects | Create and PUT: yes. PATCH: no. | Maximum 7 items; zero items are not explicitly rejected. If supplied in PATCH, replaces the full task collection. |

Each task object accepts:

| Field | Type | Required | Validation and behavior |
| --- | --- | --- | --- |
| `day_number` | Integer | Yes | Between 1 and 7 inclusive; unique within this challenge. |
| `title` | String | Yes | Maximum 150 characters; HTML tags and surrounding whitespace are stripped; resulting title cannot be blank. |
| `description` | String | No | May be blank; no model max length. |

`week_start` overlap checking rejects another challenge whose start date is at
most six days before or after the requested start. The check is serializer-level
validation, not a database exclusion constraint. The date does not have to be a
Monday and may be in the past.

`id`, `badge`, `created_by`, `created_at`, computed fields, nested task `id` and
`date`, and unknown fields are not writable; the serializer ignores them.
`PUT` supplies/replaces the complete task list. `PATCH` may omit any writable
field, and omission of `tasks` leaves existing tasks untouched.

Valid create request (choose a start date that does not overlap another
challenge):

```json
{
  "title": "Digital reset",
  "background": "A short context",
  "description": "What to do",
  "goal": "What participants should achieve",
  "upvote_threshold": 10,
  "week_start": "2027-03-19",
  "tasks": [
    {
      "day_number": 1,
      "title": "Clear one drawer",
      "description": "Keep only useful items."
    }
  ]
}
```

### Create, update, and delete responses

Create returns `201 Created` with a full detail object. The exact values for
generated IDs and timestamps vary; this response shape follows the serializers
and create service. This sample assumes the creating user also has
`weeklychallenge.change_challenge`; the detail serializer can return the
upcoming teaser shape to a user who has only the add permission:

```json
{
  "id": "<challenge id>",
  "title": "Digital reset",
  "week_start": "2027-03-19",
  "week_end": "2027-03-25",
  "status": "upcoming",
  "upvote_threshold": 10,
  "submission_count": 0,
  "badge": {
    "id": "<badge id>",
    "name": "Digital reset Badge",
    "description": "Selesaikan challenge: Digital reset",
    "icon_url": ""
  },
  "background": "A short context",
  "description": "What to do",
  "goal": "What participants should achieve",
  "created_by": {
    "id": "<moderator UUID>",
    "username": "<moderator username>"
  },
  "created_at": "<ISO-8601 datetime with timezone>",
  "current_day": null,
  "has_submitted": false,
  "tasks": [
    {
      "id": "<task id>",
      "day_number": 1,
      "date": "2027-03-19",
      "title": "Clear one drawer",
      "description": "Keep only useful items."
    }
  ],
  "is_teaser": false
}
```

PUT and PATCH return `200 OK` with the full detail serializer shape for the
updated challenge. The response body is the updated object in the detail shape
shown above (for example, the title-only PATCH fixture returns that challenge
with `"title": "Patched title"` and its other stored fields/tasks unchanged).
The API tests assert the update status and preserved database values, but do not
assert a complete serialized update body. DELETE returns `204 No Content` with
an empty body.

## Error responses

| Status | Body/meaning |
| --- | --- |
| 400 | Serializer validation error object. Example: `{"week_start": "Rentang tanggal challenge tidak boleh tumpang tindih dengan challenge lain."}`. |
| 401 | `NOT FOUND`: these views use session authentication without a 401 authentication header; unauthenticated write requests are rejected as 403 by the current permission check. |
| 403 | Permission denied. DRF's default body is `{"detail": "You do not have permission to perform this action."}`. API tests assert 403 for anonymous and ordinary-user writes but do not assert the body. |
| 404 | Unknown challenge uses DRF's `{"detail": "Not found."}`. No active current challenge returns `{"detail": "No active challenge."}`. Hidden upcoming submissions return 404 with an empty body. |
| 405 | Unsupported HTTP method; DRF response body is not asserted by the Weekly Challenge tests. |
| 409 | Protected deletion returns `{"detail": "Challenge tidak dapat dihapus karena masih digunakan."}`. |

Nested task validation is represented under `tasks`. For example, an out-of-range
day produces a nested field error, while a duplicate day produces the explicit
message `Day numbers must be unique.`:

```json
{
  "tasks": [
    {
      "day_number": [
        "Ensure this value is greater than or equal to 1."
      ]
    }
  ]
}
```

The Weekly Challenge API tests assert 400 status for invalid payloads but do
not assert the complete serialized 400 response body. Exact message structure
may therefore depend on which serializer validation fails first.

## Business rules

* Status is `open` when today is between `week_start` and `week_start + 6 days`
  inclusive; `upcoming` when `week_start` is later than today; otherwise
  `past`.
* `current_day` is clamped to 1-7 for non-upcoming detail. It is `null` for an
  upcoming manager detail. An upcoming non-manager teaser omits it.
* Non-managers see cumulative tasks through `current_day`; managers with
  `weeklychallenge.change_challenge` see every task. Past details show all
  tasks.
* `has_submitted` checks for a `ChallengeSubmission` belonging to the current
  user and challenge. Anonymous users get `false`.
* A database unique constraint allows at most one `ChallengeSubmission` per
  challenge/user. Tagged Posts create submissions through the Posts integration
  signal when a challenge is active; this API has no submission-create route.
* Past challenge submissions remain readable. Only upcoming submissions are
  hidden from non-managers.
* Deleting a challenge cascades its tasks and submissions. The challenge's
  Badge is detached rather than deleted, and the API test verifies earned
  `UserBadge` history remains.
* Create requires `weeklychallenge.add_challenge`; update requires
  `weeklychallenge.change_challenge`; delete requires
  `weeklychallenge.delete_challenge`. Read routes are public.

## UI strings

The requested source path `weeklychallenge/templates/**` is **NOT FOUND** in
this repository. No exact web-template strings can be extracted from that path;
the table records the requested contexts without inventing copy.

| Context | Exact Indonesian text |
| --- | --- |
| Page titles | NOT FOUND |
| Headings | NOT FOUND |
| Status labels (including “Sedang berlangsung”) | NOT FOUND |
| Filter labels | NOT FOUND |
| Button labels (including “Bagikan progres”) | NOT FOUND |
| Empty states | NOT FOUND |
| Error messages | NOT FOUND |
| Success messages | NOT FOUND |
| Confirmation text | NOT FOUND |
| Form labels | NOT FOUND |
| Placeholders | NOT FOUND |
| Help text | NOT FOUND |

## Known quirks

* An ordinary list item has no `is_teaser` field; teaser items do. Ordinary
  detail has `is_teaser: false`; teaser detail is reduced to five keys.
* A manager is determined by the `change_challenge` permission, not by a
  hard-coded group-name check.
* A creator with `add_challenge` but without `change_challenge` may receive a
  teaser as the create response when creating an upcoming challenge; the
  response serializer applies the same teaser rule as reads.
* Invalid list `status` and submissions `sort` values silently fall back to
  `open` and `score`, respectively.
* `week_start` is not constrained to Mondays or future dates. The overlap check
  is application-level and can race under concurrent creates.
* The serializer's API validation tests verify 400 statuses, not full error
  payloads. Treat the field error examples above as the serializer's observed
  shape, not a separately asserted response fixture.
* The README's UI template directory was not found under the requested
  `weeklychallenge/templates/**` path; no template strings are inferred here.
* D1 behavior is deployed to PWS only after a manual push.
