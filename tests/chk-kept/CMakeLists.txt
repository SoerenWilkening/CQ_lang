# Kept rails CR names against the leak rule (CR §6 item 1, cq-71g9): each green, and each's leak of the same shape rejected.
# One ctest test per case (cq_add_unit_tests).
cq_add_unit_tests(chk-kept ${CMAKE_CURRENT_SOURCE_DIR}/test_kept.py
  DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/src/*
  ARGS --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT})
