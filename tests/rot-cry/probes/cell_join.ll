; cq-0gebx (CR rule 5 Same cell): see cell_join.c (clang 19.1.7 -O1). The arms' stores sunk into a join (a phi of values
; through a phi of pointers) and a cell LICM carries through a loop: each rotation is a controlled Ry on the cell handle,
; no load copy, no kept store.
; CHECK join_same: %[[C]] = call i32 @cqrt_cell_i1(
; CHECK join_same: call void @cqrt_ry_i1_controlled(i32 %{{f}}, i32 %[[C]], double 1.000000e+00)
; CHECK-COUNT join_same: cqrt_ry_i1_controlled 2
; CHECK-COUNT join_same: cqrt_cell_i1 2
; CHECK-COUNT join_same: cqrt_qram_ 0
; CHECK join_two_cells: getelementptr inbounds i8, ptr %0, i64 5
; CHECK join_two_cells: getelementptr inbounds i8, ptr %0, i64 4
; CHECK-COUNT join_two_cells: cqrt_ry_i1_controlled 2
; CHECK-COUNT join_two_cells: cqrt_cell_i1 2
; CHECK-COUNT join_two_cells: cqrt_qram_ 0
; CHECK-COUNT loop_carried: cqrt_ry_i1_controlled 1
; CHECK-COUNT loop_carried: cqrt_qram_load 0
; CHECK-COUNT loop_carried: cqrt_qram_store 1
; CHECK-COUNT loop_carried: cqrt_push 2
source_filename = "cell_join.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

%struct.node = type { [3 x i8], [4 x i8] }

; Function Attrs: nounwind ssp uwtable
define void @join_same(ptr nocapture noundef %0, i32 noundef %1) local_unnamed_addr #0 {
  %3 = tail call i32 @cq_theta_si32(i32 noundef %1, double noundef 5.000000e-01) #4
  switch i32 %3, label %18 [
    i32 2, label %4
    i32 3, label %9
  ]

4:                                                ; preds = %2
  %5 = getelementptr inbounds i8, ptr %0, i64 4
  %6 = load i8, ptr %5, align 1, !tbaa !6, !range !10, !noundef !11
  %7 = trunc nuw i8 %6 to i1
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 1.000000e+00) #4
  br label %14

9:                                                ; preds = %2
  %10 = getelementptr inbounds i8, ptr %0, i64 4
  %11 = load i8, ptr %10, align 1, !tbaa !6, !range !10, !noundef !11
  %12 = trunc nuw i8 %11 to i1
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %12, double noundef 5.000000e-01) #4
  br label %14

14:                                               ; preds = %9, %4
  %15 = phi i1 [ %8, %4 ], [ %13, %9 ]
  %16 = phi ptr [ %5, %4 ], [ %10, %9 ]
  %17 = zext i1 %15 to i8
  store i8 %17, ptr %16, align 1, !tbaa !6
  br label %18

18:                                               ; preds = %14, %2
  ret void
}

declare i32 @cq_theta_si32(i32 noundef, double noundef) local_unnamed_addr #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define void @join_two_cells(ptr nocapture noundef %0, i32 noundef %1) local_unnamed_addr #0 {
  %3 = tail call i32 @cq_theta_si32(i32 noundef %1, double noundef 5.000000e-01) #4
  switch i32 %3, label %18 [
    i32 2, label %4
    i32 3, label %9
  ]

4:                                                ; preds = %2
  %5 = getelementptr inbounds i8, ptr %0, i64 4
  %6 = load i8, ptr %5, align 1, !tbaa !6, !range !10, !noundef !11
  %7 = trunc nuw i8 %6 to i1
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 1.000000e+00) #4
  br label %14

9:                                                ; preds = %2
  %10 = getelementptr inbounds i8, ptr %0, i64 5
  %11 = load i8, ptr %10, align 1, !tbaa !6, !range !10, !noundef !11
  %12 = trunc nuw i8 %11 to i1
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %12, double noundef 5.000000e-01) #4
  br label %14

14:                                               ; preds = %9, %4
  %15 = phi i1 [ %8, %4 ], [ %13, %9 ]
  %16 = phi ptr [ %5, %4 ], [ %10, %9 ]
  %17 = zext i1 %15 to i8
  store i8 %17, ptr %16, align 1, !tbaa !6
  br label %18

