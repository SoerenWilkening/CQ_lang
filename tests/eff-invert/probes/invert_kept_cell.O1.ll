; ModuleID = 'invert_kept_cell.c'
source_filename = "invert_kept_cell.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

%struct.node = type { i8, i8, i8 }

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 1024) i32 @ikc_fwd(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca %struct.node, align 1
  call void @llvm.lifetime.start.p0(i64 3, ptr nonnull %2) #6
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(3) %2, i8 0, i64 3, i1 false)
  %3 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #7
  store i8 %3, ptr %2, align 1, !tbaa !6
  %4 = getelementptr inbounds i8, ptr %2, i64 1
  %5 = load i8, ptr %4, align 1, !tbaa !11, !range !12, !noundef !13
  %6 = trunc nuw i8 %5 to i1
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %6, double noundef 0.000000e+00) #7
  %8 = zext i1 %7 to i8
  store i8 %8, ptr %4, align 1, !tbaa !11
  %9 = getelementptr inbounds i8, ptr %2, i64 2
  %10 = load i8, ptr %9, align 1, !tbaa !14, !range !12, !noundef !13
  %11 = trunc nuw i8 %10 to i1
  %12 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %11, double noundef 0.000000e+00) #7
  %13 = zext i1 %12 to i8
  store i8 %13, ptr %9, align 1, !tbaa !14
  %14 = trunc i32 %0 to i8
  %15 = xor i8 %3, %14
  store i8 %15, ptr %2, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !15
  call fastcc void @fwd(ptr noundef nonnull %2)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !16
  tail call void @__cq_invert_end() #8
  call fastcc void @fwd(ptr noundef nonnull %2)
  %16 = load i8, ptr %2, align 1, !tbaa !6
  %17 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %16) #6
  %18 = zext i8 %17 to i32
  %19 = load i8, ptr %4, align 1, !tbaa !11, !range !12, !noundef !13
  %20 = trunc nuw i8 %19 to i1
  %21 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %20) #6
  %22 = select i1 %21, i32 256, i32 0
  %23 = or disjoint i32 %22, %18
  %24 = load i8, ptr %9, align 1, !tbaa !14, !range !12, !noundef !13
  %25 = trunc nuw i8 %24 to i1
  %26 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %25) #6
  %27 = select i1 %26, i32 512, i32 0
  %28 = or disjoint i32 %23, %27
  call void @llvm.lifetime.end.p0(i64 3, ptr nonnull %2) #6
  ret i32 %28
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #2

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #3

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #4

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @fwd(ptr nocapture noundef %0) unnamed_addr #5 {
  %2 = getelementptr inbounds i8, ptr %0, i64 2
  %3 = load i8, ptr %2, align 1, !tbaa !14, !range !12, !noundef !13
  %4 = trunc nuw i8 %3 to i1
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef 1.000000e+00) #7
  %6 = zext i1 %5 to i8
  store i8 %6, ptr %2, align 1, !tbaa !14
  br i1 %5, label %7, label %10

7:                                                ; preds = %1
  %8 = load i8, ptr %0, align 1, !tbaa !6
  %9 = xor i8 %8, 5
  store i8 %9, ptr %0, align 1, !tbaa !6
  br label %10

