; ModuleID = 'tests/loops-classical/probes/r6_inplace.c'
source_filename = "tests/loops-classical/probes/r6_inplace.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@P = internal unnamed_addr constant [4 x i8] c"\12\1B\08\01", align 1
@W = internal unnamed_addr constant [4 x i8] c"\05\10\13\1E", align 1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @ip_one(i1 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4) local_unnamed_addr #0 {
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %0, double noundef %1) #3
  %7 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  %8 = and i32 %4, 3
  %9 = icmp eq i32 %8, 0
  br i1 %9, label %12, label %10

10:                                               ; preds = %5
  %11 = zext nneg i32 %8 to i64
  br label %16

12:                                               ; preds = %22, %5
  %13 = phi i8 [ %7, %5 ], [ %24, %22 ]
  %14 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %13) #4
  %15 = zext i8 %14 to i32
  ret i32 %15

16:                                               ; preds = %10, %22
  %17 = phi i64 [ 0, %10 ], [ %25, %22 ]
  %18 = phi i8 [ %7, %10 ], [ %24, %22 ]
  br i1 %6, label %19, label %22

19:                                               ; preds = %16
  %20 = getelementptr inbounds [4 x i8], ptr @P, i64 0, i64 %17
  %21 = load i8, ptr %20, align 1, !tbaa !6
  br label %22

22:                                               ; preds = %16, %19
  %23 = phi i8 [ %21, %19 ], [ 0, %16 ]
  %24 = add i8 %23, %18
  %25 = add nuw nsw i64 %17, 1
  %26 = icmp eq i64 %25, %11
  br i1 %26, label %12, label %16, !llvm.loop !9
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @ip_chain(i1 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4) local_unnamed_addr #0 {
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %0, double noundef %1) #3
  %7 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  %8 = and i32 %4, 3
  %9 = icmp eq i32 %8, 0
  br i1 %9, label %12, label %10

10:                                               ; preds = %5
  %11 = zext nneg i32 %8 to i64
  br label %16

12:                                               ; preds = %31, %5
  %13 = phi i8 [ %7, %5 ], [ %33, %31 ]
  %14 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %13) #4
  %15 = zext i8 %14 to i32
  ret i32 %15

16:                                               ; preds = %10, %31
  %17 = phi i64 [ 0, %10 ], [ %34, %31 ]
  %18 = phi i8 [ %7, %10 ], [ %33, %31 ]
  br i1 %6, label %19, label %22

19:                                               ; preds = %16
  %20 = getelementptr inbounds [4 x i8], ptr @W, i64 0, i64 %17
  %21 = load i8, ptr %20, align 1, !tbaa !6
  br label %22

22:                                               ; preds = %16, %19
  %23 = phi i8 [ %21, %19 ], [ 0, %16 ]
  %24 = sub i8 %18, %23
  %25 = icmp sgt i8 %24, -1
  br i1 %25, label %27, label %26

26:                                               ; preds = %22
  tail call void @cq_phi(double noundef 2.500000e-01) #4
  br label %27

27:                                               ; preds = %26, %22
  br i1 %6, label %31, label %28

28:                                               ; preds = %27
  %29 = getelementptr inbounds [4 x i8], ptr @P, i64 0, i64 %17
  %30 = load i8, ptr %29, align 1, !tbaa !6
  br label %31

31:                                               ; preds = %27, %28
  %32 = phi i8 [ %30, %28 ], [ 0, %27 ]
  %33 = add i8 %32, %24
  %34 = add nuw nsw i64 %17, 1
  %35 = icmp eq i64 %34, %11
  br i1 %35, label %12, label %16, !llvm.loop !12
}

declare void @cq_phi(double noundef) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @ip_inv(i1 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4) local_unnamed_addr #0 {
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %0, double noundef %1) #3
  %7 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !13
  %8 = and i32 %4, 3
  %9 = icmp eq i32 %8, 0
  br i1 %9, label %12, label %10

10:                                               ; preds = %5
  %11 = zext nneg i32 %8 to i64
  br label %16

12:                                               ; preds = %31, %5
  %13 = phi i8 [ %7, %5 ], [ %33, %31 ]
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !14
  tail call void @__cq_invert_end() #5
  %14 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %13) #4
  %15 = zext i8 %14 to i32
  ret i32 %15

16:                                               ; preds = %10, %31
  %17 = phi i64 [ 0, %10 ], [ %34, %31 ]
  %18 = phi i8 [ %7, %10 ], [ %33, %31 ]
  br i1 %6, label %19, label %22

19:                                               ; preds = %16
  %20 = getelementptr inbounds [4 x i8], ptr @W, i64 0, i64 %17
  %21 = load i8, ptr %20, align 1, !tbaa !6
  br label %22

