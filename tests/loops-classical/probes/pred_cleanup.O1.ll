; ModuleID = 'pred_cleanup.c'
source_filename = "pred_cleanup.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

%struct.N = type { [3 x i8], [2 x i8], [4 x i8] }

; Function Attrs: nounwind ssp uwtable
define noundef i32 @pc_line(i32 noundef %0, i32 noundef %1) local_unnamed_addr #0 {
  %3 = alloca %struct.N, align 1
  call void @llvm.lifetime.start.p0(i64 9, ptr nonnull %3) #4
  %4 = and i32 %0, 1
  %5 = tail call i32 @cq_theta_si32(i32 noundef 0, double noundef 0.000000e+00) #5
  %6 = zext nneg i32 %4 to i64
  br label %9

7:                                                ; preds = %9
  %8 = getelementptr inbounds i8, ptr %3, i64 3
  br label %20

9:                                                ; preds = %9, %2
  %10 = phi i64 [ 0, %2 ], [ %16, %9 ]
  %11 = getelementptr inbounds [3 x i8], ptr %3, i64 0, i64 %10
  store i8 0, ptr %11, align 1, !tbaa !6
  %12 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %13 = icmp eq i64 %10, %6
  %14 = xor i1 %13, %12
  %15 = zext i1 %14 to i8
  store i8 %15, ptr %11, align 1, !tbaa !6
  %16 = add nuw nsw i64 %10, 1
  %17 = icmp eq i64 %16, 3
  br i1 %17, label %7, label %9, !llvm.loop !10

18:                                               ; preds = %20
  %19 = getelementptr inbounds i8, ptr %3, i64 5
  br label %26

20:                                               ; preds = %20, %7
  %21 = phi i64 [ 0, %7 ], [ %24, %20 ]
  %22 = getelementptr inbounds [2 x i8], ptr %8, i64 0, i64 %21
  store i8 0, ptr %22, align 1, !tbaa !13
  %23 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  store i8 %23, ptr %22, align 1, !tbaa !13
  %24 = add nuw nsw i64 %21, 1
  %25 = icmp eq i64 %21, 0
  br i1 %25, label %20, label %18, !llvm.loop !14

26:                                               ; preds = %26, %18
  %27 = phi i64 [ 0, %18 ], [ %31, %26 ]
  %28 = getelementptr inbounds [4 x i8], ptr %19, i64 0, i64 %27
  store i8 0, ptr %28, align 1, !tbaa !6
  %29 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %30 = zext i1 %29 to i8
  store i8 %30, ptr %28, align 1, !tbaa !6
  %31 = add nuw nsw i64 %27, 1
  %32 = icmp eq i64 %31, 4
  br i1 %32, label %33, label %26, !llvm.loop !15

33:                                               ; preds = %26
  %34 = xor i32 %5, %1
  %35 = add nuw nsw i32 %4, 1
  %36 = zext nneg i32 %35 to i64
  %37 = getelementptr inbounds [3 x i8], ptr %3, i64 0, i64 %36
  br label %38

38:                                               ; preds = %44, %33
  %39 = phi i32 [ 1, %33 ], [ %45, %44 ]
  %40 = icmp eq i32 %39, %34
  br i1 %40, label %41, label %44

41:                                               ; preds = %38
  %42 = uitofp nneg i32 %39 to double
  %43 = fmul double %42, -5.000000e-01
  call fastcc void @ry(ptr noundef nonnull %37, double noundef %43)
  br label %44

44:                                               ; preds = %41, %38
  %45 = add nuw nsw i32 %39, 1
  %46 = icmp eq i32 %45, 5
  br i1 %46, label %47, label %38, !llvm.loop !16

47:                                               ; preds = %44
  %48 = getelementptr inbounds [3 x i8], ptr %3, i64 0, i64 %6
  %49 = load i8, ptr %48, align 1, !tbaa !6, !range !17, !noundef !18
  %50 = trunc nuw i8 %49 to i1
  br i1 %50, label %51, label %58

51:                                               ; preds = %47
  %52 = load i8, ptr %37, align 1, !tbaa !6, !range !17, !noundef !18
  %53 = trunc nuw i8 %52 to i1
  br i1 %53, label %58, label %54

54:                                               ; preds = %51
  %55 = getelementptr inbounds [2 x i8], ptr %8, i64 0, i64 %6
  %56 = load i8, ptr %55, align 1, !tbaa !13
  %57 = icmp eq i8 %56, 0
  br label %58

58:                                               ; preds = %54, %51, %47
  %59 = phi i1 [ false, %47 ], [ false, %51 ], [ %57, %54 ]
  br label %60

60:                                               ; preds = %58, %68
  %61 = phi i64 [ %70, %68 ], [ 1, %58 ]
  %62 = phi i1 [ %69, %68 ], [ %59, %58 ]
  br i1 %62, label %63, label %68

