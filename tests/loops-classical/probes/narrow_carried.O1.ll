; ModuleID = 'tests/loops-classical/probes/narrow_carried.c'
source_filename = "tests/loops-classical/probes/narrow_carried.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@W = internal unnamed_addr constant [4 x i16] [i16 5, i16 600, i16 7000, i16 9], align 2
@P = internal unnamed_addr constant [4 x i16] [i16 -25536, i16 27, i16 8000, i16 1], align 2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 65536) i32 @nc_sub(i1 noundef zeroext %0, double noundef %1, i16 noundef zeroext %2, double noundef %3, i32 noundef %4) local_unnamed_addr #0 {
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %0, double noundef %1) #2
  %7 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %2, double noundef %3) #2
  %8 = and i32 %4, 3
  %9 = icmp eq i32 %8, 0
  br i1 %9, label %15, label %10

10:                                               ; preds = %5
  %11 = zext i16 %7 to i32
  %12 = zext nneg i32 %8 to i64
  br label %19

13:                                               ; preds = %26
  %14 = trunc i32 %28 to i16
  br label %15

15:                                               ; preds = %13, %5
  %16 = phi i16 [ %7, %5 ], [ %14, %13 ]
  %17 = tail call zeroext i16 @cq_measure_ui16(i16 noundef zeroext %16) #3
  %18 = zext i16 %17 to i32
  ret i32 %18

19:                                               ; preds = %10, %26
  %20 = phi i64 [ 0, %10 ], [ %29, %26 ]
  %21 = phi i32 [ %11, %10 ], [ %28, %26 ]
  br i1 %6, label %22, label %26

22:                                               ; preds = %19
  %23 = getelementptr inbounds [4 x i16], ptr @W, i64 0, i64 %20
  %24 = load i16, ptr %23, align 2, !tbaa !6
  %25 = zext i16 %24 to i32
  br label %26

26:                                               ; preds = %19, %22
  %27 = phi i32 [ %25, %22 ], [ 0, %19 ]
  %28 = sub i32 %21, %27
  %29 = add nuw nsw i64 %20, 1
  %30 = icmp eq i64 %29, %12
  br i1 %30, label %13, label %19, !llvm.loop !10
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i16 @cq_theta_ui16(i16 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i16 @cq_measure_ui16(i16 noundef zeroext) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 65536) i32 @nc_mask(i1 noundef zeroext %0, double noundef %1, i16 noundef zeroext %2, double noundef %3, i32 noundef %4) local_unnamed_addr #0 {
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %0, double noundef %1) #2
  %7 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %2, double noundef %3) #2
  %8 = zext i16 %7 to i32
  %9 = and i32 %4, 3
  %10 = icmp eq i32 %9, 0
  br i1 %10, label %13, label %11

11:                                               ; preds = %5
  %12 = zext nneg i32 %9 to i64
  br label %16

13:                                               ; preds = %23, %5
  %14 = phi i32 [ %8, %5 ], [ %26, %23 ]
  %15 = icmp ugt i32 %14, 30000
  br i1 %15, label %29, label %30

16:                                               ; preds = %11, %23
  %17 = phi i64 [ 0, %11 ], [ %27, %23 ]
  %18 = phi i32 [ %8, %11 ], [ %26, %23 ]
  br i1 %6, label %19, label %23

19:                                               ; preds = %16
  %20 = getelementptr inbounds [4 x i16], ptr @P, i64 0, i64 %17
  %21 = load i16, ptr %20, align 2, !tbaa !6
  %22 = zext i16 %21 to i32
  br label %23

23:                                               ; preds = %16, %19
  %24 = phi i32 [ %22, %19 ], [ 0, %16 ]
  %25 = add nuw nsw i32 %24, %18
  %26 = and i32 %25, 65535
  %27 = add nuw nsw i64 %17, 1
  %28 = icmp eq i64 %27, %12
  br i1 %28, label %13, label %16, !llvm.loop !13

29:                                               ; preds = %13
  tail call void @cq_phi(double noundef 5.000000e-01) #3
  br label %30

30:                                               ; preds = %29, %13
  %31 = trunc nuw i32 %14 to i16
  %32 = tail call zeroext i16 @cq_measure_ui16(i16 noundef zeroext %31) #3
  %33 = zext i16 %32 to i32
  ret i32 %33
}

declare void @cq_phi(double noundef) local_unnamed_addr #1

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { nomerge nounwind }
attributes #3 = { nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{!7, !7, i64 0}
!7 = !{!"short", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = distinct !{!10, !11, !12}
!11 = !{!"llvm.loop.mustprogress"}
!12 = !{!"llvm.loop.unroll.disable"}
!13 = distinct !{!13, !11, !12}
