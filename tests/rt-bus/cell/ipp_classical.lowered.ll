; tests/rt-bus/cell (cq-iyl1a): hand-made. The pass's lowering of ../../bus-alloc/probes/inplace_pred.O1.ll at 7eed6b1,
; ipp_classical only, rewritten to the cell handle: the in-place Ry under a flag acts on cqrt_cell_i1 (no swaps, no
; free), and each measured load copy is cqrt_measure_i1 of the cell handle.
source_filename = "inplace_pred.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@TH = internal unnamed_addr constant [4 x double] [double 3.000000e-01, double 5.000000e-01, double 0x3FE6666666666666, double 9.000000e-01], align 16
@__cq_zero.double = private constant double 0.000000e+00, align 8
@__cq_act_ipp_classical = internal global i32 0, align 4
@llvm.global_ctors = appending global [1 x { i32, ptr, ptr }] [{ i32, ptr, ptr } { i32 65535, ptr @__cq_objects, ptr null }]

; Function Attrs: nounwind ssp uwtable
define i32 @ipp_classical(i32 noundef %0) local_unnamed_addr #0 {
  %2 = call i32 @__cq_mem()
  %3 = call ptr @__cq_alloc(i64 4, i64 4)
  %4 = and i32 %0, 1
  %5 = icmp ne i32 %4, 0
  %6 = call i32 @cqrt_alloc_i1(i1 %5)
  call void @cqrt_ry_i1(i32 %6, double 2.500000e-01)
  %7 = ptrtoint ptr %3 to i64
  %8 = call i32 @cqrt_alloc_i32(i32 0)
  call void @cqrt_qram_store_i32_hl(i32 %2, i64 %7, i32 %8)
  br label %9

9:                                                ; preds = %1
  br label %11

10:                                               ; preds = %11
  br label %25

11:                                               ; preds = %11, %9
  %from = phi i32 [ 0, %11 ], [ 1, %9 ]
  %12 = phi i64 [ 0, %9 ], [ %20, %11 ]
  call void @cqrt_push(i32 %from)
  %13 = getelementptr inbounds [4 x i8], ptr %3, i64 0, i64 %12
  %14 = getelementptr inbounds [4 x double], ptr @TH, i64 0, i64 %12
  %15 = ptrtoint ptr %14 to i64
  %cq.hostoff = sub i64 %15, ptrtoint (ptr @TH to i64)
  %cq.hostin = icmp ule i64 %cq.hostoff, 24
  %cq.hostptr = select i1 %cq.hostin, ptr %14, ptr @__cq_zero.double
  %16 = load double, ptr %cq.hostptr, align 8, !tbaa !6
  %17 = ptrtoint ptr %13 to i64
  %18 = call i32 @cqrt_alloc_i1(i1 false)
  call void @cqrt_not_i1(i32 %18)
  call void @cqrt_xor_i1(i32 %6, i32 %18)
  %19 = call i32 @cqrt_cell_i1(i32 %2, i64 %17)
  call void @cqrt_ry_i1_controlled(i32 %18, i32 %19, double %16)
  call void @cqrt_xor_i1(i32 %6, i32 %18)
  call void @cqrt_not_i1(i32 %18)
  call void @cqrt_free(i32 %18)
  %20 = add nuw nsw i64 %12, 1
  %21 = icmp eq i64 %20, 4
  br i1 %21, label %10, label %11

22:                                               ; preds = %25
  %23 = call i1 @cqrt_measure_i1(i32 %6), !cq.measure !10
  %24 = zext i1 %23 to i32
  br label %27

25:                                               ; preds = %10, %25
  %26 = call i32 @cqrt_pop()
  switch i32 %26, label %25 [
    i32 1, label %22
  ]

27:                                               ; preds = %22
  br label %29

28:                                               ; preds = %29
  br label %41

