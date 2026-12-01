# <App name>: Technical plan

## 1. Stack
| Layer | Choice | Why | Forces |
Stack concerns:

## 2. Data model
### <Entity>
| Field | Type | Required | Notes |
Indexes:      Lifecycle:

## 3. CRUD matrix
No blank cells. Write the roles, or "not allowed".
| Entity | Create | List | View | Edit | Delete |

## 4. Permission matrix
| Action | <Role> | <Role> | Enforced where (server) |

## 5. Auth
Sign-in methods. Where the user record lives and how it is created and kept in sync. Sessions.
Protected routes. Unverified users. Account deletion.

## 6. Storage
| File kind | Uploader | Limits | Access | Deleted when | Key scheme |

## 7. Email and notifications
Sending domain and from-address:
| Message | Trigger | To | Link opens |

## 8. Background and scheduled work
| Job | Trigger | Does | If it fails or runs twice |

## 9. Integrations and webhooks
| Service | Used for | Events received | Verified | Idempotent |

## 10. Environment variables
| Name | Read by (server / client) | Secret | Set where |

## 11. Test fixtures
The checklist's test steps depend on these. Seed them before the first build session.
| Account | Role | Seeded data |

## 12. Security and performance notes

## 13. Sensitive or regulated data
None | <which entities, which rule set, and that a compliance review precedes build>

## 14. Open questions
