; ModuleID = 'region_loops.c'
source_filename = "region_loops.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@WT = internal unnamed_addr constant [4 x i8] c"\05\06\07\09", align 1
@PR = internal unnamed_addr constant [4 x i8] c"\03\02\04\01", align 1

; Function Attrs: nounwind ssp uwtable
define i32 @rls_two() local_unnamed_addr #0 {
  %1 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %1) #4
  store i32 0, ptr %1, align 4
  %2 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  br label %3

3:                                                ; preds = %0, %14
  %4 = phi i64 [ 0, %0 ], [ %17, %14 ]
  %5 = phi i8 [ %2, %0 ], [ %16, %14 ]
  %6 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %4
  %7 = load i8, ptr %6, align 1, !tbaa !6, !range !10, !noundef !11
  %8 = trunc nuw i8 %7 to i1
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %8, double noundef 1.000000e+00) #5
  %10 = zext i1 %9 to i8
  store i8 %10, ptr %6, align 1, !tbaa !6
  br i1 %9, label %11, label %14

11:                                               ; preds = %3
  %12 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %4
  %13 = load i8, ptr %12, align 1, !tbaa !12
  br label %14

14:                                               ; preds = %3, %11
  %15 = phi i8 [ %13, %11 ], [ 0, %3 ]
  %16 = sub i8 %5, %15
  %17 = add nuw nsw i64 %4, 1
  %18 = icmp eq i64 %4, 0
  br i1 %18, label %3, label %20, !llvm.loop !13

19:                                               ; preds = %31
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !16
  br label %36

20:                                               ; preds = %14, %31
  %21 = phi i64 [ %34, %31 ], [ 2, %14 ]
  %22 = phi i8 [ %33, %31 ], [ %16, %14 ]
  %23 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %21
  %24 = load i8, ptr %23, align 1, !tbaa !6, !range !10, !noundef !11
  %25 = trunc nuw i8 %24 to i1
  %26 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %25, double noundef 1.000000e+00) #5
  %27 = zext i1 %26 to i8
  store i8 %27, ptr %23, align 1, !tbaa !6
  br i1 %26, label %31, label %28

28:                                               ; preds = %20
  %29 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %21
  %30 = load i8, ptr %29, align 1, !tbaa !12
  br label %31

31:                                               ; preds = %20, %28
  %32 = phi i8 [ %30, %28 ], [ 0, %20 ]
  %33 = add i8 %32, %22
  %34 = add nuw nsw i64 %21, 1
  %35 = icmp eq i64 %34, 4
  br i1 %35, label %19, label %20, !llvm.loop !17

36:                                               ; preds = %19, %47
  %37 = phi i64 [ 0, %19 ], [ %50, %47 ]
  %38 = phi i8 [ %33, %19 ], [ %49, %47 ]
  %39 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %37
  %40 = load i8, ptr %39, align 1, !tbaa !6, !range !10, !noundef !11
  %41 = trunc nuw i8 %40 to i1
  %42 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %41, double noundef 1.000000e+00) #5
  %43 = zext i1 %42 to i8
  store i8 %43, ptr %39, align 1, !tbaa !6
  br i1 %42, label %44, label %47

44:                                               ; preds = %36
  %45 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %37
  %46 = load i8, ptr %45, align 1, !tbaa !12
  br label %47

47:                                               ; preds = %36, %44
  %48 = phi i8 [ %46, %44 ], [ 0, %36 ]
  %49 = sub i8 %38, %48
  %50 = add nuw nsw i64 %37, 1
  %51 = icmp eq i64 %37, 0
  br i1 %51, label %36, label %53, !llvm.loop !18

52:                                               ; preds = %64
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !19
  tail call void @__cq_invert_end() #6
  br label %73

53:                                               ; preds = %47, %64
  %54 = phi i64 [ %67, %64 ], [ 2, %47 ]
  %55 = phi i8 [ %66, %64 ], [ %49, %47 ]
  %56 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %54
  %57 = load i8, ptr %56, align 1, !tbaa !6, !range !10, !noundef !11
  %58 = trunc nuw i8 %57 to i1
  %59 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %58, double noundef 1.000000e+00) #5
  %60 = zext i1 %59 to i8
  store i8 %60, ptr %56, align 1, !tbaa !6
  br i1 %59, label %64, label %61

61:                                               ; preds = %53
  %62 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %54
  %63 = load i8, ptr %62, align 1, !tbaa !12
  br label %64

64:                                               ; preds = %53, %61
  %65 = phi i8 [ %63, %61 ], [ 0, %53 ]
  %66 = add i8 %65, %55
  %67 = add nuw nsw i64 %54, 1
  %68 = icmp eq i64 %67, 4
  br i1 %68, label %52, label %53, !llvm.loop !20

