; tests/rt-bus/cell (cq-iyl1a): hand-made. CQ_spec 60_qft's reference with the in-place Ry on cqrt_cell_i1; the load
; copy %26 stays (it is the control of a bus access).
source_filename = "qft.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

define void @qft(ptr nocapture noundef %0, i32 noundef %1, double noundef %2) {
  %4 = call i32 @__cq_mem()
  %5 = icmp sgt i32 %1, 0
  br i1 %5, label %6, label %13

6:; preds = %3
  %7 = zext nneg i32 %1 to i64
  %8 = zext nneg i32 %1 to i64
  %9 = zext nneg i32 %1 to i64
  br label %14

10:; preds = %34, %14
  %11 = add nuw nsw i64 %16, 1
  %12 = icmp eq i64 %20, %8
  br i1 %12, label %13, label %14

13:; preds = %10, %3
  ret void

14:; preds = %6, %10
  %15 = phi i64 [ 0, %6 ], [ %20, %10 ]
  %16 = phi i64 [ 1, %6 ], [ %11, %10 ]
  %17 = getelementptr inbounds i8, ptr %0, i64 %15
  %18 = ptrtoint ptr %17 to i64
  %19 = call i32 @cqrt_cell_i1(i32 %4, i64 %18)
  call void @cqrt_ry_i1(i32 %19, double %2)
  %20 = add nuw nsw i64 %15, 1
  %21 = icmp ult i64 %20, %7
  br i1 %21, label %22, label %10

22:; preds = %14, %34
  %23 = phi i64 [ %35, %34 ], [ %16, %14 ]
  %24 = getelementptr inbounds i8, ptr %0, i64 %23
  %25 = ptrtoint ptr %24 to i64
  %26 = call i32 @cqrt_qram_load_i1_hl(i32 %4, i64 %25)
  %27 = call i32 @cqrt_qram_load_i1_hl_controlled(i32 %26, i32 %4, i64 %18)
  %28 = call i32 @cqrt_alloc_i1(i1 false)
  call void @cqrt_and_i1(i32 %26, i32 %27, i32 %28)
  %29 = sub nuw nsw i64 %23, %15
  %30 = trunc nsw i64 %29 to i32
  %31 = shl nuw i32 1, %30
  %32 = sitofp i32 %31 to double
  %33 = fdiv double %2, %32
  call void @cqrt_rz_i1(i32 %28, double %33)
  call void @cqrt_and_i1(i32 %26, i32 %27, i32 %28)
  call void @cqrt_free(i32 %28)
  call void @cqrt_qram_load_i1_hl_controlled_unc(i32 %27, i32 %26, i32 %4, i64 %18)
  call void @cqrt_free(i32 %27)
  call void @cqrt_qram_load_i1_hl_unc(i32 %26, i32 %4, i64 %25)
  call void @cqrt_free(i32 %26)
  br label %34

34:; preds = %22
  %35 = add nuw nsw i64 %23, 1
  %36 = icmp eq i64 %35, %9
  br i1 %36, label %10, label %22
}

declare i32 @__cq_mem()
declare i32 @cqrt_alloc_i1(i1)
declare void @cqrt_ry_i1(i32, double)
declare void @cqrt_rz_i1(i32, double)
declare void @cqrt_and_i1(i32, i32, i32)
declare void @cqrt_free(i32)
declare void @cqrt_qram_swap_i1_hl(i32, i64, i32)
declare i32 @cqrt_qram_load_i1_hl(i32, i64)
declare i32 @cqrt_qram_load_i1_hl_controlled(i32, i32, i64)
declare void @cqrt_qram_load_i1_hl_controlled_unc(i32, i32, i32, i64)
declare void @cqrt_qram_load_i1_hl_unc(i32, i32, i64)
declare i32 @cqrt_cell_i1(i32, i64)
