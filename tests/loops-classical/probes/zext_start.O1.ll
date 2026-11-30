; ModuleID = 'zext_start.c'
source_filename = "zext_start.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 1024) i32 @zs_carried(double noundef %0, double noundef %1) local_unnamed_addr #0 {
  %3 = alloca [2 x i8], align 1
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %3) #3
  br label %68

4:                                                ; preds = %68
  %5 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef %0) #4
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef %1) #4
  %8 = zext i1 %7 to i8
  br label %9

9:                                                ; preds = %24, %4
  %10 = phi i8 [ %5, %4 ], [ %25, %24 ]
  %11 = phi i8 [ %8, %4 ], [ %31, %24 ]
  %12 = phi i64 [ 0, %4 ], [ %32, %24 ]
  br i1 %6, label %13, label %17

13:                                               ; preds = %9
  %14 = trunc nuw i8 %11 to i1
  %15 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %14, double noundef 1.000000e+00) #4
  %16 = zext i1 %15 to i8
  br label %17

17:                                               ; preds = %13, %9
  %18 = phi i8 [ %16, %13 ], [ %11, %9 ]
  %19 = trunc nuw i8 %18 to i1
  br i1 %19, label %20, label %24

20:                                               ; preds = %17
  %21 = getelementptr inbounds i8, ptr %3, i64 %12
  %22 = load i8, ptr %21, align 1, !tbaa !6
  %23 = xor i8 %22, %10
  br label %24

24:                                               ; preds = %20, %17
  %25 = phi i8 [ %23, %20 ], [ %10, %17 ]
  %26 = getelementptr inbounds i8, ptr %3, i64 %12
  %27 = load i8, ptr %26, align 1, !tbaa !6
  %28 = icmp eq i8 %25, %27
  %29 = zext i1 %28 to i8
  %30 = icmp ne i8 %18, %29
  %31 = zext i1 %30 to i8
  %32 = add nuw nsw i64 %12, 1
  %33 = icmp eq i64 %12, 0
  br i1 %33, label %9, label %34, !llvm.loop !9

34:                                               ; preds = %24, %49
  %35 = phi i8 [ %50, %49 ], [ %25, %24 ]
  %36 = phi i8 [ %56, %49 ], [ %31, %24 ]
  %37 = phi i64 [ %57, %49 ], [ 0, %24 ]
  br i1 %6, label %38, label %42

38:                                               ; preds = %34
  %39 = trunc nuw i8 %36 to i1
  %40 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %39, double noundef 1.000000e+00) #4
  %41 = zext i1 %40 to i8
  br label %42

42:                                               ; preds = %38, %34
  %43 = phi i8 [ %41, %38 ], [ %36, %34 ]
  %44 = trunc nuw i8 %43 to i1
  br i1 %44, label %45, label %49

45:                                               ; preds = %42
  %46 = getelementptr inbounds i8, ptr %3, i64 %37
  %47 = load i8, ptr %46, align 1, !tbaa !6
  %48 = xor i8 %47, %35
  br label %49

49:                                               ; preds = %45, %42
  %50 = phi i8 [ %48, %45 ], [ %35, %42 ]
  %51 = getelementptr inbounds i8, ptr %3, i64 %37
  %52 = load i8, ptr %51, align 1, !tbaa !6
  %53 = icmp eq i8 %50, %52
  %54 = zext i1 %53 to i8
  %55 = icmp ne i8 %43, %54
  %56 = zext i1 %55 to i8
  %57 = add nuw nsw i64 %37, 1
  %58 = icmp eq i64 %37, 0
  br i1 %58, label %34, label %59, !llvm.loop !9

59:                                               ; preds = %49
  %60 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %50) #3
  %61 = zext i8 %60 to i32
  %62 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %55) #3
  %63 = select i1 %62, i32 256, i32 0
  %64 = or disjoint i32 %63, %61
  %65 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %6) #3
  %66 = select i1 %65, i32 512, i32 0
  %67 = or disjoint i32 %64, %66
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %3) #3
  ret i32 %67

68:                                               ; preds = %2, %68
  %69 = phi i64 [ 0, %2 ], [ %76, %68 ]
  %70 = getelementptr inbounds [2 x i8], ptr %3, i64 0, i64 %69
  store i8 0, ptr %70, align 1, !tbaa !6
  %71 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %72 = trunc i64 %69 to i8
  %73 = mul nuw nsw i8 %72, 3
  %74 = add nuw nsw i8 %73, 10
  %75 = xor i8 %71, %74
  store i8 %75, ptr %70, align 1, !tbaa !6
  %76 = add nuw nsw i64 %69, 1
  %77 = icmp eq i64 %69, 0
  br i1 %77, label %68, label %4, !llvm.loop !12
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { nounwind }
attributes #4 = { nomerge nounwind }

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
