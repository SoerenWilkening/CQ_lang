; tests/rt-bus/tape (cq-4xyix): hand-made, as rule 5 Tape region asks (the pass does not emit cqrt_keep_* yet): each
; store of tape_twice.O1.ll is a bus store inside cqrt_keep_begin(1)/cqrt_keep_end(), its value a seed freed after it.
; Both runs take the tape's one i32 slot: after the second it holds x (exit role tape_keep).
source_filename = "tape_twice.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@g = local_unnamed_addr global i32 0, align 4

define i32 @tape_twice(i32 noundef %0) local_unnamed_addr {
  %m = call i32 @__cq_mem()
  call void @cqrt_keep_begin(i32 1)
  %v1 = call i32 @cqrt_alloc_i32(i32 %0)
  call void @cqrt_qram_store_i32_hl(i32 %m, i64 ptrtoint (ptr @g to i64), i32 %v1)
  call void @cqrt_free(i32 %v1)
  call void @cqrt_keep_end()
  call void @cqrt_keep_begin(i32 1)
  %2 = add nsw i32 %0, 1
  %v2 = call i32 @cqrt_alloc_i32(i32 %2)
  call void @cqrt_qram_store_i32_hl(i32 %m, i64 ptrtoint (ptr @g to i64), i32 %v2)
  call void @cqrt_free(i32 %v2)
  call void @cqrt_keep_end()
  %3 = load i32, ptr @g, align 4
  ret i32 %3
}

declare i32 @__cq_mem()
declare void @cqrt_keep_begin(i32)
declare void @cqrt_keep_end()
declare i32 @cqrt_alloc_i32(i32)
declare void @cqrt_qram_store_i32_hl(i32, i64, i32)
declare void @cqrt_free(i32)
