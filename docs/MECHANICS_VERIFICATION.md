# Mechanics verification

No executable gameplay rules or independently verified damage calculations ship in v0.1.0. `/api/mechanics` returns an empty rule registry and explicit unsupported result. Mod/equipment values are Documented because they were supplied by a source.

| Status | Meaning |
|---|---|
| Verified | Reproducible independent tests support a precisely scoped rule |
| Documented | A cited source describes it; no independent test is asserted |
| Experimental | A hypothesis or provisional implementation under evaluation |
| Conflicting | Relevant sources or experiments disagree |
| Outdated | Known game changes invalidate or supersede the rule |
| Unknown | Insufficient evidence |

A new rule must include stable identity/version, applicable equipment and game versions, exact source revisions, implementation ID or mathematical expression, units, additive buckets, independent multipliers, conditions, separate damage instances, known exceptions and regression tests. Store experimental procedure and measured results separately from predicted values. Do not upgrade a rule merely because a parser test passes.

Required future coverage includes all domains and objectives in AGENTS.md. Show cold-start vs stacked assumptions, ramp-up, faction/enemy configuration and unsupported interactions. Theory DPS is not a claim of gameplay throughput. Never eval, exec, import or interpret extracted Wiki/Lua/formula text as executable knowledge.
