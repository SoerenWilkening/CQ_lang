; ModuleID = 'tests/eff-invert/probes/region_lut_form.c'
source_filename = "tests/eff-invert/probes/region_lut_form.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@TH = internal unnamed_addr constant [8 x double] [double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x3FF0C152382D7365, double 0x3FF0C152382D7365, double 0x3FF0C152382D7365], align 16
@WS = internal unnamed_addr constant [1 x [8 x i8]] [[8 x i8] c"\00\05\10\15\10\15 %"], align 1
@WT = internal unnamed_addr constant [8 x i8] c"\05\10\10\13\13\1E\14\1E", align 1

; Function Attrs: nounwind ssp uwtable
define i32 @rlf_form() local_unnamed_addr #0 {
  %1 = alloca [8 x i8], align 8
  call void @llvm.lifetime.start.p0(i64 8, ptr nonnull %1) #4
  store i64 0, ptr %1, align 8
  %2 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %3 = getelementptr inbounds i8, ptr %1, i64 1
  %4 = getelementptr inbounds i8, ptr %1, i64 2
  %5 = load i8, ptr %3, align 1, !tbaa !6
  %6 = load i8, ptr %4, align 2, !tbaa !6
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #5
  %8 = zext i1 %7 to i8
  %9 = trunc nuw i8 %5 to i1
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %9, double noundef 0x4000C152382D7365) #5
  %11 = zext i1 %10 to i8
  %12 = trunc nuw i8 %6 to i1
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %12, double noundef 0x4000C152382D7365) #5
  %14 = zext i1 %13 to i8
  %15 = select i1 %10, i8 2, i8 0
  %16 = select i1 %13, i8 4, i8 0
  %17 = or disjoint i8 %15, %8
  %18 = or disjoint i8 %17, %16
  %19 = zext nneg i8 %18 to i64
  %20 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %19
  %21 = load i8, ptr %20, align 1, !tbaa !10
  %22 = sub i8 %2, %21
  %23 = or disjoint i8 %15, %8
  store i8 %11, ptr %3, align 1, !tbaa !6
  store i8 %14, ptr %4, align 2, !tbaa !6
  store i8 %8, ptr %1, align 8, !tbaa !6
  br label %50

24:                                               ; preds = %63
  %25 = or disjoint i8 %23, %16
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !12
  %26 = load i8, ptr %1, align 8, !tbaa !6
  %27 = getelementptr inbounds i8, ptr %1, i64 1
  %28 = getelementptr inbounds i8, ptr %1, i64 2
  %29 = load i8, ptr %27, align 1, !tbaa !6
  %30 = load i8, ptr %28, align 2, !tbaa !6
  %31 = trunc nuw i8 %26 to i1
  %32 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %31, double noundef 0x4000C152382D7365) #5
  %33 = zext i1 %32 to i8
  %34 = trunc nuw i8 %29 to i1
  %35 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %34, double noundef 0x4000C152382D7365) #5
  %36 = zext i1 %35 to i8
  %37 = trunc nuw i8 %30 to i1
  %38 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %37, double noundef 0x4000C152382D7365) #5
  %39 = zext i1 %38 to i8
  %40 = select i1 %35, i8 2, i8 0
  %41 = select i1 %38, i8 4, i8 0
  %42 = or disjoint i8 %40, %33
  %43 = xor i8 %25, %42
  %44 = xor i8 %43, %18
  %45 = xor i8 %44, %41
  %46 = zext nneg i8 %45 to i64
  %47 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %46
  %48 = load i8, ptr %47, align 1, !tbaa !10
  %49 = sub i8 %65, %48
  store i8 %36, ptr %27, align 1, !tbaa !6
  store i8 %39, ptr %28, align 2, !tbaa !6
  store i8 %33, ptr %1, align 8, !tbaa !6
  br label %69

50:                                               ; preds = %0, %63
  %51 = phi i64 [ 3, %0 ], [ %66, %63 ]
  %52 = phi i8 [ %22, %0 ], [ %65, %63 ]
  %53 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %51
  %54 = load i8, ptr %53, align 1, !tbaa !6, !range !13, !noundef !14
  %55 = trunc nuw i8 %54 to i1
  %56 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %51
  %57 = load double, ptr %56, align 8, !tbaa !15
  %58 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %55, double noundef %57) #5
  %59 = zext i1 %58 to i8
  store i8 %59, ptr %53, align 1, !tbaa !6
  br i1 %58, label %60, label %63

