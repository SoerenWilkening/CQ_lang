; tests/rt-bus/cell (cq-iyl1a): hand-made. CQ_spec 207's reference with the measured load copy as
; cqrt_measure_i32 of cqrt_cell_i32.
source_filename = "theta_of_load_copy.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@src = local_unnamed_addr global i32 3, align 4
@dst = local_unnamed_addr global i32 0, align 4

define i32 @theta_of_load_copy(double noundef %0) {
  %2 = call i32 @__cq_mem()
  %3 = call i32 @cqrt_qram_load_i32_hl(i32 %2, i64 ptrtoint (ptr @src to i64))
  call void @cqrt_ry_i32(i32 %3, double %0)
  call void @cqrt_qram_store_i32_hl(i32 %2, i64 ptrtoint (ptr @dst to i64), i32 %3)
  %4 = call i32 @cqrt_cell_i32(i32 %2, i64 ptrtoint (ptr @src to i64))
  %5 = call i32 @cqrt_measure_i32(i32 %4)
  ret i32 %5
}

declare i32 @__cq_mem()
declare void @cqrt_ry_i32(i32, double)
declare i32 @cqrt_measure_i32(i32)
declare i32 @cqrt_qram_load_i32_hl(i32, i64)
declare void @cqrt_qram_store_i32_hl(i32, i64, i32)
declare i32 @cqrt_cell_i32(i32, i64)
