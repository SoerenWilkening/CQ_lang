; ModuleID = 'invert_loop_regs.c'
source_filename = "invert_loop_regs.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 4096) i32 @ilr_i1(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 1
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #4
  br label %38

3:                                                ; preds = %38
  %4 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %7 = trunc i32 %0 to i8
  %8 = xor i8 %4, %7
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !6
  br label %9

9:                                                ; preds = %21, %3
  %10 = phi i8 [ %8, %3 ], [ %22, %21 ]
  %11 = phi i1 [ %6, %3 ], [ %26, %21 ]
  %12 = phi i64 [ 0, %3 ], [ %27, %21 ]
  br i1 %5, label %13, label %15

13:                                               ; preds = %9
  %14 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %11, double noundef 1.000000e+00) #5
  br label %15

15:                                               ; preds = %13, %9
  %16 = phi i1 [ %14, %13 ], [ %11, %9 ]
  br i1 %16, label %17, label %21

17:                                               ; preds = %15
  %18 = getelementptr inbounds i8, ptr %2, i64 %12
  %19 = load i8, ptr %18, align 1, !tbaa !7
  %20 = xor i8 %19, %10
  br label %21

21:                                               ; preds = %17, %15
  %22 = phi i8 [ %20, %17 ], [ %10, %15 ]
  %23 = getelementptr inbounds i8, ptr %2, i64 %12
  %24 = load i8, ptr %23, align 1, !tbaa !7
  %25 = icmp eq i8 %22, %24
  %26 = xor i1 %16, %25
  %27 = add nuw nsw i64 %12, 1
  %28 = icmp eq i64 %12, 0
  br i1 %28, label %9, label %29, !llvm.loop !10

29:                                               ; preds = %21
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !13
  tail call void @__cq_invert_end() #6
  %30 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %22) #4
  %31 = zext i8 %30 to i32
  %32 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #4
  %33 = select i1 %32, i32 1024, i32 0
  %34 = or disjoint i32 %33, %31
  %35 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %26) #4
  %36 = select i1 %35, i32 2048, i32 0
  %37 = or disjoint i32 %34, %36
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #4
  ret i32 %37

38:                                               ; preds = %1, %38
  %39 = phi i64 [ 0, %1 ], [ %46, %38 ]
  %40 = getelementptr inbounds [2 x i8], ptr %2, i64 0, i64 %39
  store i8 0, ptr %40, align 1, !tbaa !7
  %41 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %42 = trunc i64 %39 to i8
  %43 = mul nuw nsw i8 %42, 3
  %44 = add nuw nsw i8 %43, 10
  %45 = xor i8 %41, %44
  store i8 %45, ptr %40, align 1, !tbaa !7
  %46 = add nuw nsw i64 %39, 1
  %47 = icmp eq i64 %39, 0
  br i1 %47, label %38, label %3, !llvm.loop !14
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 4096) i32 @ilr_view(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 1
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #4
  br label %70

3:                                                ; preds = %70
  %4 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %7 = zext i1 %6 to i8
  %8 = trunc i32 %0 to i8
  %9 = xor i8 %4, %8
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !15
  br label %10

10:                                               ; preds = %25, %3
  %11 = phi i8 [ %9, %3 ], [ %26, %25 ]
  %12 = phi i8 [ %7, %3 ], [ %32, %25 ]
  %13 = phi i64 [ 0, %3 ], [ %33, %25 ]
  br i1 %5, label %14, label %18

14:                                               ; preds = %10
  %15 = trunc nuw i8 %12 to i1
  %16 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %15, double noundef 1.000000e+00) #5
  %17 = zext i1 %16 to i8
  br label %18

18:                                               ; preds = %14, %10
  %19 = phi i8 [ %17, %14 ], [ %12, %10 ]
  %20 = trunc nuw i8 %19 to i1
  br i1 %20, label %21, label %25

21:                                               ; preds = %18
  %22 = getelementptr inbounds i8, ptr %2, i64 %13
  %23 = load i8, ptr %22, align 1, !tbaa !7
  %24 = xor i8 %23, %11
  br label %25

