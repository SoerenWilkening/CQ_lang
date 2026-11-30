; tests/rt-bus/cell (cq-iyl1a): hand-made. CQ_spec 67's reference with the add's load copy (a HOST global read
; classically) as cqrt_cell_i32: no _unc, no free.
source_filename = "static_global_slot.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@static_global_slot.saved = internal unnamed_addr global i32 0, align 4
@.str = private unnamed_addr constant [4 x i8] c"%d\0A\00", align 1

define i32 @static_global_slot(i32 noundef %0, double noundef %1, i32 noundef %2) {
  %4 = call i32 @__cq_mem()
  %5 = call i32 @cqrt_alloc_i32(i32 %0)
  call void @cqrt_ry_i32(i32 %5, double %1)
  %6 = call i32 @cq_template_mul_i32_hl(i32 %5, i32 %2)
  call void @cqrt_qram_store_i32_hl(i32 %4, i64 ptrtoint (ptr @static_global_slot.saved to i64), i32 %6)
  %7 = call fastcc i32 @__cq_q_bump_1(i32 %6)
  %8 = call i32 @cqrt_cell_i32(i32 %4, i64 ptrtoint (ptr @static_global_slot.saved to i64))
  call void @cqrt_add_i32(i32 %8, i32 %7)
  %9 = call i32 @cqrt_measure_i32(i32 %7)
  ret i32 %9
}

define internal fastcc i32 @__cq_q_bump_1(i32 %0) {
  %2 = call i32 @cqrt_tape_alloc()
  call void @cqrt_tape_fmt(i32 %2, ptr @.str)
  %3 = call i32 @cqrt_tape_write_i32(i32 %2, i32 %0)
  %4 = call i32 @cq_template_add_i32_hl(i32 %0, i32 1)
  %5 = call i32 @cqrt_alloc_i32(i32 0)
  call void @cqrt_copy_i32(i32 %4, i32 %5)
  call void @cq_template_add_i32_hl_unc(i32 %4, i32 %0, i32 1)
  call void @cqrt_free(i32 %4)
  ret i32 %5
}

declare i32 @__cq_mem()
declare i32 @cqrt_alloc_i32(i32)
declare void @cqrt_ry_i32(i32, double)
declare i32 @cq_template_mul_i32_hl(i32, i32)
declare void @cqrt_add_i32(i32, i32)
declare i32 @cq_template_add_i32_hl(i32, i32)
declare void @cq_template_add_i32_hl_unc(i32, i32, i32)
declare void @cqrt_copy_i32(i32, i32)
declare void @cqrt_qram_store_i32_hl(i32, i64, i32)
declare i32 @cqrt_qram_load_i32_hl(i32, i64)
declare void @cqrt_qram_load_i32_hl_unc(i32, i32, i64)
declare i32 @cqrt_tape_alloc()
declare void @cqrt_tape_fmt(i32, ptr)
declare i32 @cqrt_tape_write_i32(i32, i32)
declare void @cqrt_free(i32)
declare i32 @cqrt_measure_i32(i32)
declare i32 @cqrt_cell_i32(i32, i64)
