; ModuleID = 'tests/eff-invert/probes/region_one_item.c'
source_filename = "tests/eff-invert/probes/region_one_item.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define noundef i32 @roi_one() local_unnamed_addr #0 {
  %1 = alloca [2 x i8], align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %1) #4
  store i16 0, ptr %1, align 2
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %3 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %4 = xor i8 %3, 77
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 2.090000e+00) #5
  %6 = zext i1 %5 to i8
  %7 = select i1 %5, i8 -5, i8 0
  %8 = add i8 %7, %4
  store i8 %6, ptr %1, align 2, !tbaa !6
  %9 = select i1 %2, i8 0, i8 -16
  %10 = getelementptr inbounds i8, ptr %1, i64 1
  %11 = load i8, ptr %10, align 1, !tbaa !6
  %12 = add i8 %8, %9
  %13 = icmp sgt i8 %12, -1
  br i1 %13, label %14, label %18

14:                                               ; preds = %0
  %15 = trunc nuw i8 %11 to i1
  %16 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %15, double noundef 2.090000e+00) #5
  %17 = zext i1 %16 to i8
  br label %18

18:                                               ; preds = %14, %0
  %19 = phi i8 [ %17, %14 ], [ %11, %0 ]
  %20 = trunc nuw i8 %19 to i1
  %21 = select i1 %20, i8 0, i8 16
  %22 = add i8 %21, %12
  store i8 %19, ptr %10, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !10
  %23 = load i8, ptr %1, align 2, !tbaa !6
  %24 = trunc nuw i8 %23 to i1
  %25 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %24, double noundef 2.090000e+00) #5
  %26 = zext i1 %25 to i8
  %27 = select i1 %25, i8 -5, i8 0
  %28 = add i8 %27, %22
  store i8 %26, ptr %1, align 2, !tbaa !6
  %29 = select i1 %2, i8 0, i8 -16
  %30 = getelementptr inbounds i8, ptr %1, i64 1
  %31 = load i8, ptr %30, align 1, !tbaa !6
  %32 = add i8 %28, %29
  %33 = icmp sgt i8 %32, -1
  br i1 %33, label %34, label %38

34:                                               ; preds = %18
  %35 = trunc nuw i8 %31 to i1
  %36 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %35, double noundef 2.090000e+00) #5
  %37 = zext i1 %36 to i8
  br label %38

38:                                               ; preds = %34, %18
  %39 = phi i8 [ %37, %34 ], [ %31, %18 ]
  store i8 %39, ptr %30, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !11
  tail call void @__cq_invert_end() #6
  br label %47

40:                                               ; preds = %47
  %41 = trunc nuw i8 %39 to i1
  %42 = select i1 %41, i8 0, i8 16
  %43 = add i8 %42, %32
  %44 = xor i1 %2, true
  %45 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %44) #4
  %46 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %43) #4
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %1) #4
  ret i32 0

47:                                               ; preds = %38, %47
  %48 = phi i64 [ 0, %38 ], [ %53, %47 ]
  %49 = getelementptr inbounds [2 x i8], ptr %1, i64 0, i64 %48
  %50 = load i8, ptr %49, align 1, !tbaa !6, !range !12, !noundef !13
  %51 = trunc nuw i8 %50 to i1
  %52 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %51) #4
  %53 = add nuw nsw i64 %48, 1
  %54 = icmp eq i64 %48, 0
  br i1 %54, label %47, label %40, !llvm.loop !14
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define noundef i32 @roi_two() local_unnamed_addr #0 {
  %1 = alloca [2 x i8], align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %1) #4
  store i16 0, ptr %1, align 2
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %3 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %4 = xor i8 %3, 77
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 2.090000e+00) #5
  %6 = zext i1 %5 to i8
  %7 = select i1 %5, i8 -5, i8 0
  %8 = add i8 %7, %4
  store i8 %6, ptr %1, align 2, !tbaa !6
  %9 = select i1 %2, i8 0, i8 -16
  %10 = getelementptr inbounds i8, ptr %1, i64 1
  %11 = load i8, ptr %10, align 1, !tbaa !6
  %12 = add i8 %8, %9
  %13 = icmp sgt i8 %12, -1
  br i1 %13, label %14, label %18

14:                                               ; preds = %0
  %15 = trunc nuw i8 %11 to i1
  %16 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %15, double noundef 2.090000e+00) #5
  %17 = zext i1 %16 to i8
  br label %18

18:                                               ; preds = %14, %0
  %19 = phi i8 [ %17, %14 ], [ %11, %0 ]
  %20 = trunc nuw i8 %19 to i1
  %21 = select i1 %20, i8 0, i8 16
  %22 = add i8 %21, %12
  store i8 %19, ptr %10, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !17
  %23 = select i1 %2, i8 0, i8 -16
  %24 = getelementptr inbounds i8, ptr %1, i64 1
  %25 = add i8 %22, %23
  %26 = icmp sgt i8 %25, -1
  br i1 %26, label %27, label %31

27:                                               ; preds = %18
  %28 = trunc nuw i8 %19 to i1
  %29 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %28, double noundef 2.090000e+00) #5
  %30 = zext i1 %29 to i8
  br label %31

31:                                               ; preds = %27, %18
  %32 = phi i8 [ %30, %27 ], [ %19, %18 ]
  store i8 %32, ptr %24, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !18
  tail call void @__cq_invert_end() #6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !19
  %33 = load i8, ptr %1, align 2, !tbaa !6
  %34 = trunc nuw i8 %33 to i1
  %35 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %34, double noundef 2.090000e+00) #5
  %36 = zext i1 %35 to i8
  store i8 %36, ptr %1, align 2, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !20
  tail call void @__cq_invert_end() #6
  br label %46

37:                                               ; preds = %46
  %38 = select i1 %35, i8 -5, i8 0
  %39 = trunc nuw i8 %32 to i1
  %40 = select i1 %39, i8 0, i8 16
  %41 = add i8 %40, %25
  %42 = add i8 %38, %41
  %43 = xor i1 %2, true
  %44 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %43) #4
  %45 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %42) #4
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %1) #4
  ret i32 0

46:                                               ; preds = %31, %46
  %47 = phi i64 [ 0, %31 ], [ %52, %46 ]
  %48 = getelementptr inbounds [2 x i8], ptr %1, i64 0, i64 %47
  %49 = load i8, ptr %48, align 1, !tbaa !6, !range !12, !noundef !13
  %50 = trunc nuw i8 %49 to i1
  %51 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %50) #4
  %52 = add nuw nsw i64 %47, 1
  %53 = icmp eq i64 %47, 0
  br i1 %53, label %46, label %37, !llvm.loop !21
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
!6 = !{!7, !7, i64 0}
!7 = !{!"_Bool", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{i64 2147674724}
!11 = !{i64 2147677095}
!12 = !{i8 0, i8 2}
!13 = !{}
!14 = distinct !{!14, !15, !16}
!15 = !{!"llvm.loop.mustprogress"}
!16 = !{!"llvm.loop.unroll.disable"}
!17 = !{i64 2147683854}
!18 = !{i64 2147685098}
!19 = !{i64 2147685194}
!20 = !{i64 2147686377}
!21 = distinct !{!21, !15, !16}
