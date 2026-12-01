; ModuleID = 'invert_cell_pair.c'
source_filename = "invert_cell_pair.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

%struct.node = type { i8, i8 }
%union.pair = type { i16 }

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 512) i32 @icp_same(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 2
  %3 = alloca %struct.node, align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #5
  store i16 3338, ptr %2, align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %3) #5
  store i16 0, ptr %3, align 2
  %4 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #6
  store i8 %4, ptr %3, align 2, !tbaa !6
  %5 = getelementptr inbounds i8, ptr %3, i64 1
  %6 = load i8, ptr %5, align 1, !tbaa !11, !range !12, !noundef !13
  %7 = trunc nuw i8 %6 to i1
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 0.000000e+00) #6
  %9 = zext i1 %8 to i8
  store i8 %9, ptr %5, align 1, !tbaa !11
  %10 = trunc i32 %0 to i8
  %11 = xor i8 %4, %10
  store i8 %11, ptr %3, align 2, !tbaa !6
  tail call void @__cq_invert_begin() #7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !14
  call fastcc void @same(ptr noundef nonnull %3, ptr noundef nonnull %2)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !15
  tail call void @__cq_invert_end() #7
  call fastcc void @same(ptr noundef nonnull %3, ptr noundef nonnull %2)
  %12 = load i8, ptr %3, align 2, !tbaa !6
  %13 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %12) #5
  %14 = zext i8 %13 to i32
  %15 = load i8, ptr %5, align 1, !tbaa !11, !range !12, !noundef !13
  %16 = trunc nuw i8 %15 to i1
  %17 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %16) #5
  %18 = select i1 %17, i32 256, i32 0
  %19 = or disjoint i32 %18, %14
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %3) #5
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #5
  ret i32 %19
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @same(ptr nocapture noundef %0, ptr nocapture noundef readonly %1) unnamed_addr #4 {
  %3 = getelementptr inbounds i8, ptr %0, i64 1
  %4 = load i8, ptr %3, align 1, !tbaa !11, !range !12, !noundef !13
  %5 = trunc nuw i8 %4 to i1
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %5, double noundef 1.000000e+00) #6
  %7 = zext i1 %6 to i8
  store i8 %7, ptr %3, align 1, !tbaa !11
  %8 = load i8, ptr %0, align 1, !tbaa !6
  br label %10

9:                                                ; preds = %19
  ret void

10:                                               ; preds = %2, %19
  %11 = phi i64 [ 0, %2 ], [ %27, %19 ]
  %12 = phi i8 [ %7, %2 ], [ %26, %19 ]
  %13 = phi i8 [ %8, %2 ], [ %20, %19 ]
  %14 = trunc nuw i8 %12 to i1
  br i1 %14, label %15, label %19

15:                                               ; preds = %10
  %16 = getelementptr inbounds i8, ptr %1, i64 %11
  %17 = load i8, ptr %16, align 1, !tbaa !16
  %18 = xor i8 %13, %17
  store i8 %18, ptr %0, align 1, !tbaa !6
  br label %19

