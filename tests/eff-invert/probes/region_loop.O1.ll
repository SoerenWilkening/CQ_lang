; ModuleID = 'region_loop.c'
source_filename = "region_loop.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@W = local_unnamed_addr global [4 x i8] c"\05\09\10\13", align 1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 257) i32 @rl_grover(i8 noundef zeroext %0, double noundef %1, double noundef %2, i32 noundef %3) local_unnamed_addr #0 {
  %5 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %5) #4
  store i32 0, ptr %5, align 4
  %6 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #5
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !6
  %7 = icmp sgt i32 %3, 0
  br i1 %7, label %8, label %10

8:                                                ; preds = %4
  %9 = zext nneg i32 %3 to i64
  br label %19

10:                                               ; preds = %37, %4
  %11 = phi i8 [ %6, %4 ], [ %39, %37 ]
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !7
  tail call void @__cq_invert_end() #6
  %12 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %11) #4
  %13 = zext i8 %12 to i32
  %14 = load i8, ptr %5, align 4, !tbaa !8, !range !12, !noundef !13
  %15 = trunc nuw i8 %14 to i1
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #4
  %17 = zext i1 %16 to i32
  %18 = add nuw nsw i32 %17, %13
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %5) #4
  ret i32 %18

19:                                               ; preds = %8, %37
  %20 = phi i64 [ 0, %8 ], [ %40, %37 ]
  %21 = phi i8 [ %6, %8 ], [ %39, %37 ]
  %22 = getelementptr inbounds [4 x i8], ptr @W, i64 0, i64 %20
  %23 = load i8, ptr %22, align 1, !tbaa !14
  %24 = icmp ult i8 %21, %23
  br i1 %24, label %31, label %25

25:                                               ; preds = %19
  %26 = getelementptr inbounds [4 x i8], ptr %5, i64 0, i64 %20
  %27 = load i8, ptr %26, align 1, !tbaa !8, !range !12, !noundef !13
  %28 = trunc nuw i8 %27 to i1
  %29 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %28, double noundef %2) #5
  %30 = zext i1 %29 to i8
  store i8 %30, ptr %26, align 1, !tbaa !8
  br label %31

31:                                               ; preds = %25, %19
  %32 = getelementptr inbounds [4 x i8], ptr %5, i64 0, i64 %20
  %33 = load i8, ptr %32, align 1, !tbaa !8, !range !12, !noundef !13
  %34 = trunc nuw i8 %33 to i1
  br i1 %34, label %35, label %37

35:                                               ; preds = %31
  %36 = load i8, ptr %22, align 1, !tbaa !14
  br label %37

37:                                               ; preds = %31, %35
  %38 = phi i8 [ %36, %35 ], [ 0, %31 ]
  %39 = sub i8 %21, %38
  %40 = add nuw nsw i64 %20, 1
  %41 = icmp eq i64 %40, %9
  br i1 %41, label %10, label %19, !llvm.loop !15
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 257) i32 @rl_carried(i8 noundef zeroext %0, double noundef %1, double noundef %2, i32 noundef %3) local_unnamed_addr #0 {
  %5 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #5
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef %2) #5
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !18
  %7 = icmp sgt i32 %3, 0
  br i1 %7, label %8, label %13

8:                                                ; preds = %4
  %9 = zext i1 %6 to i8
  %10 = zext nneg i32 %3 to i64
  br label %21

11:                                               ; preds = %37
  %12 = trunc nuw i8 %33 to i1
  br label %13

13:                                               ; preds = %11, %4
  %14 = phi i8 [ %5, %4 ], [ %39, %11 ]
  %15 = phi i1 [ %6, %4 ], [ %12, %11 ]
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !19
  tail call void @__cq_invert_end() #6
  %16 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %14) #4
  %17 = zext i8 %16 to i32
  %18 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #4
  %19 = zext i1 %18 to i32
  %20 = add nuw nsw i32 %19, %17
  ret i32 %20

21:                                               ; preds = %8, %37
  %22 = phi i64 [ 0, %8 ], [ %40, %37 ]
  %23 = phi i8 [ %9, %8 ], [ %33, %37 ]
  %24 = phi i8 [ %5, %8 ], [ %39, %37 ]
  %25 = getelementptr inbounds [4 x i8], ptr @W, i64 0, i64 %22
  %26 = load i8, ptr %25, align 1, !tbaa !14
  %27 = icmp ult i8 %24, %26
  br i1 %27, label %32, label %28

28:                                               ; preds = %21
  %29 = trunc nuw i8 %23 to i1
  %30 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %29, double noundef %2) #5
  %31 = zext i1 %30 to i8
  br label %32

32:                                               ; preds = %28, %21
  %33 = phi i8 [ %31, %28 ], [ %23, %21 ]
  %34 = trunc nuw i8 %33 to i1
  br i1 %34, label %35, label %37

35:                                               ; preds = %32
  %36 = load i8, ptr %25, align 1, !tbaa !14
  br label %37