63:                                               ; preds = %60
  %64 = getelementptr inbounds [4 x i8], ptr %19, i64 0, i64 %61
  %65 = load i8, ptr %64, align 1, !tbaa !6, !range !17, !noundef !18
  %66 = trunc nuw i8 %65 to i1
  %67 = xor i1 %66, true
  br label %68

68:                                               ; preds = %63, %60
  %69 = phi i1 [ false, %60 ], [ %67, %63 ]
  %70 = add nuw nsw i64 %61, 1
  %71 = icmp eq i64 %70, 4
  br i1 %71, label %72, label %60, !llvm.loop !19

72:                                               ; preds = %68
  br i1 %69, label %73, label %74

73:                                               ; preds = %72
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #4
  br label %74

74:                                               ; preds = %73, %72
  br label %75

75:                                               ; preds = %74, %81
  %76 = phi i32 [ %82, %81 ], [ 1, %74 ]
  %77 = icmp eq i32 %76, %34
  br i1 %77, label %78, label %81

78:                                               ; preds = %75
  %79 = uitofp nneg i32 %76 to double
  %80 = fmul double %79, 5.000000e-01
  call fastcc void @ry(ptr noundef nonnull %37, double noundef %80)
  br label %81

81:                                               ; preds = %78, %75
  %82 = add nuw nsw i32 %76, 1
  %83 = icmp eq i32 %82, 5
  br i1 %83, label %84, label %75, !llvm.loop !16

84:                                               ; preds = %81
  call void @llvm.lifetime.end.p0(i64 9, ptr nonnull %3) #4
  ret i32 0
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare i32 @cq_theta_si32(i32 noundef, double noundef) local_unnamed_addr #2