19:                                               ; preds = %15, %10
  %20 = phi i8 [ %18, %15 ], [ %13, %10 ]
  %21 = getelementptr inbounds i8, ptr %1, i64 %11
  %22 = load i8, ptr %21, align 1, !tbaa !16
  %23 = icmp eq i8 %20, %22
  %24 = zext i1 %23 to i8
  %25 = icmp ne i8 %12, %24
  %26 = zext i1 %25 to i8
  store i8 %26, ptr %3, align 1, !tbaa !11
  %27 = add nuw nsw i64 %11, 1
  %28 = icmp eq i64 %11, 0
  br i1 %28, label %10, label %9, !llvm.loop !17
}

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 512) i32 @icp_two(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 2
  %3 = alloca %struct.node, align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #5
  store i16 3338, ptr %2, align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %3) #5
  store i16 0, ptr %3, align 2
  %4 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #6
  store i8 %4, ptr %3, align 2, !tbaa !6
  %5 = getelementptr inbounds i8, ptr %3, i64 1
  %6 = load i8, ptr %5, align 1, !tbaa !11, !range !12, !noundef !13
  %7 = trunc nuw i8 %6 to i1
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 0.000000e+00) #6
  %9 = zext i1 %8 to i8
  store i8 %9, ptr %5, align 1, !tbaa !11
  %10 = trunc i32 %0 to i8
  %11 = xor i8 %4, %10
  store i8 %11, ptr %3, align 2, !tbaa !6
  tail call void @__cq_invert_begin() #7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !20
  call fastcc void @two(ptr noundef nonnull %3, ptr noundef nonnull %5, ptr noundef nonnull %2)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !21
  tail call void @__cq_invert_end() #7
  call fastcc void @two(ptr noundef nonnull %3, ptr noundef nonnull %5, ptr noundef nonnull %2)
  %12 = load i8, ptr %3, align 2, !tbaa !6
  %13 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %12) #5
  %14 = zext i8 %13 to i32
  %15 = load i8, ptr %5, align 1, !tbaa !11, !range !12, !noundef !13
  %16 = trunc nuw i8 %15 to i1
  %17 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %16) #5
  %18 = select i1 %17, i32 256, i32 0
  %19 = or disjoint i32 %18, %14
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %3) #5
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #5
  ret i32 %19
}

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @two(ptr nocapture noundef %0, ptr nocapture noundef %1, ptr nocapture noundef readonly %2) unnamed_addr #4 {
  %4 = load i8, ptr %1, align 1, !tbaa !22, !range !12, !noundef !13
  %5 = trunc nuw i8 %4 to i1
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %5, double noundef 1.000000e+00) #6
  %7 = zext i1 %6 to i8
  store i8 %7, ptr %1, align 1, !tbaa !22
  br label %9

8:                                                ; preds = %18
  ret void

9:                                                ; preds = %3, %18
  %10 = phi i64 [ 0, %3 ], [ %27, %18 ]
  %11 = load i8, ptr %1, align 1, !tbaa !22, !range !12, !noundef !13
  %12 = trunc nuw i8 %11 to i1
  br i1 %12, label %13, label %18

13:                                               ; preds = %9
  %14 = getelementptr inbounds i8, ptr %2, i64 %10
  %15 = load i8, ptr %14, align 1, !tbaa !16
  %16 = load i8, ptr %0, align 1, !tbaa !16
  %17 = xor i8 %16, %15
  store i8 %17, ptr %0, align 1, !tbaa !16
  br label %18

