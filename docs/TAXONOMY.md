# InstanceBench Referential-Logic Taxonomy

InstanceBench assigns every retained expression to exactly one of nine canonical
categories organized into five evidence families. Categories are defined by the
evidence and inference required to distinguish the fixed target, not by surface
wording or expression templates.

| Family | Canonical category | Identification requirement |
|---|---|---|
| Target-centric visual evidence | Target-centric | Use visible target appearance, parts, state, pose, action, possession, or interaction. |
| Same-class set selection | Ordinal selection | Order same-class instances and select a specified index. |
| Same-class set selection | Extremal selection | Select the instance attaining a positional or visual extremum. |
| Same-class set selection | Relative selection | Compare same-class instances using a visible property or distance. |
| Same-class set selection | Subgroup-based selection | Form a constrained subgroup before selecting one member. |
| Single-anchor relation | Single-anchor | Resolve one independently identifiable anchor and apply one relation. |
| Multi-anchor compositional grounding | Multi-anchor | Jointly resolve at least two anchors whose combined constraints identify the target. |
| Multi-anchor compositional grounding | Nested grounding | Resolve a relationally described anchor before using it to locate the target. |
| Negation or exclusion | Negation / exclusion | Eliminate candidate instances satisfying the excluded condition. |

The public manifests use these machine labels:

| Paper category | `canonical_category` |
|---|---|
| Target-centric | `target_centric_visual_evidence` |
| Ordinal selection | `same_class_selection/ordinal` |
| Extremal selection | `same_class_selection/extremal` |
| Relative selection | `same_class_selection/relative_selection` |
| Subgroup-based selection | `same_class_selection/subgroup_based` |
| Single-anchor | `single_anchor_relation` |
| Multi-anchor | `multi_anchor_composition/multi_anchor_relation` |
| Nested grounding | `multi_anchor_composition/nested_grounding` |
| Negation / exclusion | `negation_or_exclusion` |

## Boundary and precedence rules

- Mentioning another object is relational only when resolving that anchor and
  applying the target--anchor relation are necessary for identification.
- Target pose, orientation, possession, or interaction remains target-centric
  when an independent anchor need not be resolved.
- A multi-anchor relation applies parallel constraints from multiple independently
  resolvable anchors. Nested grounding instead resolves an anchor through a
  relation before using that anchor to locate the target.
- Negation/exclusion applies only when eliminating the excluded condition is
  necessary for disambiguation; redundant negative wording is insufficient.
- Raw generation tags such as `spatial_relation` and `orientation_relation` are
  retained as auxiliary `subtype` metadata, but both map to the canonical
  `single_anchor_relation` category used in paper analyses.

The exact paper figure is available as
[`assets/instancebench_reasoning_taxonomy_v1.pdf`](../assets/instancebench_reasoning_taxonomy_v1.pdf).
The frozen V2.2 prompt texts are under `prompts/`.
