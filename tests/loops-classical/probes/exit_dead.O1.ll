; ModuleID = 'exit_dead.c'
source_filename = "exit_dead.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define i32 @f(i32 noundef %0, double noundef %1, i32 noundef %2, i32 noundef %3) local_unnamed_addr #0 {
  %5 = tail call i32 @cq_theta_ui32(i32 noundef %0, double noundef %1) #3
  %6 = and i32 %2, 15
  %7 = add nuw nsw i32 %6, 1
  %8 = icmp ult i32 %6, 3
  br i1 %8, label %13, label %9

9:                                                ; preds = %4
  %10 = icmp ult i32 %3, 4
  %11 = tail call i32 @llvm.umin.i32(i32 %7, i32 4)
  %12 = add nsw i32 %11, -1
  br label %16

13:                                               ; preds = %22, %4
  %14 = phi i32 [ %7, %4 ], [ %12, %22 ]
  %15 = mul nuw nsw i32 %14, 3
  br label %25

16:                                               ; preds = %9, %22
  %17 = phi i32 [ %5, %9 ], [ %19, %22 ]
  %18 = phi i32 [ %7, %9 ], [ %23, %22 ]
  %19 = add i32 %17, %18
  %20 = icmp eq i32 %18, 9
  br i1 %20, label %30, label %21

21:                                               ; preds = %16
  br i1 %10, label %25, label %22

22:                                               ; preds = %21
  %23 = add nsw i32 %18, -1
  %24 = icmp ult i32 %18, 5
  br i1 %24, label %13, label %16, !llvm.loop !6

25:                                               ; preds = %21, %13
  %26 = phi i32 [ %14, %13 ], [ %7, %21 ]
  %27 = phi i32 [ %15, %13 ], [ %3, %21 ]
  %28 = add i32 %26, %3
  %29 = add i32 %28, %27
  br label %30

30:                                               ; preds = %16, %25
  %31 = phi i32 [ %29, %25 ], [ %19, %16 ]
  ret i32 %31
}

declare i32 @cq_theta_ui32(i32 noundef, double noundef) local_unnamed_addr #1

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare i32 @llvm.umin.i32(i32, i32) #2

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #3 = { nomerge nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = distinct !{!6, !7}
!7 = !{!"llvm.loop.unroll.disable"}
