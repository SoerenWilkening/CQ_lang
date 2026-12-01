; ModuleID = 'tests/eff-invert/probes/region_lineloop.c'
source_filename = "tests/eff-invert/probes/region_lineloop.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@WT = internal unnamed_addr constant [4 x i8] c"\05\06\07\09", align 1

; Function Attrs: nounwind ssp uwtable
define i32 @rll_line() local_unnamed_addr #0 {
  %1 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %1) #4
  store i32 0, ptr %1, align 4
  %2 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %3 = xor i8 %2, 47
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #5
  %5 = zext i1 %4 to i8
  store i8 %5, ptr %1, align 4, !tbaa !6
  %6 = select i1 %4, i8 -5, i8 0
  %7 = add i8 %6, %3
  br label %13

8:                                                ; preds = %24
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !10
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef 1.000000e+00) #5
  %10 = zext i1 %9 to i8
  store i8 %10, ptr %1, align 4, !tbaa !6
  %11 = select i1 %9, i8 -5, i8 0
  %12 = add i8 %11, %26
  br label %30

13:                                               ; preds = %0, %24
  %14 = phi i64 [ 1, %0 ], [ %27, %24 ]
  %15 = phi i8 [ %7, %0 ], [ %26, %24 ]
  %16 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %14
  %17 = load i8, ptr %16, align 1, !tbaa !6, !range !11, !noundef !12
  %18 = trunc nuw i8 %17 to i1
  %19 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %18, double noundef 1.000000e+00) #5
  %20 = zext i1 %19 to i8
  store i8 %20, ptr %16, align 1, !tbaa !6
  br i1 %19, label %21, label %24

21:                                               ; preds = %13
  %22 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %14
  %23 = load i8, ptr %22, align 1, !tbaa !13
  br label %24

24:                                               ; preds = %13, %21
  %25 = phi i8 [ %23, %21 ], [ 0, %13 ]
  %26 = sub i8 %15, %25
  %27 = add nuw nsw i64 %14, 1
  %28 = icmp eq i64 %27, 3
  br i1 %28, label %8, label %13, !llvm.loop !14

29:                                               ; preds = %41
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !17
  tail call void @__cq_invert_end() #6
  br label %50

30:                                               ; preds = %8, %41
  %31 = phi i64 [ 1, %8 ], [ %44, %41 ]
  %32 = phi i8 [ %12, %8 ], [ %43, %41 ]
  %33 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %31
  %34 = load i8, ptr %33, align 1, !tbaa !6, !range !11, !noundef !12
  %35 = trunc nuw i8 %34 to i1
  %36 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %35, double noundef 1.000000e+00) #5
  %37 = zext i1 %36 to i8
  store i8 %37, ptr %33, align 1, !tbaa !6
  br i1 %36, label %38, label %41

38:                                               ; preds = %30
  %39 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %31
  %40 = load i8, ptr %39, align 1, !tbaa !13
  br label %41

41:                                               ; preds = %30, %38
  %42 = phi i8 [ %40, %38 ], [ 0, %30 ]
  %43 = sub i8 %32, %42
  %44 = add nuw nsw i64 %31, 1
  %45 = icmp eq i64 %44, 3
  br i1 %45, label %29, label %30, !llvm.loop !18

46:                                               ; preds = %50
  %47 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %43) #4
  %48 = zext i8 %47 to i32
  %49 = add nuw nsw i32 %58, %48
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %1) #4
  ret i32 %49

50:                                               ; preds = %29, %50
  %51 = phi i64 [ 0, %29 ], [ %59, %50 ]
  %52 = phi i32 [ 0, %29 ], [ %58, %50 ]
  %53 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %51
  %54 = load i8, ptr %53, align 1, !tbaa !6, !range !11, !noundef !12
  %55 = trunc nuw i8 %54 to i1
  %56 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %55) #4
  %57 = zext i1 %56 to i32
  %58 = add nuw nsw i32 %52, %57
  %59 = add nuw nsw i64 %51, 1
  %60 = icmp eq i64 %59, 4
  br i1 %60, label %46, label %50, !llvm.loop !19
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #2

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
!10 = !{i64 2147514203}
!11 = !{i8 0, i8 2}
!12 = !{}
!13 = !{!8, !8, i64 0}
!14 = distinct !{!14, !15, !16}
!15 = !{!"llvm.loop.mustprogress"}
!16 = !{!"llvm.loop.unroll.disable"}
!17 = !{i64 2147516439}
!18 = distinct !{!18, !15, !16}
!19 = distinct !{!19, !15, !16}