18:                                               ; preds = %14, %2
  ret void
}

; Function Attrs: nounwind ssp uwtable
define void @loop_carried(i32 noundef %0, i32 noundef %1) local_unnamed_addr #0 {
  %3 = alloca [5 x double], align 16
  %4 = alloca %struct.node, align 1
  call void @llvm.lifetime.start.p0(i64 40, ptr nonnull %3) #5
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 16 dereferenceable(40) %3, i8 0, i64 40, i1 false)
  %5 = getelementptr inbounds i8, ptr %3, i64 8
  store double 3.000000e-01, ptr %5, align 8
  %6 = getelementptr inbounds i8, ptr %3, i64 16
  store double 0x3FE6666666666666, ptr %6, align 16
  %7 = getelementptr inbounds i8, ptr %3, i64 24
  store double 1.100000e+00, ptr %7, align 8
  %8 = getelementptr inbounds i8, ptr %3, i64 32
  store double 1.500000e+00, ptr %8, align 16
  call void @llvm.lifetime.start.p0(i64 7, ptr nonnull %4) #5
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(7) %4, i8 0, i64 7, i1 false)
  %9 = getelementptr inbounds i8, ptr %4, i64 3
  br label %19

10:                                               ; preds = %19
  %11 = tail call i32 @cq_theta_si32(i32 noundef %0, double noundef 5.000000e-01) #4
  %12 = icmp slt i32 %1, 1
  br i1 %12, label %29, label %13

13:                                               ; preds = %10
  %14 = getelementptr inbounds i8, ptr %4, i64 4
  %15 = load i8, ptr %14, align 1, !tbaa !6
  %16 = zext i32 %11 to i64
  %17 = add nuw i32 %1, 1
  %18 = zext i32 %17 to i64
  br label %30

19:                                               ; preds = %2, %19
  %20 = phi i64 [ 0, %2 ], [ %26, %19 ]
  %21 = getelementptr inbounds [4 x i8], ptr %9, i64 0, i64 %20
  %22 = load i8, ptr %21, align 1, !tbaa !6, !range !10, !noundef !11
  %23 = trunc nuw i8 %22 to i1
  %24 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %23, double noundef 0.000000e+00) #4
  %25 = zext i1 %24 to i8
  store i8 %25, ptr %21, align 1, !tbaa !6
  %26 = add nuw nsw i64 %20, 1
  %27 = icmp eq i64 %26, 4
  br i1 %27, label %10, label %19, !llvm.loop !12

28:                                               ; preds = %40
  store i8 %41, ptr %14, align 1, !tbaa !6
  br label %29

29:                                               ; preds = %28, %10
  call void @llvm.lifetime.end.p0(i64 7, ptr nonnull %4) #5
  call void @llvm.lifetime.end.p0(i64 40, ptr nonnull %3) #5
  ret void

30:                                               ; preds = %13, %40
  %31 = phi i64 [ 1, %13 ], [ %42, %40 ]
  %32 = phi i8 [ %15, %13 ], [ %41, %40 ]
  %33 = icmp eq i64 %31, %16
  br i1 %33, label %34, label %40

34:                                               ; preds = %30
  %35 = trunc nuw i8 %32 to i1
  %36 = getelementptr inbounds [5 x double], ptr %3, i64 0, i64 %31
  %37 = load double, ptr %36, align 8, !tbaa !15
  %38 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %35, double noundef %37) #4
  %39 = zext i1 %38 to i8
  br label %40

40:                                               ; preds = %30, %34
  %41 = phi i8 [ %32, %30 ], [ %39, %34 ]
  %42 = add nuw nsw i64 %31, 1
  %43 = icmp eq i64 %42, %18
  br i1 %43, label %28, label %30, !llvm.loop !17
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #2

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #2

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #3 = { mustprogress nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #4 = { nomerge nounwind }
attributes #5 = { nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{!7, !7, i64 0}
!7 = !{!"_Bool", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{i8 0, i8 2}
!11 = !{}
!12 = distinct !{!12, !13, !14}
!13 = !{!"llvm.loop.mustprogress"}
!14 = !{!"llvm.loop.unroll.disable"}
!15 = !{!16, !16, i64 0}
!16 = !{!"double", !8, i64 0}
!17 = distinct !{!17, !13, !14}
