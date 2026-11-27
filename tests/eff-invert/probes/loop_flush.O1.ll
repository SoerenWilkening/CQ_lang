; ModuleID = 'loop_flush.c'
source_filename = "loop_flush.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @lf_meas(i8 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4, i8 noundef zeroext %5, double noundef %6) local_unnamed_addr #0 {
  %8 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #3
  %9 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  tail call void @__cq_invert_begin() #4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !6
  %10 = icmp sgt i32 %4, 0
  br i1 %10, label %14, label %11

11:                                               ; preds = %23, %7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !7
  tail call void @__cq_invert_end() #4
  %12 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %8) #5
  %13 = zext i8 %12 to i32
  ret i32 %13

14:                                               ; preds = %7, %23
  %15 = phi i32 [ %24, %23 ], [ 0, %7 ]
  %16 = trunc i32 %15 to i8
  %17 = add i8 %16, 3
  %18 = mul i8 %17, %8
  %19 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %9) #5
  %20 = add i8 %19, %5
  %21 = icmp eq i8 %18, %20
  br i1 %21, label %22, label %23

22:                                               ; preds = %14
  tail call void @cq_phi(double noundef %6) #5
  br label %23

23:                                               ; preds = %22, %14
  %24 = add nuw nsw i32 %15, 1
  %25 = icmp eq i32 %24, %4
  br i1 %25, label %11, label %14, !llvm.loop !8
}

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #2

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #1

declare void @cq_phi(double noundef) local_unnamed_addr #1

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @lf_pre(i8 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4, i8 noundef zeroext %5, double noundef %6) local_unnamed_addr #0 {
  %8 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #3
  %9 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  tail call void @__cq_invert_begin() #4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !11
  %10 = icmp sgt i32 %4, 0
  br i1 %10, label %14, label %11

11:                                               ; preds = %22, %7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !12
  tail call void @__cq_invert_end() #4
  %12 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %8) #5
  %13 = zext i8 %12 to i32
  ret i32 %13

14:                                               ; preds = %7, %22
  %15 = phi i32 [ %25, %22 ], [ 0, %7 ]
  %16 = phi i8 [ %24, %22 ], [ %5, %7 ]
  %17 = trunc i32 %15 to i8
  %18 = add i8 %17, 3
  %19 = mul i8 %18, %8
  %20 = icmp eq i8 %19, %16
  br i1 %20, label %21, label %22

21:                                               ; preds = %14
  tail call void @cq_phi(double noundef %6) #5
  br label %22

22:                                               ; preds = %21, %14
  %23 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %9) #5
  %24 = add i8 %23, %16
  %25 = add nuw nsw i32 %15, 1
  %26 = icmp eq i32 %25, %4
  br i1 %26, label %11, label %14, !llvm.loop !13
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @lf_k(i8 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i8 noundef zeroext %4, double noundef %5, i8 noundef zeroext %6, double noundef %7) local_unnamed_addr #0 {
  %9 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #3
  %10 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  %11 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %4, double noundef %5) #3
  tail call void @__cq_invert_begin() #4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !14
  %12 = icmp eq i8 %11, 0
  br i1 %12, label %24, label %13

13:                                               ; preds = %8, %21
  %14 = phi i8 [ %22, %21 ], [ %11, %8 ]
  %15 = add i8 %14, 3
  %16 = mul i8 %15, %9
  %17 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %10) #5
  %18 = add i8 %17, %6
  %19 = icmp eq i8 %16, %18
  br i1 %19, label %20, label %21

20:                                               ; preds = %13
  tail call void @cq_phi(double noundef %7) #5
  br label %21

21:                                               ; preds = %20, %13
  %22 = lshr i8 %14, 1
  %23 = icmp ult i8 %14, 2
  br i1 %23, label %24, label %13, !llvm.loop !15

24:                                               ; preds = %21, %8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !16
  tail call void @__cq_invert_end() #4
  %25 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %9) #5
  %26 = zext i8 %25 to i32
  ret i32 %26
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @lf_c3(i8 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i8 noundef zeroext %4, double noundef %5, i32 noundef %6, i8 noundef zeroext %7, double noundef %8) local_unnamed_addr #0 {
  %10 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #3
  %11 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  %12 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %4, double noundef %5) #3
  tail call void @__cq_invert_begin() #4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !17
  %13 = icmp sgt i32 %6, 0
  %14 = icmp ne i8 %12, 0
  %15 = select i1 %13, i1 %14, i1 false
  br i1 %15, label %19, label %16

16:                                               ; preds = %28, %9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !18
  tail call void @__cq_invert_end() #4
  %17 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %10) #5
  %18 = zext i8 %17 to i32
  ret i32 %18

19:                                               ; preds = %9, %28
  %20 = phi i32 [ %30, %28 ], [ 0, %9 ]
  %21 = phi i8 [ %29, %28 ], [ %12, %9 ]
  %22 = add i8 %21, 3
  %23 = mul i8 %22, %10
  %24 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %11) #5
  %25 = add i8 %24, %7
  %26 = icmp eq i8 %23, %25
  br i1 %26, label %27, label %28

27:                                               ; preds = %19
  tail call void @cq_phi(double noundef %8) #5
  br label %28

28:                                               ; preds = %27, %19
  %29 = lshr i8 %21, 1
  %30 = add nuw nsw i32 %20, 1
  %31 = icmp slt i32 %30, %6
  %32 = icmp ugt i8 %21, 1
  %33 = select i1 %31, i1 %32, i1 false
  br i1 %33, label %19, label %16, !llvm.loop !19
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { nomerge nounwind }
attributes #4 = { noduplicate nounwind }
attributes #5 = { nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{i64 2147513417}
!7 = !{i64 2147514231}
!8 = distinct !{!8, !9, !10}
!9 = !{!"llvm.loop.mustprogress"}
!10 = !{!"llvm.loop.unroll.disable"}
!11 = !{i64 2147517115}
!12 = !{i64 2147517929}
!13 = distinct !{!13, !9, !10}
!14 = !{i64 2147521828}
!15 = distinct !{!15, !9, !10}
!16 = !{i64 2147522642}
!17 = !{i64 2147526541}
!18 = !{i64 2147527355}
!19 = distinct !{!19, !9, !10}
