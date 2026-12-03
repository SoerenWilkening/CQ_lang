# tests/eff-keep (cq-4xyix): CR rule 5 Tape region (cq_tape_begin/_end) through the real cq-lower plugin. One ctest test per
# §6-checked entry and per mutant (cq_add_unit_tests); the test eff-keep runs the structural checks.
cq_add_unit_tests(eff-keep ${CMAKE_CURRENT_SOURCE_DIR}/run_eff_keep.py
  DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/probes/*.ll
  ARGS --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT})
