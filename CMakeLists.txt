# CQ_lang build. Toolchain: brew llvm@19 (19.1.7), never Apple clang.
#   cmake -S . -B build -G Ninja && cmake --build build && ctest --test-dir build
#   (light §6 sampling in the per-entry suites; CQ_TEST_FULL=1 ctest --test-dir build for full sampling, see
#   cq_add_unit_tests below)
cmake_minimum_required(VERSION 3.20)

set(CQ_LLVM_PREFIX "/usr/local/opt/llvm@19" CACHE PATH "brew llvm@19 prefix")
if(NOT CMAKE_C_COMPILER)
  set(CMAKE_C_COMPILER "${CQ_LLVM_PREFIX}/bin/clang")
endif()
if(NOT CMAKE_CXX_COMPILER)
  set(CMAKE_CXX_COMPILER "${CQ_LLVM_PREFIX}/bin/clang++")
endif()

project(CQ_lang LANGUAGES C CXX)

foreach(lang C CXX)
  if(NOT CMAKE_${lang}_COMPILER_ID STREQUAL "Clang" OR NOT CMAKE_${lang}_COMPILER_VERSION VERSION_EQUAL 19.1.7)
    message(FATAL_ERROR "cq: ${lang} compiler must be brew llvm@19 clang 19.1.7, got "
                        "${CMAKE_${lang}_COMPILER_ID} ${CMAKE_${lang}_COMPILER_VERSION} (${CMAKE_${lang}_COMPILER})")
  endif()
endforeach()

find_package(LLVM 19.1.7 EXACT REQUIRED CONFIG HINTS "${CQ_LLVM_PREFIX}/lib/cmake/llvm" NO_DEFAULT_PATH)
message(STATUS "cq: LLVM ${LLVM_PACKAGE_VERSION} at ${LLVM_DIR}")

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE RelWithDebInfo)
endif()

find_package(Python3 REQUIRED COMPONENTS Interpreter)
set(CQ_OPT "${CQ_LLVM_PREFIX}/bin/opt")
set(CQ_CLANG "${CQ_LLVM_PREFIX}/bin/clang")
set(CQ_SPEC_DIR "${CMAKE_SOURCE_DIR}/spec" CACHE PATH "pinned CQ_spec checkout (read-only)")

enable_testing()

add_subdirectory(pass)
add_subdirectory(checker)

# cq_add_unit_test(<name> <sources...>): a C++ test linked with every pass module and libLLVM.
# A bead calls it from tests/<module>/CMakeLists.txt; no shared file changes.
function(cq_add_unit_test name)
  add_executable(${name} ${ARGN})
  target_link_libraries(${name} PRIVATE cq_pass_objs LLVM)
  add_test(NAME ${name} COMMAND ${name})
endfunction()

# cq_add_python_unit_classes(<prefix> <script> <workdir> <env> [<dir>...]): one test <prefix>-<Class> per
# unittest.TestCase class of <script>, each under heavy.sh's cap on its own (cq-fbii, owner
# 2026-11-01: a suite that only passes per class is registered per class). New classes register on
# the next configure. A class's pass is replayed while nothing it reads changed (tests/cqcached.py: the checker, the
# script's directory and each further <dir> it reads, pass/, the built plugin, the spec pins, the toolchain).
function(cq_add_python_unit_classes prefix script workdir env)
  set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${script}")
  file(STRINGS "${script}" lines REGEX "^class [A-Za-z0-9_]+\\(unittest\\.TestCase\\)")
  if(NOT lines)
    message(FATAL_ERROR "cq: no unittest.TestCase class in ${script}")
  endif()
  get_filename_component(sdir "${script}" DIRECTORY)
  set(dirs --dir ${sdir})
  foreach(d ${ARGN})
    list(APPEND dirs --dir ${d})
  endforeach()
  foreach(l ${lines})
    string(REGEX REPLACE "^class ([A-Za-z0-9_]+).*" "\\1" cls "${l}")
    add_test(NAME ${prefix}-${cls}
      COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/cqcached.py ${dirs} --plugin $<TARGET_FILE:CQLower> --
              ${Python3_EXECUTABLE} ${script} -v ${cls}
      WORKING_DIRECTORY ${workdir})
    set_tests_properties(${prefix}-${cls} PROPERTIES ENVIRONMENT "${env}" TIMEOUT 600)
  endforeach()
endfunction()