10:                                               ; preds = %7, %1
  %11 = load i8, ptr %0, align 1, !tbaa !6
  %12 = icmp eq i8 %11, 5
  %13 = xor i1 %5, %12
  %14 = zext i1 %13 to i8
  store i8 %14, ptr %2, align 1, !tbaa !14
  ret void
}

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #4

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 1024) i32 @ikc_load(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca %struct.node, align 1
  call void @llvm.lifetime.start.p0(i64 3, ptr nonnull %2) #6
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(3) %2, i8 0, i64 3, i1 false)
  %3 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #7
  store i8 %3, ptr %2, align 1, !tbaa !6
  %4 = getelementptr inbounds i8, ptr %2, i64 1
  %5 = load i8, ptr %4, align 1, !tbaa !11, !range !12, !noundef !13
  %6 = trunc nuw i8 %5 to i1
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %6, double noundef 0.000000e+00) #7
  %8 = zext i1 %7 to i8
  store i8 %8, ptr %4, align 1, !tbaa !11
  %9 = getelementptr inbounds i8, ptr %2, i64 2
  %10 = load i8, ptr %9, align 1, !tbaa !14, !range !12, !noundef !13
  %11 = trunc nuw i8 %10 to i1
  %12 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %11, double noundef 0.000000e+00) #7
  %13 = zext i1 %12 to i8
  store i8 %13, ptr %9, align 1, !tbaa !14
  %14 = trunc i32 %0 to i8
  %15 = xor i8 %3, %14
  store i8 %15, ptr %2, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !17
  call fastcc void @load(ptr noundef nonnull %2, i32 noundef %0)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !18
  tail call void @__cq_invert_end() #8
  call fastcc void @load(ptr noundef nonnull %2, i32 noundef %0)
  %16 = load i8, ptr %2, align 1, !tbaa !6
  %17 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %16) #6
  %18 = zext i8 %17 to i32
  %19 = load i8, ptr %4, align 1, !tbaa !11, !range !12, !noundef !13
  %20 = trunc nuw i8 %19 to i1
  %21 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %20) #6
  %22 = select i1 %21, i32 256, i32 0
  %23 = or disjoint i32 %22, %18
  %24 = load i8, ptr %9, align 1, !tbaa !14, !range !12, !noundef !13
  %25 = trunc nuw i8 %24 to i1
  %26 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %25) #6
  %27 = select i1 %26, i32 512, i32 0
  %28 = or disjoint i32 %23, %27
  call void @llvm.lifetime.end.p0(i64 3, ptr nonnull %2) #6
  ret i32 %28
}

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @load(ptr nocapture noundef %0, i32 noundef %1) unnamed_addr #5 {
  %3 = getelementptr inbounds i8, ptr %0, i64 2
  br label %8

4:                                                ; preds = %16
  %5 = getelementptr inbounds i8, ptr %0, i64 2
  %6 = load i8, ptr %5, align 1, !tbaa !14, !range !12, !noundef !13
  %7 = trunc nuw i8 %6 to i1
  br i1 %7, label %19, label %22

8:                                                ; preds = %2, %16
  %9 = phi i32 [ 1, %2 ], [ %17, %16 ]
  %10 = icmp eq i32 %9, %1
  br i1 %10, label %11, label %16

11:                                               ; preds = %8
  %12 = load i8, ptr %3, align 1, !tbaa !14, !range !12, !noundef !13
  %13 = trunc nuw i8 %12 to i1
  %14 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %13, double noundef 1.000000e+00) #7
  %15 = zext i1 %14 to i8
  store i8 %15, ptr %3, align 1, !tbaa !14
  br label %16

16:                                               ; preds = %8, %11
  %17 = add nuw nsw i32 %9, 1
  %18 = icmp eq i32 %17, 3
  br i1 %18, label %4, label %8, !llvm.loop !19

19:                                               ; preds = %4
  %20 = load i8, ptr %0, align 1, !tbaa !6
  %21 = xor i8 %20, 5
  store i8 %21, ptr %0, align 1, !tbaa !6
  br label %22

22:                                               ; preds = %19, %4
  %23 = getelementptr inbounds i8, ptr %0, i64 1
  %24 = load i8, ptr %23, align 1, !tbaa !11, !range !12, !noundef !13
  %25 = icmp ne i8 %24, %6
  %26 = zext i1 %25 to i8
  store i8 %26, ptr %23, align 1, !tbaa !11
  %27 = load i8, ptr %0, align 1, !tbaa !6
  %28 = icmp eq i8 %27, 5
  %29 = zext i1 %28 to i8
  %30 = icmp ne i8 %6, %29
  %31 = zext i1 %30 to i8
  store i8 %31, ptr %5, align 1, !tbaa !14
  ret void
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { mustprogress nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #3 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { noinline nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #6 = { nounwind }
attributes #7 = { nomerge nounwind }
attributes #8 = { noduplicate nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{!7, !8, i64 0}
!7 = !{!"", !8, i64 0, !10, i64 1, !10, i64 2}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{!"_Bool", !8, i64 0}
!11 = !{!7, !10, i64 1}
!12 = !{i8 0, i8 2}
!13 = !{}
!14 = !{!7, !10, i64 2}
!15 = !{i64 2147516091}
!16 = !{i64 2147516147}
!17 = !{i64 2147521625}
!18 = !{i64 2147521681}
!19 = distinct !{!19, !20, !21}
!20 = !{!"llvm.loop.mustprogress"}
!21 = !{!"llvm.loop.unroll.disable"}
