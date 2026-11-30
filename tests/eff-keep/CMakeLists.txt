# tests/eff-keep (cq-4xyix): CR rule 5 Tape region (cq_tape_begin/_end) through the real cq-lower plugin.
add_test(NAME eff-keep
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/run_eff_keep.py
          --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT}
  WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
