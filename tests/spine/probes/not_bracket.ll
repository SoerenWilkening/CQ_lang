; /* tests/spine probe (cq-1lj5r, CR rule 8's X bracket on a data read): `z = z && !x[i]` reads each loaded x[i]
;  * negated inside not_i1 ... not_i1 around the select that reads it and around its undo: no xor_i1 rail per item.
;  * Source: not_bracket.c (clang -O1 -include CQ.h). */
; ModuleID = 'tests/spine/probes/not_bracket.c'
source_filename = "tests/spine/probes/not_bracket.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define i32 @reflect() local_unnamed_addr #0 {
  %1 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %1) #3
  store i32 0, ptr %1, align 4
  br label %2

2:                                                ; preds = %0, %2
  %3 = phi i64 [ 0, %0 ], [ %9, %2 ]
  %4 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %3
  %5 = load i8, ptr %4, align 1, !tbaa !6, !range !10, !noundef !11
  %6 = trunc nuw i8 %5 to i1
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %6, double noundef 1.000000e+00) #4
  %8 = zext i1 %7 to i8
  store i8 %8, ptr %4, align 1, !tbaa !6
  %9 = add nuw nsw i64 %3, 1
  %10 = icmp eq i64 %9, 4
  br i1 %10, label %13, label %2, !llvm.loop !12

11:                                               ; preds = %21
  br i1 %22, label %25, label %12

12:                                               ; preds = %25, %11
  br label %27

13:                                               ; preds = %2, %21
  %14 = phi i64 [ %23, %21 ], [ 0, %2 ]
  %15 = phi i1 [ %22, %21 ], [ true, %2 ]
  br i1 %15, label %16, label %21

16:                                               ; preds = %13
  %17 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %14
  %18 = load i8, ptr %17, align 1, !tbaa !6, !range !10, !noundef !11
  %19 = trunc nuw i8 %18 to i1
  %20 = xor i1 %19, true
  br label %21

21:                                               ; preds = %16, %13
  %22 = phi i1 [ false, %13 ], [ %20, %16 ]
  %23 = add nuw nsw i64 %14, 1
  %24 = icmp eq i64 %23, 4
  br i1 %24, label %11, label %13, !llvm.loop !15

25:                                               ; preds = %11
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #3
  br label %12

26:                                               ; preds = %27
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %1) #3
  ret i32 %35

27:                                               ; preds = %12, %27
  %28 = phi i64 [ %36, %27 ], [ 0, %12 ]
  %29 = phi i32 [ %35, %27 ], [ 0, %12 ]
  %30 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %28
  %31 = load i8, ptr %30, align 1, !tbaa !6, !range !10, !noundef !11
  %32 = trunc nuw i8 %31 to i1
  %33 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %32) #3
  %34 = zext i1 %33 to i32
  %35 = add nuw nsw i32 %29, %34
  %36 = add nuw nsw i64 %28, 1
  %37 = icmp eq i64 %36, 4
  br i1 %37, label %26, label %27, !llvm.loop !16
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare void @cq_phi(double noundef) local_unnamed_addr #2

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

; USERCHECK reflect
; CHECK-COUNT reflect: @cq_template_xor_i1_hl( 0
; CHECK reflect: call void @cqrt_not_i1(
