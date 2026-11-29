; ModuleID = 'loadrelax.c'
source_filename = "loadrelax.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@TH = internal unnamed_addr constant [4 x double] [double 3.000000e-01, double 5.000000e-01, double 0x3FE6666666666666, double 9.000000e-01], align 16
@G = local_unnamed_addr global [2 x i8] zeroinitializer, align 1

; Function Attrs: nounwind ssp uwtable
define i32 @lr_all(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %2) #3
  store i32 0, ptr %2, align 4
  br label %3

3:                                                ; preds = %1, %3
  %4 = phi i64 [ 0, %1 ], [ %12, %3 ]
  %5 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %4
  %6 = load i8, ptr %5, align 1, !tbaa !6, !range !10, !noundef !11
  %7 = trunc nuw i8 %6 to i1
  %8 = getelementptr inbounds [4 x double], ptr @TH, i64 0, i64 %4
  %9 = load double, ptr %8, align 8, !tbaa !12
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef %9) #4
  %11 = zext i1 %10 to i8
  store i8 %11, ptr %5, align 1, !tbaa !6
  %12 = add nuw nsw i64 %4, 1
  %13 = icmp eq i64 %12, 4
  br i1 %13, label %16, label %3, !llvm.loop !14

14:                                               ; preds = %24
  br i1 %25, label %28, label %15

15:                                               ; preds = %28, %14
  br label %30

16:                                               ; preds = %3, %24
  %17 = phi i64 [ %26, %24 ], [ 0, %3 ]
  %18 = phi i1 [ %25, %24 ], [ true, %3 ]
  br i1 %18, label %19, label %24

19:                                               ; preds = %16
  %20 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %17
  %21 = load i8, ptr %20, align 1, !tbaa !6, !range !10, !noundef !11
  %22 = trunc nuw i8 %21 to i1
  %23 = xor i1 %22, true
  br label %24

24:                                               ; preds = %19, %16
  %25 = phi i1 [ false, %16 ], [ %23, %19 ]
  %26 = add nuw nsw i64 %17, 1
  %27 = icmp eq i64 %26, 4
  br i1 %27, label %14, label %16, !llvm.loop !17

28:                                               ; preds = %14
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #3
  br label %15

29:                                               ; preds = %30
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %2) #3
  ret i32 %38

30:                                               ; preds = %15, %30
  %31 = phi i64 [ %39, %30 ], [ 0, %15 ]
  %32 = phi i32 [ %38, %30 ], [ 0, %15 ]
  %33 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %31
  %34 = load i8, ptr %33, align 1, !tbaa !6, !range !10, !noundef !11
  %35 = trunc nuw i8 %34 to i1
  %36 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %35) #3
  %37 = zext i1 %36 to i32
  %38 = add nuw nsw i32 %32, %37
  %39 = add nuw nsw i64 %31, 1
  %40 = icmp eq i64 %39, 4
  br i1 %40, label %29, label %30, !llvm.loop !18
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare void @cq_phi(double noundef) local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 4) i32 @lr_store(i32 noundef %0) local_unnamed_addr #0 {
  store i8 0, ptr @G, align 1, !tbaa !6
  store i8 0, ptr getelementptr inbounds (i8, ptr @G, i64 1), align 1, !tbaa !6
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 5.000000e-01) #4
  %3 = zext i1 %2 to i8
  store i8 %3, ptr getelementptr inbounds (i8, ptr @G, i64 1), align 1, !tbaa !6
  %4 = and i32 %0, 1
  %5 = icmp ne i32 %4, 0
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %5, double noundef 2.500000e-01) #4
  br i1 %6, label %7, label %9

7:                                                ; preds = %1
  %8 = load i8, ptr getelementptr inbounds (i8, ptr @G, i64 1), align 1, !tbaa !6, !range !10, !noundef !11
  store i8 %8, ptr @G, align 1, !tbaa !6
  br label %9

9:                                                ; preds = %7, %1
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %6) #3
  %11 = zext i1 %10 to i32
  %12 = load i8, ptr @G, align 1, !tbaa !6, !range !10, !noundef !11
  %13 = trunc nuw i8 %12 to i1
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %13) #3
  %15 = zext i1 %14 to i32
  %16 = add nuw nsw i32 %15, %11
  %17 = load i8, ptr getelementptr inbounds (i8, ptr @G, i64 1), align 1, !tbaa !6, !range !10, !noundef !11
  %18 = trunc nuw i8 %17 to i1
  %19 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %18) #3
  %20 = zext i1 %19 to i32
  %21 = add nuw nsw i32 %16, %20
  ret i32 %21
}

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
