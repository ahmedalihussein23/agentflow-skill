# Workflow schema

Top-level JSON fields: `name` and non-empty `tasks`. Every task has unique `id`, `title`, `depends_on` (array of IDs), `status` (`todo`, `in_progress`, `done`, or `blocked`), and optional boolean `approval_required` and `approved`. Completed tasks require a non-empty `evidence` string.

The CLI validates acyclic dependencies, prints deterministic dependency order, identifies the next ready task, and updates one task to done only when dependencies are complete and any approval gate is true. It does not infer whether evidence is truthful; the agent must cite actual outputs and the user remains the authority for approvals.