37:                                               ; preds = %32, %35
  %38 = phi i8 [ %36, %35 ], [ 0, %32 ]
  %39 = sub i8 %24, %38
  %40 = add nuw nsw i64 %22, 1
  %41 = icmp eq i64 %40, %10
  br i1 %41, label %11, label %21, !llvm.loop !20
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 511) i32 @rl_acc(i8 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4, i8 noundef zeroext %5, double noundef %6) local_unnamed_addr #0 {
  %8 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #5
  %9 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #5
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !21
  %10 = icmp sgt i32 %4, 0
  br i1 %10, label %11, label %13

11:                                               ; preds = %7
  %12 = zext i8 %9 to i32
  br label %16

13:                                               ; preds = %16, %7
  %14 = phi i8 [ %8, %7 ], [ %21, %16 ]
  %15 = icmp eq i8 %14, %5
  br i1 %15, label %24, label %25

16:                                               ; preds = %11, %16
  %17 = phi i32 [ 0, %11 ], [ %22, %16 ]
  %18 = phi i8 [ %8, %11 ], [ %21, %16 ]
  %19 = lshr i32 %12, %17
  %20 = trunc nuw i32 %19 to i8
  %21 = add i8 %18, %20
  %22 = add nuw nsw i32 %17, 1
  %23 = icmp eq i32 %22, %4
  br i1 %23, label %13, label %16, !llvm.loop !22

24:                                               ; preds = %13
  tail call void @cq_phi(double noundef %6) #4
  br label %25

25:                                               ; preds = %13, %24
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !23
  tail call void @__cq_invert_end() #6
  %26 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %14) #4
  %27 = zext i8 %26 to i32
  %28 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %9) #4
  %29 = zext i8 %28 to i32
  %30 = add nuw nsw i32 %29, %27
  ret i32 %30
}

declare void @cq_phi(double noundef) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 511) i32 @rl_cross(i8 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4, i8 noundef zeroext %5, double noundef %6) local_unnamed_addr #0 {
  %8 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #5
  %9 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #5
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !24
  %10 = icmp sgt i32 %4, 0
  br i1 %10, label %14, label %11

11:                                               ; preds = %14, %7
  %12 = phi i8 [ %8, %7 ], [ %20, %14 ]
  %13 = icmp eq i8 %12, %5
  br i1 %13, label %23, label %24

14:                                               ; preds = %7, %14
  %15 = phi i8 [ %20, %14 ], [ %8, %7 ]
  %16 = phi i32 [ %21, %14 ], [ 0, %7 ]
  %17 = phi i8 [ %15, %14 ], [ 0, %7 ]
  %18 = mul i8 %17, 3
  %19 = xor i8 %18, %9
  %20 = add i8 %15, %19
  %21 = add nuw nsw i32 %16, 1
  %22 = icmp eq i32 %21, %4
  br i1 %22, label %11, label %14, !llvm.loop !25

23:                                               ; preds = %11
  tail call void @cq_phi(double noundef %6) #4
  br label %24

24:                                               ; preds = %11, %23
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !26
  tail call void @__cq_invert_end() #6
  %25 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %12) #4
  %26 = zext i8 %25 to i32
  %27 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %9) #4
  %28 = zext i8 %27 to i32
  %29 = add nuw nsw i32 %28, %26
  ret i32 %29
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @rk_acc(i8 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i8 noundef zeroext %4, double noundef %5) local_unnamed_addr #0 {
  %7 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #5
  %8 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #5
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !27
  %9 = icmp eq i8 %8, 0
  br i1 %9, label %16, label %10

10:                                               ; preds = %6, %10
  %11 = phi i8 [ %14, %10 ], [ %8, %6 ]
  %12 = phi i8 [ %13, %10 ], [ %7, %6 ]
  %13 = add i8 %11, %12
  %14 = lshr i8 %11, 1
  %15 = icmp ult i8 %11, 2
  br i1 %15, label %16, label %10, !llvm.loop !28

16:                                               ; preds = %10, %6
  %17 = phi i8 [ %7, %6 ], [ %13, %10 ]
  %18 = icmp eq i8 %17, %4
  br i1 %18, label %19, label %20

19:                                               ; preds = %16
  tail call void @cq_phi(double noundef %5) #4
  br label %20

20:                                               ; preds = %16, %19
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !29
  tail call void @__cq_invert_end() #6
  %21 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %17) #4
  %22 = zext i8 %21 to i32
  ret i32 %22
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 256) i32 @rc3_acc(i8 noundef zeroext %0, double noundef %1, i8 noundef zeroext %2, double noundef %3, i32 noundef %4, i8 noundef zeroext %5, double noundef %6) local_unnamed_addr #0 {
  %8 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #5
  %9 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %2, double noundef %3) #5
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !30
  %10 = icmp sgt i32 %4, 0
  %11 = icmp ne i8 %9, 0
  %12 = select i1 %10, i1 %11, i1 false
  br i1 %12, label %16, label %13

13:                                               ; preds = %16, %7
  %14 = phi i8 [ %8, %7 ], [ %20, %16 ]
  %15 = icmp eq i8 %14, %5
  br i1 %15, label %26, label %27

