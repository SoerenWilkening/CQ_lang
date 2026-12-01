; ModuleID = 'invert_loop_cells.c'
source_filename = "invert_loop_cells.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

%struct.node = type { i8, i8, i8 }

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 1024) i32 @ilc_hfg(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 2
  %3 = alloca %struct.node, align 1
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #6
  store i16 3338, ptr %2, align 2
  call void @llvm.lifetime.start.p0(i64 3, ptr nonnull %3) #6
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(3) %3, i8 0, i64 3, i1 false)
  %4 = tail call i32 @cq_theta_si32(i32 noundef 0, double noundef 0.000000e+00) #7
  %5 = xor i32 %4, %0
  %6 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #7
  store i8 %6, ptr %3, align 1, !tbaa !6
  %7 = getelementptr inbounds i8, ptr %3, i64 1
  %8 = load i8, ptr %7, align 1, !tbaa !11, !range !12, !noundef !13
  %9 = trunc nuw i8 %8 to i1
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %9, double noundef 0.000000e+00) #7
  %11 = zext i1 %10 to i8
  store i8 %11, ptr %7, align 1, !tbaa !11
  %12 = getelementptr inbounds i8, ptr %3, i64 2
  %13 = load i8, ptr %12, align 1, !tbaa !14, !range !12, !noundef !13
  %14 = trunc nuw i8 %13 to i1
  %15 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %14, double noundef 0.000000e+00) #7
  %16 = zext i1 %15 to i8
  store i8 %16, ptr %12, align 1, !tbaa !14
  %17 = trunc i32 %0 to i8
  %18 = xor i8 %6, %17
  store i8 %18, ptr %3, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !15
  call fastcc void @hfg(ptr noundef nonnull %3, ptr noundef nonnull %2, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !16
  tail call void @__cq_invert_end() #8
  call fastcc void @hfg(ptr noundef nonnull %3, ptr noundef nonnull %2, i32 noundef %5)
  %19 = load i8, ptr %3, align 1, !tbaa !6
  %20 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %19) #6
  %21 = zext i8 %20 to i32
  %22 = load i8, ptr %7, align 1, !tbaa !11, !range !12, !noundef !13
  %23 = trunc nuw i8 %22 to i1
  %24 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %23) #6
  %25 = select i1 %24, i32 256, i32 0
  %26 = or disjoint i32 %25, %21
  %27 = load i8, ptr %12, align 1, !tbaa !14, !range !12, !noundef !13
  %28 = trunc nuw i8 %27 to i1
  %29 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %28) #6
  %30 = select i1 %29, i32 512, i32 0
  %31 = or disjoint i32 %26, %30
  call void @llvm.lifetime.end.p0(i64 3, ptr nonnull %3) #6
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #6
  ret i32 %31
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #2

declare i32 @cq_theta_si32(i32 noundef, double noundef) local_unnamed_addr #3

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #3

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #4

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @hfg(ptr nocapture noundef %0, ptr nocapture noundef readonly %1, i32 noundef %2) unnamed_addr #5 {
  %4 = getelementptr inbounds i8, ptr %0, i64 2
  %5 = getelementptr inbounds i8, ptr %0, i64 1
  %6 = sext i32 %2 to i64
  br label %8

7:                                                ; preds = %8
  ret void

