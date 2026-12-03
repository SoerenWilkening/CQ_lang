# tests/usercheck (cq-w1-usercheck): cqcheck user on small programs, corpus references and mutants.
cq_add_unit_tests(usercheck ${CMAKE_CURRENT_SOURCE_DIR}/check_usercheck.py
  DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/src/*
  ENV "CQ_PLUGIN=$<TARGET_FILE:CQLower>"
  ARGS --spec ${CQ_SPEC_DIR})
