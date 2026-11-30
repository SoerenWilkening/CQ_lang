; ModuleID = 'loop_cleanup.c'
source_filename = "loop_cleanup.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define noundef i32 @lc_oracle() local_unnamed_addr #0 {
  %1 = alloca [2 x i8], align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %1) #3
  store i16 0, ptr %1, align 2
  br label %2

2:                                                ; preds = %2, %0
  %3 = phi i64 [ 0, %0 ], [ %9, %2 ]
  %4 = getelementptr inbounds i8, ptr %1, i64 %3
  %5 = load i8, ptr %4, align 1, !tbaa !6, !range !10, !noundef !11
  %6 = trunc nuw i8 %5 to i1
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %6, double noundef 0x3FF921FB54442D18) #4
  %8 = zext i1 %7 to i8
  store i8 %8, ptr %4, align 1, !tbaa !6
  %9 = add nuw nsw i64 %3, 1
  %10 = icmp eq i64 %3, 0
  br i1 %10, label %2, label %11, !llvm.loop !12

11:                                               ; preds = %2, %38
  %12 = phi i32 [ %39, %38 ], [ 0, %2 ]
  br label %14

13:                                               ; preds = %38
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %1) #3
  ret i32 0

14:                                               ; preds = %11, %14
  %15 = phi i64 [ %23, %14 ], [ 0, %11 ]
  %16 = phi i32 [ %22, %14 ], [ 0, %11 ]
  %17 = getelementptr inbounds i8, ptr %1, i64 %15
  %18 = load i8, ptr %17, align 1, !tbaa !6, !range !10, !noundef !11
  %19 = zext nneg i8 %18 to i32
  %20 = trunc nuw nsw i64 %15 to i32
  %21 = shl nuw nsw i32 %19, %20
  %22 = or i32 %21, %16
  %23 = add nuw nsw i64 %15, 1
  %24 = icmp eq i64 %15, 0
  br i1 %24, label %14, label %25, !llvm.loop !15

25:                                               ; preds = %14
  %26 = icmp eq i32 %22, 1
  br i1 %26, label %27, label %28

27:                                               ; preds = %25
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #3
  br label %28

28:                                               ; preds = %27, %25
  br label %29

29:                                               ; preds = %28, %29
  %30 = phi i64 [ %36, %29 ], [ 0, %28 ]
  %31 = getelementptr inbounds i8, ptr %1, i64 %30
  %32 = load i8, ptr %31, align 1, !tbaa !6, !range !10, !noundef !11
  %33 = trunc nuw i8 %32 to i1
  %34 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %33, double noundef 0xBFF921FB54442D18) #4
  %35 = zext i1 %34 to i8
  store i8 %35, ptr %31, align 1, !tbaa !6
  %36 = add nuw nsw i64 %30, 1
  %37 = icmp eq i64 %30, 0
  br i1 %37, label %29, label %38, !llvm.loop !12

38:                                               ; preds = %29
  %39 = add nuw nsw i32 %12, 1
  %40 = icmp eq i32 %12, 0
  br i1 %40, label %11, label %13, !llvm.loop !16
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare void @cq_phi(double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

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
!12 = distinct !{!12, !13, !14}
!13 = !{!"llvm.loop.mustprogress"}
!14 = !{!"llvm.loop.unroll.disable"}
!15 = distinct !{!15, !13, !14}
!16 = distinct !{!16, !13, !14}