# cq_add_unit_tests(<suite> <script> DEPENDS <globs...> [ENV <var=value...>] ARGS <args...> [LIST_ARGS <args...>]): one
# ctest test <suite>.<key> per unit key `<script> --list <list args>` prints (tests/cqtest.py; LIST_ARGS: the arguments that
# decide the units, read at configure time, so no generator expression), run as `<script> <args> <list args> --unit <key>`,
# and the test <suite> as `<script> <args> <list args> --rest` (the checks that are not a unit).
# The list is read at configure time, and again when the script or a file matching a DEPENDS glob changes. Every test
# runs with CQCHECK_JOBS=1 (ctest -j is the parallelism: no test fans out checker workers) and label sec6.
# Light sampling under ctest, always (owner): CQ_TEST_LIGHT=1 makes every `cqcheck user` run of these suites `--light` (no
# trip-count or totalization search) with CQ_QUICK=1's sample counts (tests/cqtest.py). `CQ_TEST_FULL=1 ctest -L sec6` is
# an explicit opt-in to full sampling that no default path runs.
function(cq_add_unit_tests suite script)
  cmake_parse_arguments(U "" "" "DEPENDS;ENV;ARGS;LIST_ARGS" ${ARGN})
  set(deps "")
  if(U_DEPENDS)
    file(GLOB deps CONFIGURE_DEPENDS ${U_DEPENDS})
  endif()
  foreach(a ${U_LIST_ARGS})   # a file among the list arguments (a probe) decides the units too
    if(IS_ABSOLUTE "${a}" AND EXISTS "${a}")
      list(APPEND deps "${a}")
    endif()
  endforeach()
  set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${script}" "${CMAKE_SOURCE_DIR}/tests/cqtest.py" ${deps})
  execute_process(COMMAND ${Python3_EXECUTABLE} ${script} --list ${U_LIST_ARGS}
    OUTPUT_VARIABLE keys RESULT_VARIABLE rc ERROR_VARIABLE err WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
  if(NOT rc EQUAL 0)
    message(FATAL_ERROR "cq: ${script} --list failed: ${err}")
  endif()
  string(STRIP "${keys}" keys)
  string(REPLACE "\n" ";" keys "${keys}")
  set(env "CQCHECK_JOBS=1;CQ_TEST_LIGHT=1" ${U_ENV})
  # a pass is replayed while nothing it reads changed (tests/cqcached.py: the checker, pass/, the built plugin, every
  # file's stat under tests/ and driver/, the spec pins, the toolchain)
  set(cached ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/cqcached.py --stat-dir ${CMAKE_SOURCE_DIR}/tests
      --stat-dir ${CMAKE_SOURCE_DIR}/driver --plugin $<TARGET_FILE:CQLower> --)
  foreach(k ${keys})
    add_test(NAME ${suite}.${k} COMMAND ${cached} ${Python3_EXECUTABLE} ${script} ${U_ARGS} ${U_LIST_ARGS} --unit ${k}
      WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
    set_tests_properties(${suite}.${k} PROPERTIES ENVIRONMENT "${env}" LABELS "sec6;${suite}")
  endforeach()
  add_test(NAME ${suite} COMMAND ${cached} ${Python3_EXECUTABLE} ${script} ${U_ARGS} ${U_LIST_ARGS} --rest
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
  set_tests_properties(${suite} PROPERTIES ENVIRONMENT "${env}" LABELS "sec6;${suite}")
endfunction()

file(GLOB CQ_TEST_CMAKE CONFIGURE_DEPENDS "${CMAKE_SOURCE_DIR}/tests/*/CMakeLists.txt")
foreach(f ${CQ_TEST_CMAKE})
  get_filename_component(d "${f}" DIRECTORY)
  add_subdirectory("${d}")
  # Light under ctest, every test (owner): `cqcheck user` reads CQ_TEST_LIGHT=1 as --light with CQ_QUICK's sample counts
  # (cli.test_light); CQ_TEST_FULL=1 in ctest's environment is the explicit opt-in to full sampling. CQCHECK_JOBS=1:
  # ctest -j is the parallelism, no test fans out checker workers.
  get_property(cq_dir_tests DIRECTORY "${d}" PROPERTY TESTS)
  foreach(t ${cq_dir_tests})
    set_property(TEST ${t} DIRECTORY "${d}" APPEND PROPERTY ENVIRONMENT "CQ_TEST_LIGHT=1;CQCHECK_JOBS=1")
  endforeach()
endforeach()

add_custom_target(check-spec
  COMMAND ${Python3_EXECUTABLE} tools/spec_lock.py
  WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
  COMMENT "cq: spec.lock against ${CQ_SPEC_DIR}"
  USES_TERMINAL)
add_test(NAME spec-lock COMMAND ${Python3_EXECUTABLE} tools/spec_lock.py WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
