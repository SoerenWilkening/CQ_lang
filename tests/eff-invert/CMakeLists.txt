# tests/eff-invert (cq-w1-eff-invert): rule 17 cq_invert regions through the real cq-lower plugin.
add_test(NAME eff-invert
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/run_eff_invert.py
          --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT}
  WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
# cq-xdp8z: rule 5 chain values a region made, read after its end, are made again there (a crash or a verifier failure
# fails the test by its exit code; the §6 run of this shape is owed).
add_test(NAME eff-invert.region_lut3
  COMMAND ${CQ_OPT} -load-pass-plugin=$<TARGET_FILE:CQLower> -passes=cq-lower -S -o /dev/null
          ${CMAKE_CURRENT_SOURCE_DIR}/probes/region_lut3.O1.ll)