69:                                               ; preds = %73
  %70 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %66) #4
  %71 = zext i8 %70 to i32
  %72 = add nuw nsw i32 %81, %71
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %1) #4
  ret i32 %72

73:                                               ; preds = %52, %73
  %74 = phi i64 [ 0, %52 ], [ %82, %73 ]
  %75 = phi i32 [ 0, %52 ], [ %81, %73 ]
  %76 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %74
  %77 = load i8, ptr %76, align 1, !tbaa !6, !range !10, !noundef !11
  %78 = trunc nuw i8 %77 to i1
  %79 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %78) #4
  %80 = zext i1 %79 to i32
  %81 = add nuw nsw i32 %75, %80
  %82 = add nuw nsw i64 %74, 1
  %83 = icmp eq i64 %82, 4
  br i1 %83, label %69, label %73, !llvm.loop !21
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

; Function Attrs: nounwind ssp uwtable
define i32 @rls_three() local_unnamed_addr #0 {
  %1 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %1) #4
  store i32 0, ptr %1, align 4
  %2 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  br label %3

3:                                                ; preds = %0, %14
  %4 = phi i64 [ 0, %0 ], [ %17, %14 ]
  %5 = phi i8 [ %2, %0 ], [ %16, %14 ]
  %6 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %4
  %7 = load i8, ptr %6, align 1, !tbaa !6, !range !10, !noundef !11
  %8 = trunc nuw i8 %7 to i1
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %8, double noundef 1.000000e+00) #5
  %10 = zext i1 %9 to i8
  store i8 %10, ptr %6, align 1, !tbaa !6
  br i1 %9, label %11, label %14

11:                                               ; preds = %3
  %12 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %4
  %13 = load i8, ptr %12, align 1, !tbaa !12
  br label %14

14:                                               ; preds = %3, %11
  %15 = phi i8 [ %13, %11 ], [ 0, %3 ]
  %16 = sub i8 %5, %15
  %17 = add nuw nsw i64 %4, 1
  %18 = icmp eq i64 %4, 0
  br i1 %18, label %3, label %19, !llvm.loop !22

19:                                               ; preds = %14, %30
  %20 = phi i64 [ %33, %30 ], [ 2, %14 ]
  %21 = phi i8 [ %32, %30 ], [ %16, %14 ]
  %22 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %20
  %23 = load i8, ptr %22, align 1, !tbaa !6, !range !10, !noundef !11
  %24 = trunc nuw i8 %23 to i1
  %25 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %24, double noundef 1.000000e+00) #5
  %26 = zext i1 %25 to i8
  store i8 %26, ptr %22, align 1, !tbaa !6
  br i1 %25, label %30, label %27

27:                                               ; preds = %19
  %28 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %20
  %29 = load i8, ptr %28, align 1, !tbaa !12
  br label %30

30:                                               ; preds = %19, %27
  %31 = phi i8 [ %29, %27 ], [ 0, %19 ]
  %32 = add i8 %31, %21
  %33 = add nuw nsw i64 %20, 1
  %34 = icmp eq i64 %33, 4
  br i1 %34, label %36, label %19, !llvm.loop !23

35:                                               ; preds = %45
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !24
  br label %50

36:                                               ; preds = %30, %45
  %37 = phi i64 [ %48, %45 ], [ 0, %30 ]
  %38 = phi i8 [ %47, %45 ], [ %32, %30 ]
  %39 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %37
  %40 = load i8, ptr %39, align 1, !tbaa !6, !range !10, !noundef !11
  %41 = trunc nuw i8 %40 to i1
  br i1 %41, label %42, label %45

42:                                               ; preds = %36
  %43 = getelementptr inbounds [4 x i8], ptr @PR, i64 0, i64 %37
  %44 = load i8, ptr %43, align 1, !tbaa !12
  br label %45

45:                                               ; preds = %36, %42
  %46 = phi i8 [ %44, %42 ], [ 1, %36 ]
  %47 = xor i8 %46, %38
  %48 = add nuw nsw i64 %37, 1
  %49 = icmp eq i64 %48, 4
  br i1 %49, label %35, label %36, !llvm.loop !25

50:                                               ; preds = %35, %61
  %51 = phi i64 [ 0, %35 ], [ %64, %61 ]
  %52 = phi i8 [ %47, %35 ], [ %63, %61 ]
  %53 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %51
  %54 = load i8, ptr %53, align 1, !tbaa !6, !range !10, !noundef !11
  %55 = trunc nuw i8 %54 to i1
  %56 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %55, double noundef 1.000000e+00) #5
  %57 = zext i1 %56 to i8
  store i8 %57, ptr %53, align 1, !tbaa !6
  br i1 %56, label %58, label %61