22:                                               ; preds = %16, %19
  %23 = phi i8 [ %21, %19 ], [ 0, %16 ]
  %24 = sub i8 %18, %23
  %25 = icmp sgt i8 %24, -1
  br i1 %25, label %27, label %26

26:                                               ; preds = %22
  tail call void @cq_phi(double noundef 2.500000e-01) #4
  br label %27

27:                                               ; preds = %26, %22
  br i1 %6, label %31, label %28

28:                                               ; preds = %27
  %29 = getelementptr inbounds [4 x i8], ptr @P, i64 0, i64 %17
  %30 = load i8, ptr %29, align 1, !tbaa !6
  br label %31

31:                                               ; preds = %27, %28
  %32 = phi i8 [ %30, %28 ], [ 0, %27 ]
  %33 = add i8 %32, %24
  %34 = add nuw nsw i64 %17, 1
  %35 = icmp eq i64 %34, %11
  br i1 %35, label %12, label %16, !llvm.loop !15
}

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #2

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @ip_bare(i1 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4) local_unnamed_addr #0 {
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %0, double noundef %1) #3
  %7 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  %8 = and i32 %4, 3
  %9 = icmp eq i32 %8, 0
  br i1 %9, label %12, label %10

10:                                               ; preds = %5
  %11 = zext nneg i32 %8 to i64
  br label %16

12:                                               ; preds = %24, %5
  %13 = phi i8 [ %7, %5 ], [ %25, %24 ]
  %14 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %13) #4
  %15 = zext i8 %14 to i32
  ret i32 %15

16:                                               ; preds = %10, %24
  %17 = phi i64 [ 0, %10 ], [ %26, %24 ]
  %18 = phi i8 [ %7, %10 ], [ %25, %24 ]
  %19 = getelementptr inbounds [4 x i8], ptr @W, i64 0, i64 %17
  %20 = load i8, ptr %19, align 1, !tbaa !6
  %21 = sub i8 %18, %20
  %22 = icmp sgt i8 %21, -1
  br i1 %22, label %24, label %23

23:                                               ; preds = %16
  tail call void @cq_phi(double noundef 2.500000e-01) #4
  br label %24

24:                                               ; preds = %23, %16
  %25 = select i1 %6, i8 %21, i8 %18
  %26 = add nuw nsw i64 %17, 1
  %27 = icmp eq i64 %26, %11
  br i1 %27, label %12, label %16, !llvm.loop !16
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @sou_after(i1 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4) local_unnamed_addr #0 {
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %0, double noundef %1) #3
  %7 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #3
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !17
  %8 = and i32 %4, 3
  %9 = icmp eq i32 %8, 0
  br i1 %9, label %12, label %10

10:                                               ; preds = %5
  %11 = zext nneg i32 %8 to i64
  br label %16

12:                                               ; preds = %29, %5
  %13 = phi i8 [ %7, %5 ], [ %25, %29 ]
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !18
  tail call void @__cq_invert_end() #5
  %14 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %13) #4
  %15 = zext i8 %14 to i32
  ret i32 %15

16:                                               ; preds = %10, %29
  %17 = phi i64 [ 0, %10 ], [ %30, %29 ]
  %18 = phi i8 [ %7, %10 ], [ %25, %29 ]
  %19 = getelementptr inbounds [4 x i8], ptr @W, i64 0, i64 %17
  %20 = load i8, ptr %19, align 1, !tbaa !6
  %21 = sub i8 %18, %20
  %22 = icmp sgt i8 %21, -1
  br i1 %22, label %24, label %23

23:                                               ; preds = %16
  tail call void @cq_phi(double noundef 2.500000e-01) #4
  br label %24

24:                                               ; preds = %23, %16
  %25 = select i1 %6, i8 %21, i8 %18
  %26 = and i8 %21, 1
  %27 = icmp eq i8 %26, 0
  br i1 %27, label %29, label %28

28:                                               ; preds = %24
  tail call void @cq_phi(double noundef 5.000000e-01) #4
  br label %29

29:                                               ; preds = %28, %24
  %30 = add nuw nsw i64 %17, 1
  %31 = icmp eq i64 %30, %11
  br i1 %31, label %12, label %16, !llvm.loop !19
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { nomerge nounwind }
attributes #4 = { nounwind }
attributes #5 = { noduplicate nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{!7, !7, i64 0}
!7 = !{!"omnipotent char", !8, i64 0}
!8 = !{!"Simple C/C++ TBAA"}
!9 = distinct !{!9, !10, !11}
!10 = !{!"llvm.loop.mustprogress"}
!11 = !{!"llvm.loop.unroll.disable"}
!12 = distinct !{!12, !10, !11}
!13 = !{i64 2147520639}
!14 = !{i64 2147520695}
!15 = distinct !{!15, !10, !11}
!16 = distinct !{!16, !10, !11}
!17 = !{i64 2147526387}
!18 = !{i64 2147526443}
!19 = distinct !{!19, !10, !11}
