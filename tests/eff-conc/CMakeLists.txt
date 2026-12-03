# tests/eff-conc (cq-w1-eff-conc): rule 24 probes through the real cq-lower plugin.
cq_add_unit_tests(eff-conc ${CMAKE_CURRENT_SOURCE_DIR}/run_eff_conc.py
  DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/probes/*.ll
  ARGS --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT})
