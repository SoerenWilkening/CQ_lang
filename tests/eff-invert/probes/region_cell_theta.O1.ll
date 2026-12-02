; ModuleID = 'tests/eff-invert/probes/region_cell_theta.c'
source_filename = "tests/eff-invert/probes/region_cell_theta.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@RL_WS = internal unnamed_addr constant [8 x i8] c"\00\05\10\15\10\15 %", align 1

; Function Attrs: nounwind ssp uwtable
define i32 @rct_bool() local_unnamed_addr #0 {
  %1 = alloca [3 x i8], align 1
  call void @llvm.lifetime.start.p0(i64 3, ptr nonnull %1) #5
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(3) %1, i8 0, i64 3, i1 false)
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #6
  %3 = zext i1 %2 to i8
  store i8 %3, ptr %1, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !10
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef 0x4000C152382D7365) #6
  %5 = zext i1 %4 to i8
  store i8 %5, ptr %1, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !11
  tail call void @__cq_invert_end() #7
  br label %7

6:                                                ; preds = %7
  call void @llvm.lifetime.end.p0(i64 3, ptr nonnull %1) #5
  ret i32 %17

7:                                                ; preds = %0, %7
  %8 = phi i64 [ 0, %0 ], [ %18, %7 ]
  %9 = phi i32 [ 0, %0 ], [ %17, %7 ]
  %10 = getelementptr inbounds [3 x i8], ptr %1, i64 0, i64 %8
  %11 = load i8, ptr %10, align 1, !tbaa !6, !range !12, !noundef !13
  %12 = trunc nuw i8 %11 to i1
  %13 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %12) #5
  %14 = zext i1 %13 to i32
  %15 = trunc nuw nsw i64 %8 to i32
  %16 = shl nuw nsw i32 %14, %15
  %17 = add nuw nsw i32 %16, %9
  %18 = add nuw nsw i64 %8, 1
  %19 = icmp eq i64 %18, 3
  br i1 %19, label %6, label %7, !llvm.loop !14
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #2

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #4

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #4

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: nounwind ssp uwtable
define i32 @rct_add() local_unnamed_addr #0 {
  %1 = alloca [3 x i8], align 1
  call void @llvm.lifetime.start.p0(i64 3, ptr nonnull %1) #5
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(3) %1, i8 0, i64 3, i1 false)
  %2 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 1.000000e+00) #6
  %3 = add i8 %2, 3
  store i8 %3, ptr %1, align 1, !tbaa !17
  tail call void @__cq_invert_begin() #7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !18
  %4 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %3, double noundef 5.000000e-01) #6
  store i8 %4, ptr %1, align 1, !tbaa !17
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !19
  tail call void @__cq_invert_end() #7
  %5 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %4, double noundef 2.500000e-01) #6
  store i8 %5, ptr %1, align 1, !tbaa !17
  br label %7

6:                                                ; preds = %7
  call void @llvm.lifetime.end.p0(i64 3, ptr nonnull %1) #5
  ret i32 %17

7:                                                ; preds = %0, %7
  %8 = phi i64 [ 0, %0 ], [ %18, %7 ]
  %9 = phi i32 [ 0, %0 ], [ %17, %7 ]
  %10 = getelementptr inbounds [3 x i8], ptr %1, i64 0, i64 %8
  %11 = load i8, ptr %10, align 1, !tbaa !17
  %12 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %11) #5
  %13 = zext i8 %12 to i32
  %14 = trunc i64 %8 to i32
  %15 = shl i32 %14, 3
  %16 = shl nuw nsw i32 %13, %15
  %17 = add nuw nsw i32 %16, %9
  %18 = add nuw nsw i64 %8, 1
  %19 = icmp eq i64 %18, 3
  br i1 %19, label %6, label %7, !llvm.loop !20
}

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #3

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #3

; Function Attrs: nounwind ssp uwtable
define i32 @rct_read() local_unnamed_addr #0 {
  %1 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %1) #5
  store i32 0, ptr %1, align 4
  %2 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 2.000000e+00) #6
  %4 = zext i1 %3 to i8
  store i8 %4, ptr %1, align 4, !tbaa !6
  %5 = getelementptr inbounds i8, ptr %1, i64 1
  %6 = load i8, ptr %5, align 1, !tbaa !6
  %7 = trunc nuw i8 %6 to i1
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 1.000000e+00) #6
  %9 = zext i1 %8 to i8
  store i8 %9, ptr %5, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !21
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef 2.000000e+00) #6
  %11 = zext i1 %10 to i8
  store i8 %11, ptr %1, align 4, !tbaa !6
  %12 = getelementptr inbounds i8, ptr %1, i64 1
  %13 = load i8, ptr %12, align 1, !tbaa !6
  %14 = trunc nuw i8 %13 to i1
  %15 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %14, double noundef 1.000000e+00) #6
  %16 = zext i1 %15 to i8
  store i8 %16, ptr %12, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !22
  tail call void @__cq_invert_end() #7
  br label %30

17:                                               ; preds = %30
  %18 = select i1 %15, i8 -16, i8 0
  %19 = select i1 %10, i8 -7, i8 0
  %20 = select i1 %8, i8 -16, i8 0
  %21 = select i1 %3, i8 -7, i8 0
  %22 = add i8 %21, %2
  %23 = add i8 %20, %22
  %24 = add i8 %19, %23
  %25 = add i8 %18, %24
  %26 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %25) #5
  %27 = zext i8 %26 to i32
  %28 = shl nuw nsw i32 %27, 4
  %29 = add nuw nsw i32 %28, %40
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %1) #5
  ret i32 %29

