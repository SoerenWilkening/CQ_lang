; ModuleID = 'tests/eff-invert/probes/region_fwd.c'
source_filename = "tests/eff-invert/probes/region_fwd.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@W = internal unnamed_addr constant [4 x i16] [i16 5, i16 6, i16 7, i16 9], align 2

; Function Attrs: noinline nounwind ssp uwtable
define range(i32 0, 65540) i32 @rf_fwd(i16 noundef zeroext %0, double noundef %1, double noundef %2) local_unnamed_addr #0 {
  %4 = alloca [4 x i8], align 4
  %5 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %0, double noundef %1) #5
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %4) #6
  store i32 0, ptr %4, align 4
  br label %7

6:                                                ; preds = %18
  tail call void @__cq_invert_begin() #7
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !6
  br label %24

7:                                                ; preds = %3, %18
  %8 = phi i64 [ 0, %3 ], [ %21, %18 ]
  %9 = phi i16 [ %5, %3 ], [ %20, %18 ]
  %10 = getelementptr inbounds [4 x i8], ptr %4, i64 0, i64 %8
  %11 = load i8, ptr %10, align 1, !tbaa !7, !range !11, !noundef !12
  %12 = trunc nuw i8 %11 to i1
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %12, double noundef %2) #5
  %14 = zext i1 %13 to i8
  store i8 %14, ptr %10, align 1, !tbaa !7
  br i1 %13, label %15, label %18

15:                                               ; preds = %7
  %16 = getelementptr inbounds [4 x i16], ptr @W, i64 0, i64 %8
  %17 = load i16, ptr %16, align 2, !tbaa !13
  br label %18

18:                                               ; preds = %7, %15
  %19 = phi i16 [ %17, %15 ], [ 0, %7 ]
  %20 = sub i16 %9, %19
  %21 = add nuw nsw i64 %8, 1
  %22 = icmp eq i64 %21, 4
  br i1 %22, label %6, label %7, !llvm.loop !15

23:                                               ; preds = %35
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !18
  tail call void @__cq_invert_end() #7
  br label %66

24:                                               ; preds = %6, %35
  %25 = phi i64 [ 0, %6 ], [ %38, %35 ]
  %26 = phi i16 [ %20, %6 ], [ %37, %35 ]
  %27 = getelementptr inbounds [4 x i8], ptr %4, i64 0, i64 %25
  %28 = load i8, ptr %27, align 1, !tbaa !7, !range !11, !noundef !12
  %29 = trunc nuw i8 %28 to i1
  %30 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %29, double noundef %2) #5
  %31 = zext i1 %30 to i8
  store i8 %31, ptr %27, align 1, !tbaa !7
  br i1 %30, label %32, label %35

32:                                               ; preds = %24
  %33 = getelementptr inbounds [4 x i16], ptr @W, i64 0, i64 %25
  %34 = load i16, ptr %33, align 2, !tbaa !13
  br label %35

35:                                               ; preds = %24, %32
  %36 = phi i16 [ %34, %32 ], [ 0, %24 ]
  %37 = sub i16 %26, %36
  %38 = add nuw nsw i64 %25, 1
  %39 = icmp eq i64 %38, 4
  br i1 %39, label %23, label %24, !llvm.loop !19

40:                                               ; preds = %77
  %41 = tail call zeroext i16 @cq_measure_ui16(i16 noundef zeroext %79) #6
  %42 = zext i16 %41 to i32
  %43 = load i8, ptr %4, align 4, !tbaa !7, !range !11, !noundef !12
  %44 = trunc nuw i8 %43 to i1
  %45 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %44) #6
  %46 = zext i1 %45 to i32
  %47 = add nuw nsw i32 %46, %42
  %48 = getelementptr inbounds i8, ptr %4, i64 1
  %49 = load i8, ptr %48, align 1, !tbaa !7, !range !11, !noundef !12
  %50 = trunc nuw i8 %49 to i1
  %51 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %50) #6
  %52 = zext i1 %51 to i32
  %53 = add nuw nsw i32 %47, %52
  %54 = getelementptr inbounds i8, ptr %4, i64 2
  %55 = load i8, ptr %54, align 2, !tbaa !7, !range !11, !noundef !12
  %56 = trunc nuw i8 %55 to i1
  %57 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %56) #6
  %58 = zext i1 %57 to i32
  %59 = add nuw nsw i32 %53, %58
  %60 = getelementptr inbounds i8, ptr %4, i64 3
  %61 = load i8, ptr %60, align 1, !tbaa !7, !range !11, !noundef !12
  %62 = trunc nuw i8 %61 to i1
  %63 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %62) #6
  %64 = zext i1 %63 to i32
  %65 = add nuw nsw i32 %59, %64
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %4) #6
  ret i32 %65

66:                                               ; preds = %23, %77
  %67 = phi i64 [ 0, %23 ], [ %80, %77 ]
  %68 = phi i16 [ %37, %23 ], [ %79, %77 ]
  %69 = getelementptr inbounds [4 x i8], ptr %4, i64 0, i64 %67
  %70 = load i8, ptr %69, align 1, !tbaa !7, !range !11, !noundef !12
  %71 = trunc nuw i8 %70 to i1
  %72 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %71, double noundef %2) #5
  %73 = zext i1 %72 to i8
  store i8 %73, ptr %69, align 1, !tbaa !7
  br i1 %72, label %74, label %77

74:                                               ; preds = %66
  %75 = getelementptr inbounds [4 x i16], ptr @W, i64 0, i64 %67
  %76 = load i16, ptr %75, align 2, !tbaa !13
  br label %77

77:                                               ; preds = %66, %74
  %78 = phi i16 [ %76, %74 ], [ 0, %66 ]
  %79 = sub i16 %68, %78
  %80 = add nuw nsw i64 %67, 1
  %81 = icmp eq i64 %80, 4
  br i1 %81, label %40, label %66, !llvm.loop !20
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i16 @cq_theta_ui16(i16 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i16 @cq_measure_ui16(i16 noundef zeroext) local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 65541) i32 @rf_call(i1 noundef zeroext %0, double noundef %1, i16 noundef zeroext %2, double noundef %3, double noundef %4) local_unnamed_addr #4 {
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %0, double noundef %1) #5
  br i1 %6, label %7, label %9

7:                                                ; preds = %5
  %8 = tail call i32 @rf_fwd(i16 noundef zeroext %2, double noundef %3, double noundef %4)
  br label %9

9:                                                ; preds = %7, %5
  %10 = phi i32 [ %8, %7 ], [ 0, %5 ]
  %11 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %6) #6
  %12 = zext i1 %11 to i32
  %13 = add nuw nsw i32 %10, %12
  ret i32 %13
}

attributes #0 = { noinline nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { nomerge nounwind }
attributes #6 = { nounwind }
attributes #7 = { noduplicate nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{i64 2147671853}
!7 = !{!8, !8, i64 0}
!8 = !{!"_Bool", !9, i64 0}
!9 = !{!"omnipotent char", !10, i64 0}
!10 = !{!"Simple C/C++ TBAA"}
!11 = !{i8 0, i8 2}
!12 = !{}
!13 = !{!14, !14, i64 0}
!14 = !{!"short", !9, i64 0}
!15 = distinct !{!15, !16, !17}
!16 = !{!"llvm.loop.mustprogress"}
!17 = !{!"llvm.loop.unroll.disable"}
!18 = !{i64 2147672932}
!19 = distinct !{!19, !16, !17}
!20 = distinct !{!20, !16, !17}
