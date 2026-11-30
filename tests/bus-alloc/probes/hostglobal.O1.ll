; ModuleID = 'hostglobal.c'
source_filename = "hostglobal.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@tab = internal unnamed_addr global [4 x double] zeroinitializer, align 16
@tabq = internal unnamed_addr global [4 x double] zeroinitializer, align 16
@tabp = internal unnamed_addr global [4 x double] zeroinitializer, align 16
@tabi = internal unnamed_addr global [4 x i32] zeroinitializer, align 16
@tabc = internal unnamed_addr global [4 x double] zeroinitializer, align 16

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 3) i32 @hg_host(i32 noundef %0) local_unnamed_addr #0 {
  br label %6

2:                                                ; preds = %6
  %3 = and i32 %0, 1
  %4 = icmp ne i32 %3, 0
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef 2.500000e-01) #4
  br label %21

6:                                                ; preds = %1, %6
  %7 = phi i64 [ 0, %1 ], [ %8, %6 ]
  %8 = add nuw nsw i64 %7, 1
  %9 = trunc nuw nsw i64 %8 to i32
  %10 = uitofp nneg i32 %9 to double
  %11 = fmul double %10, 2.500000e-01
  %12 = getelementptr inbounds [4 x double], ptr @tab, i64 0, i64 %7
  store double %11, ptr %12, align 8, !tbaa !6
  %13 = icmp eq i64 %8, 4
  br i1 %13, label %2, label %6, !llvm.loop !10

14:                                               ; preds = %30
  %15 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #5
  %16 = zext i1 %15 to i32
  %17 = trunc nuw i8 %31 to i1
  %18 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %17) #5
  %19 = zext i1 %18 to i32
  %20 = add nuw nsw i32 %19, %16
  ret i32 %20

21:                                               ; preds = %2, %30
  %22 = phi i64 [ 1, %2 ], [ %32, %30 ]
  %23 = phi i8 [ 0, %2 ], [ %31, %30 ]
  br i1 %5, label %24, label %30

24:                                               ; preds = %21
  %25 = trunc nuw i8 %23 to i1
  %26 = getelementptr inbounds [4 x double], ptr @tab, i64 0, i64 %22
  %27 = load double, ptr %26, align 8, !tbaa !6
  %28 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %25, double noundef %27) #4
  %29 = zext i1 %28 to i8
  br label %30

30:                                               ; preds = %21, %24
  %31 = phi i8 [ %29, %24 ], [ %23, %21 ]
  %32 = add nuw nsw i64 %22, 1
  %33 = icmp eq i64 %32, 4
  br i1 %33, label %14, label %21, !llvm.loop !13
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 3) i32 @hg_rail(i32 noundef %0) local_unnamed_addr #0 {
  br label %10

2:                                                ; preds = %10
  %3 = and i32 %0, 1
  %4 = icmp ne i32 %3, 0
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef 2.500000e-01) #4
  %6 = select i1 %5, double 5.000000e-01, double 7.500000e-01
  %7 = and i32 %0, 3
  %8 = zext nneg i32 %7 to i64
  %9 = getelementptr inbounds [4 x double], ptr @tabq, i64 0, i64 %8
  store double %6, ptr %9, align 8, !tbaa !6
  br label %25

10:                                               ; preds = %1, %10
  %11 = phi i64 [ 0, %1 ], [ %12, %10 ]
  %12 = add nuw nsw i64 %11, 1
  %13 = trunc nuw nsw i64 %12 to i32
  %14 = uitofp nneg i32 %13 to double
  %15 = fmul double %14, 2.500000e-01
  %16 = getelementptr inbounds [4 x double], ptr @tabq, i64 0, i64 %11
  store double %15, ptr %16, align 8, !tbaa !6
  %17 = icmp eq i64 %12, 4
  br i1 %17, label %2, label %10, !llvm.loop !14

18:                                               ; preds = %34
  %19 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #5
  %20 = zext i1 %19 to i32
  %21 = trunc nuw i8 %35 to i1
  %22 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %21) #5
  %23 = zext i1 %22 to i32
  %24 = add nuw nsw i32 %23, %20
  ret i32 %24

25:                                               ; preds = %2, %34
  %26 = phi i64 [ 1, %2 ], [ %36, %34 ]
  %27 = phi i8 [ 0, %2 ], [ %35, %34 ]
  br i1 %5, label %28, label %34

