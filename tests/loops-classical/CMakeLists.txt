# tests/loops-classical (cq-w1-loops-classical): rule 14 cases 1 and 3 through the real cq-lower plugin.
cq_add_unit_tests(loops-classical ${CMAKE_CURRENT_SOURCE_DIR}/run_loops_classical.py
  DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/probes/*.ll
  ARGS --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT})
