; ModuleID = 'inplace_pred.c'
source_filename = "inplace_pred.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@TH = internal unnamed_addr constant [4 x double] [double 3.000000e-01, double 5.000000e-01, double 0x3FE6666666666666, double 9.000000e-01], align 16

; Function Attrs: nounwind ssp uwtable
define i32 @ipp_classical(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [4 x i8], align 4
  %3 = and i32 %0, 1
  %4 = icmp ne i32 %3, 0
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef 2.500000e-01) #3
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %2) #4
  store i32 0, ptr %2, align 4
  br label %9

6:                                                ; preds = %19
  %7 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #4
  %8 = zext i1 %7 to i32
  br label %23

9:                                                ; preds = %1, %19
  %10 = phi i64 [ 0, %1 ], [ %20, %19 ]
  br i1 %5, label %19, label %11

11:                                               ; preds = %9
  %12 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %10
  %13 = load i8, ptr %12, align 1, !tbaa !6, !range !10, !noundef !11
  %14 = trunc nuw i8 %13 to i1
  %15 = getelementptr inbounds [4 x double], ptr @TH, i64 0, i64 %10
  %16 = load double, ptr %15, align 8, !tbaa !12
  %17 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %14, double noundef %16) #3
  %18 = zext i1 %17 to i8
  store i8 %18, ptr %12, align 1, !tbaa !6
  br label %19

19:                                               ; preds = %9, %11
  %20 = add nuw nsw i64 %10, 1
  %21 = icmp eq i64 %20, 4
  br i1 %21, label %6, label %9, !llvm.loop !14

22:                                               ; preds = %23
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %2) #4
  ret i32 %31

23:                                               ; preds = %6, %23
  %24 = phi i64 [ 0, %6 ], [ %32, %23 ]
  %25 = phi i32 [ %8, %6 ], [ %31, %23 ]
  %26 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %24
  %27 = load i8, ptr %26, align 1, !tbaa !6, !range !10, !noundef !11
  %28 = trunc nuw i8 %27 to i1
  %29 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %28) #4
  %30 = zext i1 %29 to i32
  %31 = add nuw nsw i32 %25, %30
  %32 = add nuw nsw i64 %24, 1
  %33 = icmp eq i64 %32, 4
  br i1 %33, label %22, label %23, !llvm.loop !17
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 3) i32 @ipp_samecell(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #4
  store i16 0, ptr %2, align 2
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 2.500000e-01) #3
  %4 = zext i1 %3 to i8
  store i8 %4, ptr %2, align 2, !tbaa !6
  br i1 %3, label %5, label %13

5:                                                ; preds = %1
  %6 = and i32 %0, 1
  %7 = zext nneg i32 %6 to i64
  %8 = getelementptr inbounds [2 x i8], ptr %2, i64 0, i64 %7
  %9 = load i8, ptr %8, align 1, !tbaa !6, !range !10, !noundef !11
  %10 = trunc nuw i8 %9 to i1
  %11 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %10, double noundef 5.000000e-01) #3
  %12 = zext i1 %11 to i8
  store i8 %12, ptr %8, align 1, !tbaa !6
  br label %13

13:                                               ; preds = %5, %1
  %14 = load i8, ptr %2, align 2, !tbaa !6, !range !10, !noundef !11
  %15 = trunc nuw i8 %14 to i1
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #4
  %17 = zext i1 %16 to i32
  %18 = getelementptr inbounds i8, ptr %2, i64 1
  %19 = load i8, ptr %18, align 1, !tbaa !6, !range !10, !noundef !11
  %20 = trunc nuw i8 %19 to i1
  %21 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %20) #4
  %22 = zext i1 %21 to i32
  %23 = add nuw nsw i32 %22, %17
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #4
  ret i32 %23
}

; Function Attrs: nounwind ssp uwtable
define i32 @ipp_rail(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [4 x i8], align 4
  %3 = and i32 %0, 3
  %4 = tail call i32 @cq_theta_ui32(i32 noundef %3, double noundef 2.500000e-01) #3
  %5 = and i32 %0, 4
  %6 = icmp ne i32 %5, 0
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %6, double noundef 2.500000e-01) #3
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %2) #4
  store i32 0, ptr %2, align 4
  br i1 %7, label %8, label %16

8:                                                ; preds = %1
  %9 = and i32 %4, 3
  %10 = zext nneg i32 %9 to i64
  %11 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %10
  %12 = load i8, ptr %11, align 1, !tbaa !6, !range !10, !noundef !11
  %13 = trunc nuw i8 %12 to i1
  %14 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %13, double noundef 5.000000e-01) #3
  %15 = zext i1 %14 to i8
  store i8 %15, ptr %11, align 1, !tbaa !6
  br label %16

16:                                               ; preds = %8, %1
  %17 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %7) #4
  %18 = zext i1 %17 to i32
  %19 = tail call i32 @cq_measure_ui32(i32 noundef %4) #4
  %20 = add nsw i32 %19, %18
  br label %22

21:                                               ; preds = %22
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %2) #4
  ret i32 %30

22:                                               ; preds = %16, %22
  %23 = phi i64 [ 0, %16 ], [ %31, %22 ]
  %24 = phi i32 [ %20, %16 ], [ %30, %22 ]
  %25 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %23
  %26 = load i8, ptr %25, align 1, !tbaa !6, !range !10, !noundef !11
  %27 = trunc nuw i8 %26 to i1
  %28 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %27) #4
  %29 = zext i1 %28 to i32
  %30 = add nsw i32 %24, %29
  %31 = add nuw nsw i64 %23, 1
  %32 = icmp eq i64 %31, 4
  br i1 %32, label %21, label %22, !llvm.loop !18
}

declare i32 @cq_theta_ui32(i32 noundef, double noundef) local_unnamed_addr #2

declare i32 @cq_measure_ui32(i32 noundef) local_unnamed_addr #2

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { nomerge nounwind }
attributes #4 = { nounwind }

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
!12 = !{!13, !13, i64 0}
!13 = !{!"double", !8, i64 0}
!14 = distinct !{!14, !15, !16}
!15 = !{!"llvm.loop.mustprogress"}
!16 = !{!"llvm.loop.unroll.disable"}
!17 = distinct !{!17, !15, !16}
!18 = distinct !{!18, !15, !16}