28:                                               ; preds = %25
  %29 = trunc nuw i8 %27 to i1
  %30 = getelementptr inbounds [4 x double], ptr @tabq, i64 0, i64 %26
  %31 = load double, ptr %30, align 8, !tbaa !6
  %32 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %29, double noundef %31) #4
  %33 = zext i1 %32 to i8
  br label %34

34:                                               ; preds = %25, %28
  %35 = phi i8 [ %33, %28 ], [ %27, %25 ]
  %36 = add nuw nsw i64 %26, 1
  %37 = icmp eq i64 %36, 4
  br i1 %37, label %18, label %25, !llvm.loop !15
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 3) i32 @hg_pred(i32 noundef %0) local_unnamed_addr #0 {
  br label %7

2:                                                ; preds = %7
  %3 = and i32 %0, 1
  %4 = icmp ne i32 %3, 0
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef 2.500000e-01) #4
  br i1 %5, label %15, label %6

6:                                                ; preds = %15, %2
  br label %27

7:                                                ; preds = %1, %7
  %8 = phi i64 [ 0, %1 ], [ %9, %7 ]
  %9 = add nuw nsw i64 %8, 1
  %10 = trunc nuw nsw i64 %9 to i32
  %11 = uitofp nneg i32 %10 to double
  %12 = fmul double %11, 2.500000e-01
  %13 = getelementptr inbounds [4 x double], ptr @tabp, i64 0, i64 %8
  store double %12, ptr %13, align 8, !tbaa !6
  %14 = icmp eq i64 %9, 4
  br i1 %14, label %2, label %7, !llvm.loop !16

15:                                               ; preds = %2
  %16 = lshr i32 %0, 1
  %17 = and i32 %16, 3
  %18 = zext nneg i32 %17 to i64
  %19 = getelementptr inbounds [4 x double], ptr @tabp, i64 0, i64 %18
  store double 1.250000e-01, ptr %19, align 8, !tbaa !6
  br label %6

20:                                               ; preds = %36
  %21 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #5
  %22 = zext i1 %21 to i32
  %23 = trunc nuw i8 %37 to i1
  %24 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %23) #5
  %25 = zext i1 %24 to i32
  %26 = add nuw nsw i32 %25, %22
  ret i32 %26

27:                                               ; preds = %6, %36
  %28 = phi i64 [ %38, %36 ], [ 1, %6 ]
  %29 = phi i8 [ %37, %36 ], [ 0, %6 ]
  br i1 %5, label %30, label %36

30:                                               ; preds = %27
  %31 = trunc nuw i8 %29 to i1
  %32 = getelementptr inbounds [4 x double], ptr @tabp, i64 0, i64 %28
  %33 = load double, ptr %32, align 8, !tbaa !6
  %34 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %31, double noundef %33) #4
  %35 = zext i1 %34 to i8
  br label %36

36:                                               ; preds = %27, %30
  %37 = phi i8 [ %35, %30 ], [ %29, %27 ]
  %38 = add nuw nsw i64 %28, 1
  %39 = icmp eq i64 %38, 4
  br i1 %39, label %20, label %27, !llvm.loop !17
}

; Function Attrs: nounwind ssp uwtable
define i32 @hg_twin(i32 noundef %0) local_unnamed_addr #0 {
  br label %10

2:                                                ; preds = %10
  %3 = tail call i32 @cq_theta_si32(i32 noundef 0, double noundef 0.000000e+00) #4
  %4 = and i32 %0, 3
  %5 = xor i32 %3, %4
  %6 = tail call fastcc i32 @rd_i(i32 noundef %5)
  %7 = ashr i32 %0, 2
  store i32 %7, ptr getelementptr inbounds (i8, ptr @tabi, i64 4), align 4, !tbaa !18
  %8 = load i32, ptr getelementptr inbounds (i8, ptr @tabi, i64 8), align 8, !tbaa !18
  %9 = icmp eq i32 %6, %8
  br i1 %9, label %16, label %17

10:                                               ; preds = %1, %10
  %11 = phi i64 [ 0, %1 ], [ %12, %10 ]
  %12 = add nuw nsw i64 %11, 1
  %13 = getelementptr inbounds [4 x i32], ptr @tabi, i64 0, i64 %11
  %14 = trunc nuw nsw i64 %12 to i32
  store i32 %14, ptr %13, align 4, !tbaa !18
  %15 = icmp eq i64 %12, 4
  br i1 %15, label %2, label %10, !llvm.loop !20