30:                                               ; preds = %0, %30
  %31 = phi i64 [ 0, %0 ], [ %41, %30 ]
  %32 = phi i32 [ 0, %0 ], [ %40, %30 ]
  %33 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %31
  %34 = load i8, ptr %33, align 1, !tbaa !6, !range !12, !noundef !13
  %35 = trunc nuw i8 %34 to i1
  %36 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %35) #5
  %37 = zext i1 %36 to i32
  %38 = trunc nuw nsw i64 %31 to i32
  %39 = shl nuw nsw i32 %37, %38
  %40 = add nuw nsw i32 %39, %32
  %41 = add nuw nsw i64 %31, 1
  %42 = icmp eq i64 %41, 4
  br i1 %42, label %17, label %30, !llvm.loop !23
}

declare zeroext i8 @cq_theta_reg(i8 noundef zeroext, double noundef) local_unnamed_addr #3

declare zeroext i8 @cq_measure_reg(i8 noundef zeroext) local_unnamed_addr #3

; Function Attrs: nounwind ssp uwtable
define i32 @rct_lookup() local_unnamed_addr #0 {
  %1 = alloca [8 x i8], align 8
  call void @llvm.lifetime.start.p0(i64 8, ptr nonnull %1) #5
  store i64 0, ptr %1, align 8
  %2 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #6
  %4 = zext i1 %3 to i8
  store i8 %4, ptr %1, align 8, !tbaa !6
  %5 = getelementptr inbounds i8, ptr %1, i64 1
  %6 = load i8, ptr %5, align 1, !tbaa !6, !range !12, !noundef !13
  %7 = trunc nuw i8 %6 to i1
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 1.000000e+00) #6
  %9 = zext i1 %8 to i8
  store i8 %9, ptr %5, align 1, !tbaa !6
  %10 = getelementptr inbounds i8, ptr %1, i64 2
  %11 = load i8, ptr %10, align 2, !tbaa !6, !range !12, !noundef !13
  %12 = trunc nuw i8 %11 to i1
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %12, double noundef 1.000000e+00) #6
  %14 = zext i1 %13 to i8
  store i8 %14, ptr %10, align 2, !tbaa !6
  %15 = select i1 %8, i8 2, i8 0
  %16 = select i1 %13, i8 4, i8 0
  %17 = or disjoint i8 %15, %16
  %18 = or disjoint i8 %17, %4
  %19 = zext nneg i8 %18 to i64
  %20 = getelementptr inbounds [8 x i8], ptr @RL_WS, i64 0, i64 %19
  %21 = load i8, ptr %20, align 1, !tbaa !24
  tail call void @__cq_invert_begin() #7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !26
  %22 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef 1.000000e+00) #6
  %23 = zext i1 %22 to i8
  store i8 %23, ptr %1, align 8, !tbaa !6
  %24 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %8, double noundef 1.000000e+00) #6
  %25 = zext i1 %24 to i8
  store i8 %25, ptr %5, align 1, !tbaa !6
  %26 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %13, double noundef 1.000000e+00) #6
  %27 = zext i1 %26 to i8
  store i8 %27, ptr %10, align 2, !tbaa !6
  %28 = select i1 %24, i8 2, i8 0
  %29 = select i1 %26, i8 4, i8 0
  %30 = or disjoint i8 %28, %29
  %31 = or disjoint i8 %30, %23
  %32 = zext nneg i8 %31 to i64
  %33 = getelementptr inbounds [8 x i8], ptr @RL_WS, i64 0, i64 %32
  %34 = load i8, ptr %33, align 1, !tbaa !24
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !27
  tail call void @__cq_invert_end() #7
  br label %46

35:                                               ; preds = %46
  %36 = add i8 %21, %34
  %37 = sub i8 %2, %36
  %38 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %37) #5
  %39 = zext i8 %38 to i32
  %40 = shl nuw nsw i32 %39, 3
  %41 = add nuw nsw i32 %40, %56
  %42 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext 0) #5
  %43 = zext i8 %42 to i32
  %44 = shl nuw nsw i32 %43, 11
  %45 = add nuw nsw i32 %41, %44
  call void @llvm.lifetime.end.p0(i64 8, ptr nonnull %1) #5
  ret i32 %45

46:                                               ; preds = %0, %46
  %47 = phi i64 [ 0, %0 ], [ %57, %46 ]
  %48 = phi i32 [ 0, %0 ], [ %56, %46 ]
  %49 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %47
  %50 = load i8, ptr %49, align 1, !tbaa !6, !range !12, !noundef !13
  %51 = trunc nuw i8 %50 to i1
  %52 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %51) #5
  %53 = zext i1 %52 to i32
  %54 = trunc nuw nsw i64 %47 to i32
  %55 = shl nuw nsw i32 %53, %54
  %56 = add nuw nsw i32 %55, %48
  %57 = add nuw nsw i64 %47, 1
  %58 = icmp eq i64 %57, 3
  br i1 %58, label %35, label %46, !llvm.loop !28
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { mustprogress nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #3 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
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
!6 = !{!7, !7, i64 0}
!7 = !{!"_Bool", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{i64 2147514329}
!11 = !{i64 2147515425}
!12 = !{i8 0, i8 2}
!13 = !{}
!14 = distinct !{!14, !15, !16}
!15 = !{!"llvm.loop.mustprogress"}
!16 = !{!"llvm.loop.unroll.disable"}
!17 = !{!8, !8, i64 0}
!18 = !{i64 2147517310}
!19 = !{i64 2147518391}
!20 = distinct !{!20, !15, !16}
!21 = !{i64 2147522660}
!22 = !{i64 2147525093}
!23 = distinct !{!23, !15, !16}
!24 = !{!25, !25, i64 0}
!25 = !{!"_BitInt(8)", !8, i64 0}
!26 = !{i64 2147529490}
!27 = !{i64 2147533077}
!28 = distinct !{!28, !15, !16}