25:                                               ; preds = %21, %18
  %26 = phi i8 [ %24, %21 ], [ %11, %18 ]
  %27 = getelementptr inbounds i8, ptr %2, i64 %13
  %28 = load i8, ptr %27, align 1, !tbaa !7
  %29 = icmp eq i8 %26, %28
  %30 = zext i1 %29 to i8
  %31 = icmp ne i8 %19, %30
  %32 = zext i1 %31 to i8
  %33 = add nuw nsw i64 %13, 1
  %34 = icmp eq i64 %13, 0
  br i1 %34, label %10, label %35, !llvm.loop !10

35:                                               ; preds = %25
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !16
  tail call void @__cq_invert_end() #6
  br label %36

36:                                               ; preds = %51, %35
  %37 = phi i8 [ %26, %35 ], [ %52, %51 ]
  %38 = phi i8 [ %32, %35 ], [ %58, %51 ]
  %39 = phi i64 [ 0, %35 ], [ %59, %51 ]
  br i1 %5, label %40, label %44

40:                                               ; preds = %36
  %41 = trunc nuw i8 %38 to i1
  %42 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %41, double noundef 1.000000e+00) #5
  %43 = zext i1 %42 to i8
  br label %44

44:                                               ; preds = %40, %36
  %45 = phi i8 [ %43, %40 ], [ %38, %36 ]
  %46 = trunc nuw i8 %45 to i1
  br i1 %46, label %47, label %51

47:                                               ; preds = %44
  %48 = getelementptr inbounds i8, ptr %2, i64 %39
  %49 = load i8, ptr %48, align 1, !tbaa !7
  %50 = xor i8 %49, %37
  br label %51

51:                                               ; preds = %47, %44
  %52 = phi i8 [ %50, %47 ], [ %37, %44 ]
  %53 = getelementptr inbounds i8, ptr %2, i64 %39
  %54 = load i8, ptr %53, align 1, !tbaa !7
  %55 = icmp eq i8 %52, %54
  %56 = zext i1 %55 to i8
  %57 = icmp ne i8 %45, %56
  %58 = zext i1 %57 to i8
  %59 = add nuw nsw i64 %39, 1
  %60 = icmp eq i64 %39, 0
  br i1 %60, label %36, label %61, !llvm.loop !10

61:                                               ; preds = %51
  %62 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %52) #4
  %63 = zext i8 %62 to i32
  %64 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #4
  %65 = select i1 %64, i32 1024, i32 0
  %66 = or disjoint i32 %65, %63
  %67 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %57) #4
  %68 = select i1 %67, i32 2048, i32 0
  %69 = or disjoint i32 %66, %68
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #4
  ret i32 %69

70:                                               ; preds = %1, %70
  %71 = phi i64 [ 0, %1 ], [ %78, %70 ]
  %72 = getelementptr inbounds [2 x i8], ptr %2, i64 0, i64 %71
  store i8 0, ptr %72, align 1, !tbaa !7
  %73 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #5
  %74 = trunc i64 %71 to i8
  %75 = mul nuw nsw i8 %74, 3
  %76 = add nuw nsw i8 %75, 10
  %77 = xor i8 %73, %76
  store i8 %77, ptr %72, align 1, !tbaa !7
  %78 = add nuw nsw i64 %71, 1
  %79 = icmp eq i64 %71, 0
  br i1 %79, label %70, label %3, !llvm.loop !17
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { nounwind }
attributes #5 = { nomerge nounwind }
attributes #6 = { noduplicate nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{i64 2147516901}
!7 = !{!8, !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = distinct !{!10, !11, !12}
!11 = !{!"llvm.loop.mustprogress"}
!12 = !{!"llvm.loop.unroll.disable"}
!13 = !{i64 2147516957}
!14 = distinct !{!14, !11, !12}
!15 = !{i64 2147523473}
!16 = !{i64 2147523529}
!17 = distinct !{!17, !11, !12}