8:                                                ; preds = %3, %8
  %9 = phi i64 [ 0, %3 ], [ %25, %8 ]
  %10 = load i8, ptr %4, align 1, !tbaa !14, !range !12, !noundef !13
  %11 = trunc nuw i8 %10 to i1
  %12 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %11, double noundef 1.000000e+00) #7
  %13 = zext i1 %12 to i8
  store i8 %13, ptr %4, align 1, !tbaa !14
  %14 = load i8, ptr %5, align 1, !tbaa !11, !range !12, !noundef !13
  %15 = icmp ne i8 %14, %13
  %16 = zext i1 %15 to i8
  store i8 %16, ptr %5, align 1, !tbaa !11
  %17 = load i8, ptr %0, align 1, !tbaa !6
  %18 = getelementptr inbounds i8, ptr %1, i64 %9
  %19 = load i8, ptr %18, align 1, !tbaa !17
  %20 = icmp eq i8 %17, %19
  %21 = icmp slt i64 %9, %6
  %22 = and i1 %21, %20
  %23 = xor i1 %12, %22
  %24 = zext i1 %23 to i8
  store i8 %24, ptr %4, align 1, !tbaa !14
  %25 = add nuw nsw i64 %9, 1
  %26 = icmp eq i64 %9, 0
  br i1 %26, label %8, label %7, !llvm.loop !18
}

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #4

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 1024) i32 @ilc_heg(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 2
  %3 = alloca %struct.node, align 1
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #6
  store i16 3338, ptr %2, align 2
  call void @llvm.lifetime.start.p0(i64 3, ptr nonnull %3) #6
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(3) %3, i8 0, i64 3, i1 false)
  %4 = tail call i32 @cq_theta_si32(i32 noundef 0, double noundef 0.000000e+00) #7
  %5 = xor i32 %4, %0
  %6 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #7
  store i8 %6, ptr %3, align 1, !tbaa !6
  %7 = getelementptr inbounds i8, ptr %3, i64 1
  %8 = load i8, ptr %7, align 1, !tbaa !11, !range !12, !noundef !13
  %9 = trunc nuw i8 %8 to i1
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %9, double noundef 0.000000e+00) #7
  %11 = zext i1 %10 to i8
  store i8 %11, ptr %7, align 1, !tbaa !11
  %12 = getelementptr inbounds i8, ptr %3, i64 2
  %13 = load i8, ptr %12, align 1, !tbaa !14, !range !12, !noundef !13
  %14 = trunc nuw i8 %13 to i1
  %15 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %14, double noundef 0.000000e+00) #7
  %16 = zext i1 %15 to i8
  store i8 %16, ptr %12, align 1, !tbaa !14
  %17 = trunc i32 %0 to i8
  %18 = xor i8 %6, %17
  store i8 %18, ptr %3, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !21
  call fastcc void @heg(ptr noundef nonnull %3, ptr noundef nonnull %2, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !22
  tail call void @__cq_invert_end() #8
  call fastcc void @heg(ptr noundef nonnull %3, ptr noundef nonnull %2, i32 noundef %5)
  %19 = load i8, ptr %3, align 1, !tbaa !6
  %20 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %19) #6
  %21 = zext i8 %20 to i32
  %22 = load i8, ptr %7, align 1, !tbaa !11, !range !12, !noundef !13
  %23 = trunc nuw i8 %22 to i1
  %24 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %23) #6
  %25 = select i1 %24, i32 256, i32 0
  %26 = or disjoint i32 %25, %21
  %27 = load i8, ptr %12, align 1, !tbaa !14, !range !12, !noundef !13
  %28 = trunc nuw i8 %27 to i1
  %29 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %28) #6
  %30 = select i1 %29, i32 512, i32 0
  %31 = or disjoint i32 %26, %30
  call void @llvm.lifetime.end.p0(i64 3, ptr nonnull %3) #6
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #6
  ret i32 %31
}

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @heg(ptr nocapture noundef %0, ptr nocapture noundef readonly %1, i32 noundef %2) unnamed_addr #5 {
  %4 = getelementptr inbounds i8, ptr %0, i64 2
  %5 = sext i32 %2 to i64
  br label %7

6:                                                ; preds = %18
  ret void

7:                                                ; preds = %3, %18
  %8 = phi i64 [ 0, %3 ], [ %27, %18 ]
  %9 = load i8, ptr %4, align 1, !tbaa !14, !range !12, !noundef !13
  %10 = trunc nuw i8 %9 to i1
  %11 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %10, double noundef 1.000000e+00) #7
  %12 = zext i1 %11 to i8
  store i8 %12, ptr %4, align 1, !tbaa !14
  br i1 %11, label %13, label %18

13:                                               ; preds = %7
  %14 = getelementptr inbounds i8, ptr %1, i64 %8
  %15 = load i8, ptr %14, align 1, !tbaa !17
  %16 = load i8, ptr %0, align 1, !tbaa !6
  %17 = xor i8 %16, %15
  store i8 %17, ptr %0, align 1, !tbaa !6
  br label %18

18:                                               ; preds = %13, %7
  %19 = load i8, ptr %0, align 1, !tbaa !6
  %20 = getelementptr inbounds i8, ptr %1, i64 %8
  %21 = load i8, ptr %20, align 1, !tbaa !17
  %22 = icmp eq i8 %19, %21
  %23 = icmp slt i64 %8, %5
  %24 = and i1 %23, %22
  %25 = xor i1 %11, %24
  %26 = zext i1 %25 to i8
  store i8 %26, ptr %4, align 1, !tbaa !14
  %27 = add nuw nsw i64 %8, 1
  %28 = icmp eq i64 %8, 0
  br i1 %28, label %7, label %6, !llvm.loop !23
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
!15 = !{i64 2147517911}
!16 = !{i64 2147517967}
!17 = !{!8, !8, i64 0}
!18 = distinct !{!18, !19, !20}
!19 = !{!"llvm.loop.mustprogress"}
!20 = !{!"llvm.loop.unroll.disable"}
!21 = !{i64 2147524472}
!22 = !{i64 2147524528}
!23 = distinct !{!23, !19, !20}
