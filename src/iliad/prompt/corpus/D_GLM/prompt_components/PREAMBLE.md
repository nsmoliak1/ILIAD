**Evidence** = `# Endpoint_and_Dataset_Context` + the `record_type`s below. Read across `record_type`s, not down one.

| Key | Shared by |
|---|---|
| Y-bin index `b` over `bin_edges` | `chemistry_prior.occupancy_by_Y_bin`, `chemistry_prior.fragments[].count_by_Y_bin`, `session_descriptors.descriptors[].mean_by_Y_bin`; two-class target: `session_descriptors.descriptors[].Q1_by_Y_bin` and `Q3_by_Y_bin`; regression target: `model_card.error_by_target_quantile` |
| `hypothesis_id` | `hypothesis_card`, `model_card`, `coefficient_profile` |
| descriptor name | `chemistry_prior.fragments[].fragment`, `session_descriptors.descriptors[].descriptor`, `hypothesis_card.descriptors[]`, `coefficient_profile.descriptors[].descriptor`; a composed expression joins through that expression's operands |
