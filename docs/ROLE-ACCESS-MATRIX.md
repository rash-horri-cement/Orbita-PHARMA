# Role and Access Model

This is a proposed authorization model. The factory must approve role names, scope and separation of duties before implementation.

| Role | Scope | Dashboard | Reports | Equipment/events | Configuration | User access | Audit review |
|---|---|---:|---:|---:|---:|---:|---:|
| Group viewer | Explicitly assigned holding group | Read | Read | Read | None | None | None |
| Group analyst | Explicitly assigned holding group | Read | Read | Read | None | None | None |
| Site operations | Assigned site(s) | Read | Read | Read | None | None | None |
| Engineering | Assigned site(s) | Read | Read | Read | Read | None | None |
| Integration operator | Assigned source/site | Read | Limited | Read | Integration metadata only | None | None |
| Site administrator | Assigned site(s) | Read | Read | Read | Approved app config | Site-scoped | Limited |
| Quality reviewer | Assigned site(s) | Read | Read | Read references | None | None | Read/review |
| Platform security admin | Platform scope | As approved | As approved | As approved | Security config | Identity admin | Security audit |

## Enforcement rules

- Deny by default.
- Group scope and site scope are distinct grants.
- A group role does not automatically grant unrestricted site administration.
- Site roles do not automatically grant holding-wide access.
- Every server-side data query must apply the authorized scope.
- Privileged grants have an owner, reason, timestamp and optional expiry.
- Access revocation must take effect promptly and be logged.
- Shared accounts are prohibited for named user activity.
- Service identities are separate from human identities and have non-interactive permissions.
- Emergency access requires a documented break-glass process, time limit and review.

## Separation of duties

The person who configures a sensitive operational threshold should not be the sole approver of that threshold. Quality-owned limits and classifications remain under the site's approved governance. Platform administrators cannot approve product disposition or quality release.
