# Scaffold acceptance (cq-w0-scaffold): spec.lock holds, the headers name no retired symbol, every example
# .O1.ll lowers to a verified output (or exits with `cq: unimplemented` and no output), a module with no CQ.h call passes through byte-identical.
add_test(NAME scaffold
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_scaffold.py
          --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT} --clang ${CQ_CLANG} --spec ${CQ_SPEC_DIR}
  WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})

# cq-5k5: the taint construct() reads is computed over the final CFG (owner ruling, option (a)).
add_test(NAME scaffold-taint-final
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_taint_final.py
          --plugin $<TARGET_FILE:CQLower> --opt ${CQ_OPT} --spec ${CQ_SPEC_DIR}
  WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