16:                                               ; preds = %7, %16
  %17 = phi i32 [ %22, %16 ], [ 0, %7 ]
  %18 = phi i8 [ %21, %16 ], [ %9, %7 ]
  %19 = phi i8 [ %20, %16 ], [ %8, %7 ]
  %20 = add i8 %18, %19
  %21 = lshr i8 %18, 1
  %22 = add nuw nsw i32 %17, 1
  %23 = icmp slt i32 %22, %4
  %24 = icmp ugt i8 %18, 1
  %25 = select i1 %23, i1 %24, i1 false
  br i1 %25, label %16, label %13, !llvm.loop !31

26:                                               ; preds = %13
  tail call void @cq_phi(double noundef %6) #4
  br label %27

27:                                               ; preds = %13, %26
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !32
  tail call void @__cq_invert_end() #6
  %28 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %14) #4
  %29 = zext i8 %28 to i32
  ret i32 %29
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 257) i32 @rk_grover(i8 noundef zeroext %0, double noundef %1, double noundef %2, i8 noundef zeroext %3, double noundef %4) local_unnamed_addr #0 {
  %6 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %6) #4
  store i32 0, ptr %6, align 4
  %7 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %0, double noundef %1) #5
  %8 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %3, double noundef %4) #5
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !33
  %9 = icmp eq i8 %8, 0
  br i1 %9, label %10, label %19

10:                                               ; preds = %39, %5
  %11 = phi i8 [ %7, %5 ], [ %41, %39 ]
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !34
  tail call void @__cq_invert_end() #6
  %12 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %11) #4
  %13 = zext i8 %12 to i32
  %14 = load i8, ptr %6, align 4, !tbaa !8, !range !12, !noundef !13
  %15 = trunc nuw i8 %14 to i1
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #4
  %17 = zext i1 %16 to i32
  %18 = add nuw nsw i32 %17, %13
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %6) #4
  ret i32 %18

19:                                               ; preds = %5, %39
  %20 = phi i8 [ %42, %39 ], [ 0, %5 ]
  %21 = phi i8 [ %41, %39 ], [ %7, %5 ]
  %22 = and i8 %20, 3
  %23 = zext nneg i8 %22 to i64
  %24 = getelementptr inbounds [4 x i8], ptr @W, i64 0, i64 %23
  %25 = load i8, ptr %24, align 1, !tbaa !14
  %26 = icmp ult i8 %21, %25
  br i1 %26, label %33, label %27

27:                                               ; preds = %19
  %28 = getelementptr inbounds [4 x i8], ptr %6, i64 0, i64 %23
  %29 = load i8, ptr %28, align 1, !tbaa !8, !range !12, !noundef !13
  %30 = trunc nuw i8 %29 to i1
  %31 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %30, double noundef %2) #5
  %32 = zext i1 %31 to i8
  store i8 %32, ptr %28, align 1, !tbaa !8
  br label %33

33:                                               ; preds = %27, %19
  %34 = getelementptr inbounds [4 x i8], ptr %6, i64 0, i64 %23
  %35 = load i8, ptr %34, align 1, !tbaa !8, !range !12, !noundef !13
  %36 = trunc nuw i8 %35 to i1
  br i1 %36, label %37, label %39

37:                                               ; preds = %33
  %38 = load i8, ptr %24, align 1, !tbaa !14
  br label %39

39:                                               ; preds = %33, %37
  %40 = phi i8 [ %38, %37 ], [ 0, %33 ]
  %41 = sub i8 %21, %40
  %42 = add nuw i8 %20, 1
  %43 = icmp eq i8 %42, %8
  br i1 %43, label %10, label %19, !llvm.loop !35
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { nounwind }
attributes #5 = { nomerge nounwind }
attributes #6 = { noduplicate nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{i64 2147513970}
!7 = !{i64 2147515049}
!8 = !{!9, !9, i64 0}
!9 = !{!"_Bool", !10, i64 0}
!10 = !{!"omnipotent char", !11, i64 0}
!11 = !{!"Simple C/C++ TBAA"}
!12 = !{i8 0, i8 2}
!13 = !{}
!14 = !{!10, !10, i64 0}
!15 = distinct !{!15, !16, !17}
!16 = !{!"llvm.loop.mustprogress"}
!17 = !{!"llvm.loop.unroll.disable"}
!18 = !{i64 2147518715}
!19 = !{i64 2147519788}
!20 = distinct !{!20, !16, !17}
!21 = !{i64 2147523436}
!22 = distinct !{!22, !16, !17}
!23 = !{i64 2147523492}
!24 = !{i64 2147527134}
!25 = distinct !{!25, !16, !17}
!26 = !{i64 2147527190}
!27 = !{i64 2147530832}
!28 = distinct !{!28, !16, !17}
!29 = !{i64 2147530888}
!30 = !{i64 2147533772}
!31 = distinct !{!31, !16, !17}
!32 = !{i64 2147533828}
!33 = !{i64 2147536724}
!34 = !{i64 2147537815}
!35 = distinct !{!35, !16, !17}
