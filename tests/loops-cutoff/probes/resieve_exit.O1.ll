; ModuleID = 'resieve_exit.c'
source_filename = "resieve_exit.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@tab = local_unnamed_addr global [4 x i32] zeroinitializer, align 16
@out = local_unnamed_addr global [4 x i32] zeroinitializer, align 16

; Function Attrs: nounwind ssp uwtable
define i32 @resieve(i32 noundef %0, double noundef %1, i32 noundef %2) local_unnamed_addr #0 {
  %4 = tail call i32 @cq_theta_ui32(i32 noundef %0, double noundef %1) #2
  %5 = and i32 %4, 1
  store i32 %5, ptr @tab, align 16, !tbaa !6
  %6 = lshr i32 %4, 1
  %7 = and i32 %6, 1
  store i32 %7, ptr getelementptr inbounds (i8, ptr @tab, i64 4), align 4, !tbaa !6
  store i32 1, ptr getelementptr inbounds (i8, ptr @tab, i64 8), align 8, !tbaa !6
  %8 = lshr i32 %4, 2
  store i32 %8, ptr getelementptr inbounds (i8, ptr @tab, i64 12), align 4, !tbaa !6
  %9 = and i32 %2, 3
  br label %10

10:                                               ; preds = %25, %3
  %11 = phi i32 [ 0, %3 ], [ %12, %25 ]
  %12 = add i32 %11, 1
  %13 = and i32 %12, 3
  %14 = zext nneg i32 %13 to i64
  %15 = getelementptr inbounds [4 x i32], ptr @tab, i64 0, i64 %14
  %16 = load i32, ptr %15, align 4, !tbaa !6
  %17 = and i32 %16, 1
  %18 = icmp eq i32 %17, 0
  br i1 %18, label %25, label %19

19:                                               ; preds = %10
  %20 = icmp ugt i32 %12, %9
  br i1 %20, label %26, label %21

21:                                               ; preds = %19
  %22 = getelementptr inbounds [4 x i32], ptr @out, i64 0, i64 %14
  %23 = load i32, ptr %22, align 4, !tbaa !6
  %24 = or i32 %23, %12
  store i32 %24, ptr %22, align 4, !tbaa !6
  br label %25

25:                                               ; preds = %21, %10
  br label %10, !llvm.loop !10

26:                                               ; preds = %19
  %27 = load i32, ptr getelementptr inbounds (i8, ptr @out, i64 4), align 4, !tbaa !6
  %28 = load i32, ptr getelementptr inbounds (i8, ptr @out, i64 8), align 8, !tbaa !6
  %29 = add i32 %27, %12
  %30 = add i32 %29, %28
  ret i32 %30
}

declare i32 @cq_theta_ui32(i32 noundef, double noundef) local_unnamed_addr #1

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { nomerge nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{!7, !7, i64 0}
!7 = !{!"int", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = distinct !{!10, !11}
!11 = !{!"llvm.loop.unroll.disable"}
