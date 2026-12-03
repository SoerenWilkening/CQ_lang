# tests/aggr (cq-w1-aggr): rules 25 and 26 lane and field constructions through the real cq-lower plugin. One ctest test
# per entry (cq_add_unit_tests).
cq_add_unit_tests(aggr ${CMAKE_CURRENT_SOURCE_DIR}/run_aggr.py
  DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/probes/*.ll
  ARGS --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT})