58:                                               ; preds = %50
  %59 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %51
  %60 = load i8, ptr %59, align 1, !tbaa !12
  br label %61

61:                                               ; preds = %50, %58
  %62 = phi i8 [ %60, %58 ], [ 0, %50 ]
  %63 = sub i8 %52, %62
  %64 = add nuw nsw i64 %51, 1
  %65 = icmp eq i64 %51, 0
  br i1 %65, label %50, label %66, !llvm.loop !26

66:                                               ; preds = %61, %77
  %67 = phi i64 [ %80, %77 ], [ 2, %61 ]
  %68 = phi i8 [ %79, %77 ], [ %63, %61 ]
  %69 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %67
  %70 = load i8, ptr %69, align 1, !tbaa !6, !range !10, !noundef !11
  %71 = trunc nuw i8 %70 to i1
  %72 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %71, double noundef 1.000000e+00) #5
  %73 = zext i1 %72 to i8
  store i8 %73, ptr %69, align 1, !tbaa !6
  br i1 %72, label %77, label %74

74:                                               ; preds = %66
  %75 = getelementptr inbounds [4 x i8], ptr @WT, i64 0, i64 %67
  %76 = load i8, ptr %75, align 1, !tbaa !12
  br label %77

77:                                               ; preds = %66, %74
  %78 = phi i8 [ %76, %74 ], [ 0, %66 ]
  %79 = add i8 %78, %68
  %80 = add nuw nsw i64 %67, 1
  %81 = icmp eq i64 %80, 4
  br i1 %81, label %83, label %66, !llvm.loop !27

82:                                               ; preds = %92
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !28
  tail call void @__cq_invert_end() #6
  br label %101

83:                                               ; preds = %77, %92
  %84 = phi i64 [ %95, %92 ], [ 0, %77 ]
  %85 = phi i8 [ %94, %92 ], [ %79, %77 ]
  %86 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %84
  %87 = load i8, ptr %86, align 1, !tbaa !6, !range !10, !noundef !11
  %88 = trunc nuw i8 %87 to i1
  br i1 %88, label %89, label %92

89:                                               ; preds = %83
  %90 = getelementptr inbounds [4 x i8], ptr @PR, i64 0, i64 %84
  %91 = load i8, ptr %90, align 1, !tbaa !12
  br label %92

92:                                               ; preds = %83, %89
  %93 = phi i8 [ %91, %89 ], [ 1, %83 ]
  %94 = xor i8 %93, %85
  %95 = add nuw nsw i64 %84, 1
  %96 = icmp eq i64 %95, 4
  br i1 %96, label %82, label %83, !llvm.loop !29

97:                                               ; preds = %101
  %98 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %94) #4
  %99 = zext i8 %98 to i32
  %100 = add nuw nsw i32 %109, %99
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %1) #4
  ret i32 %100

101:                                              ; preds = %82, %101
  %102 = phi i64 [ 0, %82 ], [ %110, %101 ]
  %103 = phi i32 [ 0, %82 ], [ %109, %101 ]
  %104 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %102
  %105 = load i8, ptr %104, align 1, !tbaa !6, !range !10, !noundef !11
  %106 = trunc nuw i8 %105 to i1
  %107 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %106) #4
  %108 = zext i1 %107 to i32
  %109 = add nuw nsw i32 %103, %108
  %110 = add nuw nsw i64 %102, 1
  %111 = icmp eq i64 %110, 4
  br i1 %111, label %97, label %101, !llvm.loop !30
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
!10 = !{i8 0, i8 2}
!11 = !{}
!12 = !{!8, !8, i64 0}
!13 = distinct !{!13, !14, !15}
!14 = !{!"llvm.loop.mustprogress"}
!15 = !{!"llvm.loop.unroll.disable"}
!16 = !{i64 2147514486}
!17 = distinct !{!17, !14, !15}
!18 = distinct !{!18, !14, !15}
!19 = !{i64 2147516752}
!20 = distinct !{!20, !14, !15}
!21 = distinct !{!21, !14, !15}
!22 = distinct !{!22, !14, !15}
!23 = distinct !{!23, !14, !15}
!24 = !{i64 2147521675}
!25 = distinct !{!25, !14, !15}
!26 = distinct !{!26, !14, !15}
!27 = distinct !{!27, !14, !15}
!28 = !{i64 2147524000}
!29 = distinct !{!29, !14, !15}
!30 = distinct !{!30, !14, !15}
