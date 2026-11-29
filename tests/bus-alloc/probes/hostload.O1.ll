; ModuleID = 'hostload.c'
source_filename = "hostload.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@WT = internal unnamed_addr constant [8 x i8] c"\05\10\10\13\13\1E\14\1E", align 1
@TH = internal unnamed_addr constant [8 x double] [double 1.000000e-01, double 2.000000e-01, double 3.000000e-01, double 4.000000e-01, double 5.000000e-01, double 6.000000e-01, double 0x3FE6666666666666, double 8.000000e-01], align 16
@T = internal unnamed_addr constant [8 x i32] [i32 3, i32 1, i32 4, i32 1, i32 5, i32 9, i32 2, i32 6], align 16

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 257) i32 @hl_table(i32 noundef %0, i32 noundef %1) local_unnamed_addr #0 {
  %3 = and i32 %0, 1
  %4 = icmp ne i32 %3, 0
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef 2.500000e-01) #2
  %6 = trunc i32 %1 to i8
  %7 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext %6, double noundef 2.500000e-01) #3
  br label %14

8:                                                ; preds = %20
  %9 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #3
  %10 = zext i1 %9 to i32
  %11 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %22) #3
  %12 = zext i8 %11 to i32
  %13 = add nuw nsw i32 %12, %10
  ret i32 %13

14:                                               ; preds = %2, %20
  %15 = phi i64 [ 0, %2 ], [ %23, %20 ]
  %16 = phi i8 [ %7, %2 ], [ %22, %20 ]
  br i1 %5, label %17, label %20

17:                                               ; preds = %14
  %18 = getelementptr inbounds [8 x i8], ptr @WT, i64 0, i64 %15
  %19 = load i8, ptr %18, align 1, !tbaa !6
  br label %20

20:                                               ; preds = %14, %17
  %21 = phi i8 [ %19, %17 ], [ 0, %14 ]
  %22 = sub i8 %16, %21
  %23 = add nuw nsw i64 %15, 1
  %24 = icmp eq i64 %23, 8
  br i1 %24, label %8, label %14, !llvm.loop !10
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i8 @cq_theta_reg(i8 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #1

declare zeroext i8 @cq_measure_reg(i8 noundef zeroext) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 3) i32 @hl_angle(i32 noundef %0) local_unnamed_addr #0 {
  %2 = and i32 %0, 1
  %3 = icmp ne i32 %2, 0
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef 2.500000e-01) #2
  br label %12

5:                                                ; preds = %21
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %4) #3
  %7 = zext i1 %6 to i32
  %8 = trunc nuw i8 %22 to i1
  %9 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %8) #3
  %10 = zext i1 %9 to i32
  %11 = add nuw nsw i32 %10, %7
  ret i32 %11

12:                                               ; preds = %1, %21
  %13 = phi i64 [ 0, %1 ], [ %23, %21 ]
  %14 = phi i8 [ 0, %1 ], [ %22, %21 ]
  br i1 %4, label %15, label %21

15:                                               ; preds = %12
  %16 = trunc nuw i8 %14 to i1
  %17 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %13
  %18 = load double, ptr %17, align 8, !tbaa !13
  %19 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %16, double noundef %18) #2
  %20 = zext i1 %19 to i8
  br label %21

21:                                               ; preds = %12, %15
  %22 = phi i8 [ %20, %15 ], [ %14, %12 ]
  %23 = add nuw nsw i64 %13, 1
  %24 = icmp eq i64 %23, 8
  br i1 %24, label %5, label %12, !llvm.loop !15
}

; Function Attrs: nounwind ssp uwtable
define i32 @hl_oob(i32 noundef %0) local_unnamed_addr #0 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 2.500000e-01) #2
  br i1 %2, label %3, label %10

3:                                                ; preds = %1
  %4 = icmp slt i32 %0, 4
  %5 = sext i32 %0 to i64
  %6 = add nsw i64 %5, -1073741824
  %7 = select i1 %4, i64 %5, i64 %6
  %8 = getelementptr inbounds [8 x i32], ptr @T, i64 0, i64 %7
  %9 = load i32, ptr %8, align 4, !tbaa !16
  br label %10

10:                                               ; preds = %3, %1
  %11 = phi i32 [ %9, %3 ], [ 0, %1 ]
  %12 = tail call i32 @cq_measure_si32(i32 noundef %11) #3
  %13 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #3
  %14 = zext i1 %13 to i32
  %15 = add nsw i32 %12, %14
  ret i32 %15
}

declare i32 @cq_measure_si32(i32 noundef) local_unnamed_addr #1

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
!7 = !{!"_BitInt(8)", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = distinct !{!10, !11, !12}
!11 = !{!"llvm.loop.mustprogress"}
!12 = !{!"llvm.loop.unroll.disable"}
!13 = !{!14, !14, i64 0}
!14 = !{!"double", !8, i64 0}
!15 = distinct !{!15, !11, !12}
!16 = !{!17, !17, i64 0}
!17 = !{!"int", !8, i64 0}