29:                                               ; preds = %29, %27
  %from1 = phi i32 [ 0, %29 ], [ 1, %27 ]
  %30 = phi i64 [ 0, %27 ], [ %38, %29 ]
  %31 = phi i32 [ %24, %27 ], [ %37, %29 ]
  call void @cqrt_push(i32 %from1)
  %32 = getelementptr inbounds [4 x i8], ptr %3, i64 0, i64 %30
  %33 = ptrtoint ptr %32 to i64
  %34 = call i32 @cqrt_cell_i1(i32 %2, i64 %33)
  %35 = call i1 @cqrt_measure_i1(i32 %34), !cq.measure !10
  %36 = zext i1 %35 to i32
  %37 = add nuw nsw i32 %31, %36
  %38 = add nuw nsw i64 %30, 1
  %39 = icmp eq i64 %38, 4
  br i1 %39, label %28, label %29

40:                                               ; preds = %41
  ret i32 %37

41:                                               ; preds = %28, %41
  %42 = call i32 @cqrt_pop()
  switch i32 %42, label %41 [
    i32 1, label %40
  ]
}

; Function Attrs: nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare ptr @__cq_alloc(i64, i64)

declare i32 @cqrt_alloc_i1(i1)

declare void @cqrt_ry_i1(i32, double)

declare i32 @cqrt_alloc_i32(i32)

declare i32 @__cq_mem()

declare void @cqrt_qram_store_i32_hl(i32, i64, i32)

declare void @cqrt_not_i1(i32)

declare void @cqrt_xor_i1(i32, i32)

declare void @cqrt_qram_swap_i1_hl(i32, i64, i32)

declare void @cqrt_ry_i1_controlled(i32, i32, double)

declare void @cqrt_free(i32)

declare void @cqrt_push(i32)

declare i32 @cqrt_pop()

declare i1 @cqrt_measure_i1(i32)

declare i32 @cqrt_qram_load_i1_hl(i32, i64)

declare i32 @cq_template_and_i32_hl(i32, i32)

declare i32 @cq_template_icmp_ne_i32_hl(i32, i32)

declare void @cqrt_copy_i1(i32, i32)

declare void @cqrt_qram_load_i1_hl_unc(i32, i32, i64)

declare void @cq_template_and_i32_hl_unc(i32, i32, i32)

declare void @cqrt_qram_store_i32_hl_controlled(i32, i32, i64, i32)

declare void @cqrt_and_i1(i32, i32, i32)

declare void @cqrt_copy_i1_controlled(i32, i32, i32)

declare i32 @cq_template_zext_i1_to_i32(i32)

declare i32 @cqrt_qram_load_i1_hl_controlled(i32, i32, i64)

declare i32 @cq_template_add_i32(i32, i32)

declare void @cqrt_qram_load_i1_hl_controlled_unc(i32, i32, i32, i64)

declare void @cqrt_copy_i32(i32, i32)

declare void @cq_template_add_i32_unc(i32, i32, i32)

declare void @cq_template_zext_i1_to_i32_unc(i32, i32)

declare i32 @cqrt_alloc_i16(i16)

declare void @cqrt_qram_store_i16_hl(i32, i64, i32)

declare i32 @cq_template_zext_i32_to_i64(i32)

declare i32 @cq_template_add_i64_hl(i32, i64)

declare void @cqrt_qram_swap_i1_controlled(i32, i32, i32, i32)

declare void @__cq_data(i32)

declare void @cq_template_add_i64_hl_unc(i32, i32, i64)

declare void @cq_template_zext_i32_to_i64_unc(i32, i32)

declare void @cqrt_qram_store_i16_hl_controlled(i32, i32, i64, i32)

declare void @cqrt_ry_i32(i32, double)

declare i32 @cqrt_measure_i32(i32)

declare void @cqrt_ry_i32_controlled(i32, i32, double)

declare void @cqrt_copy_i32_controlled(i32, i32, i32)

declare void @__cq_clone_register(ptr, ptr, ptr, ptr, ptr, ptr)

declare void @cqrt_add_i32(i32, i32)

define internal void @__cq_objects() {
  call void @__cq_object(i64 ptrtoint (ptr @TH to i64), i64 32)
  ret void
}

declare void @__cq_object(i64, i64)

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{!7, !7, i64 0}
!7 = !{!"double", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{}

declare i32 @cqrt_cell_i1(i32, i64)