18:                                               ; preds = %13, %9
  %19 = load i8, ptr %0, align 1, !tbaa !16
  %20 = getelementptr inbounds i8, ptr %2, i64 %10
  %21 = load i8, ptr %20, align 1, !tbaa !16
  %22 = icmp eq i8 %19, %21
  %23 = load i8, ptr %1, align 1, !tbaa !22, !range !12, !noundef !13
  %24 = zext i1 %22 to i8
  %25 = icmp ne i8 %23, %24
  %26 = zext i1 %25 to i8
  store i8 %26, ptr %1, align 1, !tbaa !22
  %27 = add nuw nsw i64 %10, 1
  %28 = icmp eq i64 %10, 0
  br i1 %28, label %9, label %8, !llvm.loop !23
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 512) i32 @icp_over(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 2
  %3 = alloca %union.pair, align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #5
  store i16 3338, ptr %2, align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %3) #5
  store i16 0, ptr %3, align 2
  %4 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #6
  store i8 %4, ptr %3, align 2, !tbaa !16
  %5 = getelementptr inbounds i8, ptr %3, i64 1
  %6 = load i8, ptr %5, align 1, !tbaa !16, !range !12, !noundef !13
  %7 = trunc nuw i8 %6 to i1
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 0.000000e+00) #6
  %9 = zext i1 %8 to i8
  store i8 %9, ptr %5, align 1, !tbaa !16
  %10 = trunc i32 %0 to i8
  %11 = xor i8 %4, %10
  store i8 %11, ptr %3, align 2, !tbaa !16
  tail call void @__cq_invert_begin() #7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !24
  call fastcc void @over(ptr noundef nonnull %3, ptr noundef nonnull %2)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !25
  tail call void @__cq_invert_end() #7
  call fastcc void @over(ptr noundef nonnull %3, ptr noundef nonnull %2)
  %12 = load i8, ptr %3, align 2, !tbaa !16
  %13 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %12) #5
  %14 = zext i8 %13 to i32
  %15 = load i8, ptr %5, align 1, !tbaa !16, !range !12, !noundef !13
  %16 = trunc nuw i8 %15 to i1
  %17 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %16) #5
  %18 = select i1 %17, i32 256, i32 0
  %19 = or disjoint i32 %18, %14
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %3) #5
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #5
  ret i32 %19
}

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @over(ptr nocapture noundef %0, ptr nocapture noundef readonly %1) unnamed_addr #4 {
  %3 = getelementptr inbounds i8, ptr %0, i64 1
  %4 = load i8, ptr %3, align 1, !tbaa !16, !range !12, !noundef !13
  %5 = trunc nuw i8 %4 to i1
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %5, double noundef 1.000000e+00) #6
  %7 = zext i1 %6 to i8
  store i8 %7, ptr %3, align 1, !tbaa !16
  br label %9

8:                                                ; preds = %19
  ret void

9:                                                ; preds = %2, %19
  %10 = phi i64 [ 0, %2 ], [ %28, %19 ]
  %11 = load i8, ptr %3, align 1, !tbaa !16, !range !12, !noundef !13
  %12 = trunc nuw i8 %11 to i1
  br i1 %12, label %13, label %19

13:                                               ; preds = %9
  %14 = getelementptr inbounds i8, ptr %1, i64 %10
  %15 = load i8, ptr %14, align 1, !tbaa !16
  %16 = load i16, ptr %0, align 2, !tbaa !16
  %17 = zext i8 %15 to i16
  %18 = xor i16 %16, %17
  store i16 %18, ptr %0, align 2, !tbaa !16
  br label %19

19:                                               ; preds = %13, %9
  %20 = load i8, ptr %0, align 2, !tbaa !16
  %21 = getelementptr inbounds i8, ptr %1, i64 %10
  %22 = load i8, ptr %21, align 1, !tbaa !16
  %23 = icmp eq i8 %20, %22
  %24 = load i8, ptr %3, align 1, !tbaa !16, !range !12, !noundef !13
  %25 = zext i1 %23 to i8
  %26 = icmp ne i8 %24, %25
  %27 = zext i1 %26 to i8
  store i8 %27, ptr %3, align 1, !tbaa !16
  %28 = add nuw nsw i64 %10, 1
  %29 = icmp eq i64 %10, 0
  br i1 %29, label %9, label %8, !llvm.loop !26
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noinline nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { nounwind }
attributes #6 = { nomerge nounwind }
attributes #7 = { noduplicate nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{!7, !8, i64 0}
!7 = !{!"", !8, i64 0, !10, i64 1}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{!"_Bool", !8, i64 0}
!11 = !{!7, !10, i64 1}
!12 = !{i8 0, i8 2}
!13 = !{}
!14 = !{i64 2147517646}
!15 = !{i64 2147517702}
!16 = !{!8, !8, i64 0}
!17 = distinct !{!17, !18, !19}
!18 = !{!"llvm.loop.mustprogress"}
!19 = !{!"llvm.loop.unroll.disable"}
!20 = !{i64 2147521383}
!21 = !{i64 2147521439}
!22 = !{!10, !10, i64 0}
!23 = distinct !{!23, !18, !19}
!24 = !{i64 2147525132}
!25 = !{i64 2147525188}
!26 = distinct !{!26, !18, !19}
