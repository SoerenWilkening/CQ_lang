; ModuleID = 'invert_bool_cell.c'
source_filename = "invert_bool_cell.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

%struct.node = type { [2 x i8], i8, i8, i8 }

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 4096) i32 @ibc_width(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 1
  %3 = alloca %struct.node, align 1
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #6
  call void @llvm.lifetime.start.p0(i64 5, ptr nonnull %3) #6
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(5) %3, i8 0, i64 5, i1 false)
  br label %53

4:                                                ; preds = %53
  %5 = tail call i32 @cq_theta_si32(i32 noundef 0, double noundef 0.000000e+00) #7
  %6 = xor i32 %5, %0
  %7 = load i8, ptr %3, align 1, !tbaa !6, !range !10, !noundef !11
  %8 = trunc nuw i8 %7 to i1
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %8, double noundef 0.000000e+00) #7
  %10 = zext i1 %9 to i8
  store i8 %10, ptr %3, align 1, !tbaa !6
  %11 = getelementptr inbounds i8, ptr %3, i64 1
  %12 = load i8, ptr %11, align 1, !tbaa !6, !range !10, !noundef !11
  %13 = trunc nuw i8 %12 to i1
  %14 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %13, double noundef 0.000000e+00) #7
  %15 = zext i1 %14 to i8
  store i8 %15, ptr %11, align 1, !tbaa !6
  %16 = getelementptr inbounds i8, ptr %3, i64 2
  %17 = load i8, ptr %16, align 1, !tbaa !12
  %18 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext %17, double noundef 0.000000e+00) #7
  store i8 %18, ptr %16, align 1, !tbaa !12
  %19 = getelementptr inbounds i8, ptr %3, i64 3
  %20 = load i8, ptr %19, align 1, !tbaa !14, !range !10, !noundef !11
  %21 = trunc nuw i8 %20 to i1
  %22 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %21, double noundef 0.000000e+00) #7
  %23 = zext i1 %22 to i8
  store i8 %23, ptr %19, align 1, !tbaa !14
  %24 = getelementptr inbounds i8, ptr %3, i64 4
  %25 = load i8, ptr %24, align 1, !tbaa !15, !range !10, !noundef !11
  %26 = trunc nuw i8 %25 to i1
  %27 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %26, double noundef 0.000000e+00) #7
  %28 = zext i1 %27 to i8
  store i8 %28, ptr %24, align 1, !tbaa !15
  %29 = xor i8 %10, 1
  store i8 %29, ptr %3, align 1, !tbaa !6
  tail call void @__cq_invert_begin() #8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !16
  call fastcc void @prep(ptr noundef nonnull %3, ptr noundef nonnull %2, i32 noundef %6)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !17
  tail call void @__cq_invert_end() #8
  call fastcc void @prep(ptr noundef nonnull %3, ptr noundef nonnull %2, i32 noundef %6)
  %30 = load i8, ptr %16, align 1, !tbaa !12
  %31 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %30) #6
  %32 = zext i8 %31 to i32
  %33 = load i8, ptr %3, align 1, !tbaa !6, !range !10, !noundef !11
  %34 = trunc nuw i8 %33 to i1
  %35 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %34) #6
  %36 = select i1 %35, i32 256, i32 0
  %37 = or disjoint i32 %36, %32
  %38 = load i8, ptr %11, align 1, !tbaa !6, !range !10, !noundef !11
  %39 = trunc nuw i8 %38 to i1
  %40 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %39) #6
  %41 = select i1 %40, i32 512, i32 0
  %42 = or disjoint i32 %37, %41
  %43 = load i8, ptr %19, align 1, !tbaa !14, !range !10, !noundef !11
  %44 = trunc nuw i8 %43 to i1
  %45 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %44) #6
  %46 = select i1 %45, i32 1024, i32 0
  %47 = or disjoint i32 %42, %46
  %48 = load i8, ptr %24, align 1, !tbaa !15, !range !10, !noundef !11
  %49 = trunc nuw i8 %48 to i1
  %50 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %49) #6
  %51 = select i1 %50, i32 2048, i32 0
  %52 = or disjoint i32 %47, %51
  call void @llvm.lifetime.end.p0(i64 5, ptr nonnull %3) #6
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #6
  ret i32 %52

53:                                               ; preds = %1, %53
  %54 = phi i64 [ 0, %1 ], [ %61, %53 ]
  %55 = getelementptr inbounds [2 x i8], ptr %2, i64 0, i64 %54
  store i8 0, ptr %55, align 1, !tbaa !18
  %56 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #7
  %57 = trunc i64 %54 to i8
  %58 = mul nuw nsw i8 %57, 3
  %59 = add nuw nsw i8 %58, 10
  %60 = xor i8 %56, %59
  store i8 %60, ptr %55, align 1, !tbaa !18
  %61 = add nuw nsw i64 %54, 1
  %62 = icmp eq i64 %54, 0
  br i1 %62, label %53, label %4, !llvm.loop !19
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #2

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare i32 @cq_theta_si32(i32 noundef, double noundef) local_unnamed_addr #3

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #4

; Function Attrs: nounwind ssp uwtable
define internal fastcc void @prep(ptr nocapture noundef %0, ptr nocapture noundef readonly %1, i32 noundef %2) unnamed_addr #0 {
  %4 = getelementptr inbounds i8, ptr %0, i64 1
  br label %20