60:                                               ; preds = %50
  %61 = getelementptr inbounds [8 x i8], ptr @WT, i64 0, i64 %51
  %62 = load i8, ptr %61, align 1, !tbaa !10
  br label %63

63:                                               ; preds = %50, %60
  %64 = phi i8 [ %62, %60 ], [ 0, %50 ]
  %65 = sub i8 %52, %64
  %66 = add nuw nsw i64 %51, 1
  %67 = icmp eq i64 %66, 5
  br i1 %67, label %24, label %50, !llvm.loop !17

68:                                               ; preds = %82
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !20
  tail call void @__cq_invert_end() #6
  br label %97

69:                                               ; preds = %24, %82
  %70 = phi i64 [ 3, %24 ], [ %85, %82 ]
  %71 = phi i8 [ %49, %24 ], [ %84, %82 ]
  %72 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %70
  %73 = load i8, ptr %72, align 1, !tbaa !6, !range !13, !noundef !14
  %74 = trunc nuw i8 %73 to i1
  %75 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %70
  %76 = load double, ptr %75, align 8, !tbaa !15
  %77 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %74, double noundef %76) #5
  %78 = zext i1 %77 to i8
  store i8 %78, ptr %72, align 1, !tbaa !6
  br i1 %77, label %79, label %82

79:                                               ; preds = %69
  %80 = getelementptr inbounds [8 x i8], ptr @WT, i64 0, i64 %70
  %81 = load i8, ptr %80, align 1, !tbaa !10
  br label %82

82:                                               ; preds = %69, %79
  %83 = phi i8 [ %81, %79 ], [ 0, %69 ]
  %84 = sub i8 %71, %83
  %85 = add nuw nsw i64 %70, 1
  %86 = icmp eq i64 %85, 5
  br i1 %86, label %68, label %69, !llvm.loop !21

87:                                               ; preds = %97
  %88 = or disjoint i8 %40, %33
  %89 = or disjoint i8 %88, %41
  %90 = xor i8 %89, %45
  %91 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %84) #4
  %92 = zext i8 %91 to i32
  %93 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %90) #4
  %94 = zext i8 %93 to i32
  %95 = add nuw nsw i32 %105, %92
  %96 = add nuw nsw i32 %95, %94
  call void @llvm.lifetime.end.p0(i64 8, ptr nonnull %1) #4
  ret i32 %96

97:                                               ; preds = %68, %97
  %98 = phi i64 [ 0, %68 ], [ %106, %97 ]
  %99 = phi i32 [ 0, %68 ], [ %105, %97 ]
  %100 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %98
  %101 = load i8, ptr %100, align 1, !tbaa !6, !range !13, !noundef !14
  %102 = trunc nuw i8 %101 to i1
  %103 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %102) #4
  %104 = zext i1 %103 to i32
  %105 = add nuw nsw i32 %99, %104
  %106 = add nuw nsw i64 %98, 1
  %107 = icmp eq i64 %106, 8
  br i1 %107, label %87, label %97, !llvm.loop !22
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i8 @cq_theta_reg(i8 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

declare zeroext i8 @cq_measure_reg(i8 noundef zeroext) local_unnamed_addr #2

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
!6 = !{!7, !7, i64 0}
!7 = !{!"_Bool", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{!11, !11, i64 0}
!11 = !{!"_BitInt(8)", !8, i64 0}
!12 = !{i64 2147516423}
!13 = !{i8 0, i8 2}
!14 = !{}
!15 = !{!16, !16, i64 0}
!16 = !{!"double", !8, i64 0}
!17 = distinct !{!17, !18, !19}
!18 = !{!"llvm.loop.mustprogress"}
!19 = !{!"llvm.loop.unroll.disable"}
!20 = !{i64 2147521024}
!21 = distinct !{!21, !18, !19}
!22 = distinct !{!22, !18, !19}