16:                                               ; preds = %2
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #5
  br label %17

17:                                               ; preds = %16, %2
  %18 = tail call i32 @cq_measure_si32(i32 noundef %5) #5
  ret i32 %18
}

declare i32 @cq_theta_si32(i32 noundef, double noundef) local_unnamed_addr #1

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(read, argmem: none, inaccessiblemem: none) uwtable
define internal fastcc i32 @rd_i(i32 noundef %0) unnamed_addr #2 {
  %2 = load i32, ptr getelementptr inbounds (i8, ptr @tabi, i64 4), align 4, !tbaa !18
  %3 = xor i32 %2, %0
  ret i32 %3
}

declare void @cq_phi(double noundef) local_unnamed_addr #1

declare i32 @cq_measure_si32(i32 noundef) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 3) i32 @hg_ctl(i32 noundef %0) local_unnamed_addr #0 {
  br label %7

2:                                                ; preds = %7
  %3 = and i32 %0, 1
  %4 = icmp ne i32 %3, 0
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef 2.500000e-01) #4
  br i1 %5, label %13, label %6

6:                                                ; preds = %13, %2
  br label %22

7:                                                ; preds = %1, %7
  %8 = phi i32 [ 0, %1 ], [ %9, %7 ]
  %9 = add nuw nsw i32 %8, 1
  %10 = uitofp nneg i32 %9 to double
  %11 = fmul double %10, 2.500000e-01
  tail call fastcc void @fill_c(i32 noundef %8, double noundef %11)
  %12 = icmp eq i32 %9, 4
  br i1 %12, label %2, label %7, !llvm.loop !21

13:                                               ; preds = %2
  %14 = ashr i32 %0, 1
  tail call fastcc void @fill_c(i32 noundef %14, double noundef 1.250000e-01)
  br label %6

15:                                               ; preds = %31
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #5
  %17 = zext i1 %16 to i32
  %18 = trunc nuw i8 %32 to i1
  %19 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %18) #5
  %20 = zext i1 %19 to i32
  %21 = add nuw nsw i32 %20, %17
  ret i32 %21

22:                                               ; preds = %6, %31
  %23 = phi i64 [ %33, %31 ], [ 1, %6 ]
  %24 = phi i8 [ %32, %31 ], [ 0, %6 ]
  br i1 %5, label %25, label %31

25:                                               ; preds = %22
  %26 = trunc nuw i8 %24 to i1
  %27 = getelementptr inbounds [4 x double], ptr @tabc, i64 0, i64 %23
  %28 = load double, ptr %27, align 8, !tbaa !6
  %29 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %26, double noundef %28) #4
  %30 = zext i1 %29 to i8
  br label %31

31:                                               ; preds = %22, %25
  %32 = phi i8 [ %30, %25 ], [ %24, %22 ]
  %33 = add nuw nsw i64 %23, 1
  %34 = icmp eq i64 %33, 4
  br i1 %34, label %15, label %22, !llvm.loop !22
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(write, argmem: none, inaccessiblemem: none) uwtable
define internal fastcc void @fill_c(i32 noundef %0, double noundef %1) unnamed_addr #3 {
  %3 = and i32 %0, 3
  %4 = zext nneg i32 %3 to i64
  %5 = getelementptr inbounds [4 x double], ptr @tabc, i64 0, i64 %4
  store double %1, ptr %5, align 8, !tbaa !6
  ret void
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(read, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(write, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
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
!7 = !{!"double", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = distinct !{!10, !11, !12}
!11 = !{!"llvm.loop.mustprogress"}
!12 = !{!"llvm.loop.unroll.disable"}
!13 = distinct !{!13, !11, !12}
!14 = distinct !{!14, !11, !12}
!15 = distinct !{!15, !11, !12}
!16 = distinct !{!16, !11, !12}
!17 = distinct !{!17, !11, !12}
!18 = !{!19, !19, i64 0}
!19 = !{!"int", !8, i64 0}
!20 = distinct !{!20, !11, !12}
!21 = distinct !{!21, !11, !12}
!22 = distinct !{!22, !11, !12}