5:                                                ; preds = %28
  %6 = getelementptr inbounds i8, ptr %0, i64 1
  %7 = load i8, ptr %6, align 1, !tbaa !6, !range !10, !noundef !11
  %8 = load i8, ptr %0, align 1, !tbaa !6, !range !10, !noundef !11
  %9 = icmp ne i8 %8, %7
  %10 = zext i1 %9 to i8
  store i8 %10, ptr %0, align 1, !tbaa !6
  %11 = getelementptr inbounds i8, ptr %0, i64 3
  %12 = load i8, ptr %11, align 1, !tbaa !14, !range !10, !noundef !11
  %13 = icmp ne i8 %12, %7
  %14 = zext i1 %13 to i8
  store i8 %14, ptr %11, align 1, !tbaa !14
  %15 = getelementptr inbounds i8, ptr %0, i64 4
  %16 = getelementptr inbounds i8, ptr %0, i64 4
  %17 = getelementptr inbounds i8, ptr %0, i64 2
  %18 = getelementptr inbounds i8, ptr %0, i64 2
  %19 = sext i32 %2 to i64
  br label %32

20:                                               ; preds = %3, %28
  %21 = phi i32 [ 1, %3 ], [ %29, %28 ]
  %22 = icmp eq i32 %21, %2
  br i1 %22, label %23, label %28

23:                                               ; preds = %20
  %24 = load i8, ptr %4, align 1, !tbaa !6, !range !10, !noundef !11
  %25 = trunc nuw i8 %24 to i1
  %26 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %25, double noundef 1.000000e+00) #7
  %27 = zext i1 %26 to i8
  store i8 %27, ptr %4, align 1, !tbaa !6
  br label %28

28:                                               ; preds = %20, %23
  %29 = add nuw nsw i32 %21, 1
  %30 = icmp eq i32 %29, 3
  br i1 %30, label %5, label %20, !llvm.loop !22

31:                                               ; preds = %65
  ret void

32:                                               ; preds = %5, %65
  %33 = phi i64 [ 0, %5 ], [ %34, %65 ]
  %34 = add nuw nsw i64 %33, 1
  %35 = trunc nuw nsw i64 %34 to i32
  %36 = trunc nuw nsw i64 %33 to i32
  br label %40

37:                                               ; preds = %57
  %38 = load i8, ptr %16, align 1, !tbaa !15, !range !10, !noundef !11
  %39 = trunc nuw i8 %38 to i1
  br i1 %39, label %60, label %65

40:                                               ; preds = %32, %57
  %41 = phi i32 [ %58, %57 ], [ %35, %32 ]
  %42 = load i8, ptr %11, align 1, !tbaa !14, !range !10, !noundef !11
  %43 = trunc nuw i8 %42 to i1
  %44 = icmp eq i32 %41, %2
  %45 = and i1 %44, %43
  br i1 %45, label %46, label %57

46:                                               ; preds = %40
  %47 = load i8, ptr %15, align 1, !tbaa !15, !range !10, !noundef !11
  %48 = trunc nuw i8 %47 to i1
  %49 = sub nuw nsw i32 %41, %36
  %50 = uitofp nneg i32 %49 to double
  %51 = fdiv double 1.000000e+00, %50
  %52 = tail call double @llvm.sqrt.f64(double %51)
  %53 = tail call double @llvm.asin.f64(double %52)
  %54 = fmul double %53, 2.000000e+00
  %55 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %48, double noundef %54) #7
  %56 = zext i1 %55 to i8
  store i8 %56, ptr %15, align 1, !tbaa !15
  br label %57

57:                                               ; preds = %40, %46
  %58 = add nuw nsw i32 %41, 1
  %59 = icmp eq i32 %58, 3
  br i1 %59, label %37, label %40, !llvm.loop !23

60:                                               ; preds = %37
  %61 = getelementptr inbounds i8, ptr %1, i64 %33
  %62 = load i8, ptr %61, align 1, !tbaa !18
  %63 = load i8, ptr %17, align 1, !tbaa !12
  %64 = xor i8 %63, %62
  store i8 %64, ptr %17, align 1, !tbaa !12
  br label %65

65:                                               ; preds = %60, %37
  %66 = load i8, ptr %11, align 1, !tbaa !14, !range !10, !noundef !11
  %67 = icmp ne i8 %66, %38
  %68 = zext i1 %67 to i8
  store i8 %68, ptr %11, align 1, !tbaa !14
  %69 = load i8, ptr %18, align 1, !tbaa !12
  %70 = getelementptr inbounds i8, ptr %1, i64 %33
  %71 = load i8, ptr %70, align 1, !tbaa !18
  %72 = icmp eq i8 %69, %71
  %73 = icmp slt i64 %33, %19
  %74 = and i1 %73, %72
  %75 = zext i1 %74 to i8
  %76 = icmp ne i8 %38, %75
  %77 = zext i1 %76 to i8
  store i8 %77, ptr %16, align 1, !tbaa !15
  %78 = icmp eq i64 %33, 0
  br i1 %78, label %32, label %31, !llvm.loop !24
}

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #4

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare double @llvm.sqrt.f64(double) #5

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare double @llvm.asin.f64(double) #5

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { mustprogress nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #3 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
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
!6 = !{!7, !7, i64 0}
!7 = !{!"_Bool", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{i8 0, i8 2}
!11 = !{}
!12 = !{!13, !8, i64 2}
!13 = !{!"", !8, i64 0, !8, i64 2, !7, i64 3, !7, i64 4}
!14 = !{!13, !7, i64 3}
!15 = !{!13, !7, i64 4}
!16 = !{i64 2148335855}
!17 = !{i64 2148335911}
!18 = !{!8, !8, i64 0}
!19 = distinct !{!19, !20, !21}
!20 = !{!"llvm.loop.mustprogress"}
!21 = !{!"llvm.loop.unroll.disable"}
!22 = distinct !{!22, !20, !21}
!23 = distinct !{!23, !20, !21}
!24 = distinct !{!24, !20, !21}