declare void @cq_phi(double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: nounwind ssp uwtable
define noundef i32 @pc_arm(i32 noundef %0, i32 noundef %1) local_unnamed_addr #0 {
  %3 = alloca %struct.N, align 1
  call void @llvm.lifetime.start.p0(i64 9, ptr nonnull %3) #4
  %4 = and i32 %0, 1
  %5 = tail call i32 @cq_theta_si32(i32 noundef 0, double noundef 0.000000e+00) #5
  %6 = zext nneg i32 %4 to i64
  br label %9

7:                                                ; preds = %9
  %8 = getelementptr inbounds i8, ptr %3, i64 3
  br label %20

9:                                                ; preds = %9, %2
  %10 = phi i64 [ 0, %2 ], [ %16, %9 ]
  %11 = getelementptr inbounds [3 x i8], ptr %3, i64 0, i64 %10
  store i8 0, ptr %11, align 1, !tbaa !6
  %12 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %13 = icmp eq i64 %10, %6
  %14 = xor i1 %13, %12
  %15 = zext i1 %14 to i8
  store i8 %15, ptr %11, align 1, !tbaa !6
  %16 = add nuw nsw i64 %10, 1
  %17 = icmp eq i64 %16, 3
  br i1 %17, label %7, label %9, !llvm.loop !10

18:                                               ; preds = %20
  %19 = getelementptr inbounds i8, ptr %3, i64 5
  br label %26

20:                                               ; preds = %20, %7
  %21 = phi i64 [ 0, %7 ], [ %24, %20 ]
  %22 = getelementptr inbounds [2 x i8], ptr %8, i64 0, i64 %21
  store i8 0, ptr %22, align 1, !tbaa !13
  %23 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  store i8 %23, ptr %22, align 1, !tbaa !13
  %24 = add nuw nsw i64 %21, 1
  %25 = icmp eq i64 %21, 0
  br i1 %25, label %20, label %18, !llvm.loop !14

26:                                               ; preds = %26, %18
  %27 = phi i64 [ 0, %18 ], [ %31, %26 ]
  %28 = getelementptr inbounds [4 x i8], ptr %19, i64 0, i64 %27
  store i8 0, ptr %28, align 1, !tbaa !6
  %29 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %30 = zext i1 %29 to i8
  store i8 %30, ptr %28, align 1, !tbaa !6
  %31 = add nuw nsw i64 %27, 1
  %32 = icmp eq i64 %31, 4
  br i1 %32, label %33, label %26, !llvm.loop !15

33:                                               ; preds = %26
  %34 = xor i32 %5, %1
  %35 = load i8, ptr %3, align 1, !tbaa !6, !range !17, !noundef !18
  %36 = trunc nuw i8 %35 to i1
  br i1 %36, label %41, label %37

37:                                               ; preds = %33
  %38 = getelementptr inbounds i8, ptr %3, i64 1
  %39 = load i8, ptr %38, align 1, !tbaa !6, !range !17, !noundef !18
  %40 = trunc nuw i8 %39 to i1
  br i1 %40, label %41, label %91

41:                                               ; preds = %37, %33
  %42 = add nuw nsw i32 %4, 1
  %43 = zext nneg i32 %42 to i64
  %44 = getelementptr inbounds [3 x i8], ptr %3, i64 0, i64 %43
  br label %45

45:                                               ; preds = %51, %41
  %46 = phi i32 [ 1, %41 ], [ %52, %51 ]
  %47 = icmp eq i32 %46, %34
  br i1 %47, label %48, label %51

48:                                               ; preds = %45
  %49 = uitofp nneg i32 %46 to double
  %50 = fmul double %49, -5.000000e-01
  call fastcc void @ry(ptr noundef nonnull %44, double noundef %50)
  br label %51

51:                                               ; preds = %48, %45
  %52 = add nuw nsw i32 %46, 1
  %53 = icmp eq i32 %52, 5
  br i1 %53, label %54, label %45, !llvm.loop !16

54:                                               ; preds = %51
  %55 = getelementptr inbounds [3 x i8], ptr %3, i64 0, i64 %6
  %56 = load i8, ptr %55, align 1, !tbaa !6, !range !17, !noundef !18
  %57 = trunc nuw i8 %56 to i1
  br i1 %57, label %58, label %65

58:                                               ; preds = %54
  %59 = load i8, ptr %44, align 1, !tbaa !6, !range !17, !noundef !18
  %60 = trunc nuw i8 %59 to i1
  br i1 %60, label %65, label %61

61:                                               ; preds = %58
  %62 = getelementptr inbounds [2 x i8], ptr %8, i64 0, i64 %6
  %63 = load i8, ptr %62, align 1, !tbaa !13
  %64 = icmp eq i8 %63, 0
  br label %65

65:                                               ; preds = %61, %58, %54
  %66 = phi i1 [ false, %54 ], [ false, %58 ], [ %64, %61 ]
  br label %67

67:                                               ; preds = %65, %75
  %68 = phi i64 [ %77, %75 ], [ 1, %65 ]
  %69 = phi i1 [ %76, %75 ], [ %66, %65 ]
  br i1 %69, label %70, label %75

70:                                               ; preds = %67
  %71 = getelementptr inbounds [4 x i8], ptr %19, i64 0, i64 %68
  %72 = load i8, ptr %71, align 1, !tbaa !6, !range !17, !noundef !18
  %73 = trunc nuw i8 %72 to i1
  %74 = xor i1 %73, true
  br label %75

75:                                               ; preds = %70, %67
  %76 = phi i1 [ false, %67 ], [ %74, %70 ]
  %77 = add nuw nsw i64 %68, 1
  %78 = icmp eq i64 %77, 4
  br i1 %78, label %79, label %67, !llvm.loop !19

79:                                               ; preds = %75
  br i1 %76, label %80, label %81

80:                                               ; preds = %79
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #4
  br label %81

81:                                               ; preds = %80, %79
  br label %82

82:                                               ; preds = %81, %88
  %83 = phi i32 [ %89, %88 ], [ 1, %81 ]
  %84 = icmp eq i32 %83, %34
  br i1 %84, label %85, label %88

85:                                               ; preds = %82
  %86 = uitofp nneg i32 %83 to double
  %87 = fmul double %86, 5.000000e-01
  call fastcc void @ry(ptr noundef nonnull %44, double noundef %87)
  br label %88

88:                                               ; preds = %85, %82
  %89 = add nuw nsw i32 %83, 1
  %90 = icmp eq i32 %89, 5
  br i1 %90, label %91, label %82, !llvm.loop !16

91:                                               ; preds = %88, %37
  call void @llvm.lifetime.end.p0(i64 9, ptr nonnull %3) #4
  ret i32 0
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @ry(ptr nocapture noundef %0, double noundef %1) unnamed_addr #3 {
  %3 = load i8, ptr %0, align 1, !tbaa !6, !range !17, !noundef !18
  %4 = trunc nuw i8 %3 to i1
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef %1) #5
  %6 = zext i1 %5 to i8
  store i8 %6, ptr %0, align 1, !tbaa !6
  ret void
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { noinline nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { nounwind }
attributes #5 = { nomerge nounwind }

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
!10 = distinct !{!10, !11, !12}
!11 = !{!"llvm.loop.mustprogress"}
!12 = !{!"llvm.loop.unroll.disable"}
!13 = !{!8, !8, i64 0}
!14 = distinct !{!14, !11, !12}
!15 = distinct !{!15, !11, !12}
!16 = distinct !{!16, !11, !12}
!17 = !{i8 0, i8 2}
!18 = !{}
!19 = distinct !{!19, !11, !12}
