; ModuleID = 'tests/eff-invert/probes/region_template_register.c'
source_filename = "tests/eff-invert/probes/region_template_register.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@TH = internal unnamed_addr constant [8 x double] [double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x3FF0C152382D7365, double 0x3FF0C152382D7365, double 0x3FF0C152382D7365], align 16
@WS = internal unnamed_addr constant [1 x [8 x i8]] [[8 x i8] c"\00\05\10\15\10\15 %"], align 1
@PS = internal unnamed_addr constant [1 x [8 x i8]] [[8 x i8] c"\00\12\1B-\14&/A"], align 1
@WT = internal unnamed_addr constant [8 x i8] c"\05\10\10\13\13\1E\14\1E", align 1
@PR = internal unnamed_addr constant [8 x i8] c"\12\1B\14\15\08\0C\03\01", align 1

; Function Attrs: nounwind ssp uwtable
define i32 @rtr_xor() local_unnamed_addr #0 {
  %1 = alloca [8 x i8], align 8
  call void @llvm.lifetime.start.p0(i64 8, ptr nonnull %1) #4
  store i64 0, ptr %1, align 8
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %3 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %4 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %5 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %6 = getelementptr inbounds i8, ptr %1, i64 1
  %7 = getelementptr inbounds i8, ptr %1, i64 2
  %8 = load i8, ptr %6, align 1, !tbaa !6
  %9 = load i8, ptr %7, align 2, !tbaa !6
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #5
  %11 = zext i1 %10 to i8
  %12 = trunc nuw i8 %8 to i1
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %12, double noundef 0x4000C152382D7365) #5
  %14 = zext i1 %13 to i8
  %15 = trunc nuw i8 %9 to i1
  %16 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %15, double noundef 0x4000C152382D7365) #5
  %17 = zext i1 %16 to i8
  %18 = select i1 %13, i8 2, i8 0
  %19 = select i1 %16, i8 4, i8 0
  %20 = or disjoint i8 %18, %11
  %21 = or disjoint i8 %20, %19
  %22 = zext nneg i8 %21 to i64
  %23 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %22
  %24 = load i8, ptr %23, align 1, !tbaa !10
  %25 = getelementptr inbounds [8 x i8], ptr @PS, i64 0, i64 %22
  %26 = load i8, ptr %25, align 1, !tbaa !10
  %27 = or disjoint i8 %18, %11
  %28 = or disjoint i8 %27, %19
  store i8 %14, ptr %6, align 1, !tbaa !6
  store i8 %17, ptr %7, align 2, !tbaa !6
  store i8 %11, ptr %1, align 8, !tbaa !6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !12
  %29 = getelementptr inbounds i8, ptr %1, i64 1
  %30 = getelementptr inbounds i8, ptr %1, i64 2
  %31 = load i8, ptr %29, align 1, !tbaa !6
  %32 = load i8, ptr %30, align 2, !tbaa !6
  %33 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %10, double noundef 0x4000C152382D7365) #5
  %34 = zext i1 %33 to i8
  %35 = trunc nuw i8 %31 to i1
  %36 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %35, double noundef 0x4000C152382D7365) #5
  %37 = zext i1 %36 to i8
  %38 = trunc nuw i8 %32 to i1
  %39 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %38, double noundef 0x4000C152382D7365) #5
  %40 = zext i1 %39 to i8
  %41 = select i1 %36, i8 2, i8 0
  %42 = select i1 %39, i8 4, i8 0
  %43 = or disjoint i8 %41, %34
  %44 = xor i8 %28, %43
  %45 = xor i8 %44, %21
  %46 = xor i8 %45, %42
  %47 = zext nneg i8 %46 to i64
  %48 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %47
  %49 = load i8, ptr %48, align 1, !tbaa !10
  %50 = getelementptr inbounds [8 x i8], ptr @PS, i64 0, i64 %47
  %51 = load i8, ptr %50, align 1, !tbaa !10
  store i8 %37, ptr %29, align 1, !tbaa !6
  store i8 %40, ptr %30, align 2, !tbaa !6
  store i8 %34, ptr %1, align 8, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !13
  tail call void @__cq_invert_end() #6
  br label %77

52:                                               ; preds = %77
  %53 = or disjoint i8 %41, %34
  %54 = or disjoint i8 %53, %42
  %55 = xor i8 %54, %46
  %56 = add i8 %26, %4
  %57 = add i8 %51, %56
  %58 = xor i8 %3, 47
  %59 = add i8 %24, %49
  %60 = sub i8 %58, %59
  %61 = xor i1 %2, true
  %62 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %61) #4
  %63 = zext i1 %62 to i32
  %64 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %60) #4
  %65 = zext i8 %64 to i32
  %66 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %57) #4
  %67 = zext i8 %66 to i32
  %68 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %5) #4
  %69 = zext i8 %68 to i32
  %70 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %55) #4
  %71 = zext i8 %70 to i32
  %72 = add nuw nsw i32 %85, %63
  %73 = add nuw nsw i32 %72, %65
  %74 = add nuw nsw i32 %73, %67
  %75 = add nuw nsw i32 %74, %69
  %76 = add nuw nsw i32 %75, %71
  call void @llvm.lifetime.end.p0(i64 8, ptr nonnull %1) #4
  ret i32 %76

77:                                               ; preds = %0, %77
  %78 = phi i64 [ 0, %0 ], [ %86, %77 ]
  %79 = phi i32 [ 0, %0 ], [ %85, %77 ]
  %80 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %78
  %81 = load i8, ptr %80, align 1, !tbaa !6, !range !14, !noundef !15
  %82 = trunc nuw i8 %81 to i1
  %83 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %82) #4
  %84 = zext i1 %83 to i32
  %85 = add nuw nsw i32 %79, %84
  %86 = add nuw nsw i64 %78, 1
  %87 = icmp eq i64 %86, 8
  br i1 %87, label %52, label %77, !llvm.loop !16
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i8 @cq_theta_reg(i8 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

declare zeroext i8 @cq_measure_reg(i8 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define i32 @rlc_lut() local_unnamed_addr #0 {
  %1 = alloca [8 x i8], align 8
  call void @llvm.lifetime.start.p0(i64 8, ptr nonnull %1) #4
  store i64 0, ptr %1, align 8
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %3 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %4 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %5 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %6 = xor i8 %3, 47
  %7 = getelementptr inbounds i8, ptr %1, i64 1
  %8 = getelementptr inbounds i8, ptr %1, i64 2
  %9 = load i8, ptr %7, align 1, !tbaa !6
  %10 = load i8, ptr %8, align 2, !tbaa !6
  %11 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #5
  %12 = zext i1 %11 to i8
  %13 = trunc nuw i8 %9 to i1
  %14 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %13, double noundef 0x4000C152382D7365) #5
  %15 = zext i1 %14 to i8
  %16 = trunc nuw i8 %10 to i1
  %17 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %16, double noundef 0x4000C152382D7365) #5
  %18 = zext i1 %17 to i8
  %19 = select i1 %14, i8 2, i8 0
  %20 = select i1 %17, i8 4, i8 0
  %21 = or disjoint i8 %19, %12
  %22 = or disjoint i8 %21, %20
  %23 = zext nneg i8 %22 to i64
  %24 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %23
  %25 = load i8, ptr %24, align 1, !tbaa !10
  %26 = sub i8 %6, %25
  %27 = getelementptr inbounds [8 x i8], ptr @PS, i64 0, i64 %23
  %28 = load i8, ptr %27, align 1, !tbaa !10
  %29 = add i8 %28, %4
  %30 = or disjoint i8 %19, %12
  store i8 %15, ptr %7, align 1, !tbaa !6
  store i8 %18, ptr %8, align 2, !tbaa !6
  store i8 %12, ptr %1, align 8, !tbaa !6
  br label %60

31:                                               ; preds = %80
  %32 = or disjoint i8 %30, %20
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !19
  %33 = load i8, ptr %1, align 8, !tbaa !6
  %34 = getelementptr inbounds i8, ptr %1, i64 1
  %35 = getelementptr inbounds i8, ptr %1, i64 2
  %36 = load i8, ptr %34, align 1, !tbaa !6
  %37 = load i8, ptr %35, align 2, !tbaa !6
  %38 = trunc nuw i8 %33 to i1
  %39 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %38, double noundef 0x4000C152382D7365) #5
  %40 = zext i1 %39 to i8
  %41 = trunc nuw i8 %36 to i1
  %42 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %41, double noundef 0x4000C152382D7365) #5
  %43 = zext i1 %42 to i8
  %44 = trunc nuw i8 %37 to i1
  %45 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %44, double noundef 0x4000C152382D7365) #5
  %46 = zext i1 %45 to i8
  %47 = select i1 %42, i8 2, i8 0
  %48 = select i1 %45, i8 4, i8 0
  %49 = or disjoint i8 %47, %40
  %50 = xor i8 %32, %49
  %51 = xor i8 %50, %22
  %52 = xor i8 %51, %48
  %53 = zext nneg i8 %52 to i64
  %54 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %53
  %55 = load i8, ptr %54, align 1, !tbaa !10
  %56 = sub i8 %76, %55
  %57 = getelementptr inbounds [8 x i8], ptr @PS, i64 0, i64 %53
  %58 = load i8, ptr %57, align 1, !tbaa !10
  %59 = add i8 %58, %82
  store i8 %43, ptr %34, align 1, !tbaa !6
  store i8 %46, ptr %35, align 2, !tbaa !6
  store i8 %40, ptr %1, align 8, !tbaa !6
  br label %86

60:                                               ; preds = %0, %80
  %61 = phi i64 [ 3, %0 ], [ %83, %80 ]
  %62 = phi i8 [ %29, %0 ], [ %82, %80 ]
  %63 = phi i8 [ %26, %0 ], [ %76, %80 ]
  %64 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %61
  %65 = load i8, ptr %64, align 1, !tbaa !6, !range !14, !noundef !15
  %66 = trunc nuw i8 %65 to i1
  %67 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %61
  %68 = load double, ptr %67, align 8, !tbaa !20
  %69 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %66, double noundef %68) #5
  %70 = zext i1 %69 to i8
  store i8 %70, ptr %64, align 1, !tbaa !6
  br i1 %69, label %71, label %74

71:                                               ; preds = %60
  %72 = getelementptr inbounds [8 x i8], ptr @WT, i64 0, i64 %61
  %73 = load i8, ptr %72, align 1, !tbaa !10
  br label %74

74:                                               ; preds = %60, %71
  %75 = phi i8 [ %73, %71 ], [ 0, %60 ]
  %76 = sub i8 %63, %75
  br i1 %69, label %77, label %80

77:                                               ; preds = %74
  %78 = getelementptr inbounds [8 x i8], ptr @PR, i64 0, i64 %61
  %79 = load i8, ptr %78, align 1, !tbaa !10
  br label %80

80:                                               ; preds = %74, %77
  %81 = phi i8 [ %79, %77 ], [ 0, %74 ]
  %82 = add i8 %81, %62
  %83 = add nuw nsw i64 %61, 1
  %84 = icmp eq i64 %83, 5
  br i1 %84, label %31, label %60, !llvm.loop !22

85:                                               ; preds = %106
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !23
  tail call void @__cq_invert_end() #6
  br label %131

86:                                               ; preds = %31, %106
  %87 = phi i64 [ 3, %31 ], [ %109, %106 ]
  %88 = phi i8 [ %59, %31 ], [ %108, %106 ]
  %89 = phi i8 [ %56, %31 ], [ %102, %106 ]
  %90 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %87
  %91 = load i8, ptr %90, align 1, !tbaa !6, !range !14, !noundef !15
  %92 = trunc nuw i8 %91 to i1
  %93 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %87
  %94 = load double, ptr %93, align 8, !tbaa !20
  %95 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %92, double noundef %94) #5
  %96 = zext i1 %95 to i8
  store i8 %96, ptr %90, align 1, !tbaa !6
  br i1 %95, label %97, label %100

97:                                               ; preds = %86
  %98 = getelementptr inbounds [8 x i8], ptr @WT, i64 0, i64 %87
  %99 = load i8, ptr %98, align 1, !tbaa !10
  br label %100

100:                                              ; preds = %86, %97
  %101 = phi i8 [ %99, %97 ], [ 0, %86 ]
  %102 = sub i8 %89, %101
  br i1 %95, label %103, label %106

103:                                              ; preds = %100
  %104 = getelementptr inbounds [8 x i8], ptr @PR, i64 0, i64 %87
  %105 = load i8, ptr %104, align 1, !tbaa !10
  br label %106

106:                                              ; preds = %100, %103
  %107 = phi i8 [ %105, %103 ], [ 0, %100 ]
  %108 = add i8 %107, %88
  %109 = add nuw nsw i64 %87, 1
  %110 = icmp eq i64 %109, 5
  br i1 %110, label %85, label %86, !llvm.loop !24

111:                                              ; preds = %131
  %112 = or disjoint i8 %47, %40
  %113 = or disjoint i8 %112, %48
  %114 = xor i8 %113, %52
  %115 = xor i1 %2, true
  %116 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %115) #4
  %117 = zext i1 %116 to i32
  %118 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %102) #4
  %119 = zext i8 %118 to i32
  %120 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %108) #4
  %121 = zext i8 %120 to i32
  %122 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %5) #4
  %123 = zext i8 %122 to i32
  %124 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %114) #4
  %125 = zext i8 %124 to i32
  %126 = add nuw nsw i32 %139, %117
  %127 = add nuw nsw i32 %126, %119
  %128 = add nuw nsw i32 %127, %121
  %129 = add nuw nsw i32 %128, %123
  %130 = add nuw nsw i32 %129, %125
  call void @llvm.lifetime.end.p0(i64 8, ptr nonnull %1) #4
  ret i32 %130

131:                                              ; preds = %85, %131
  %132 = phi i64 [ 0, %85 ], [ %140, %131 ]
  %133 = phi i32 [ 0, %85 ], [ %139, %131 ]
  %134 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %132
  %135 = load i8, ptr %134, align 1, !tbaa !6, !range !14, !noundef !15
  %136 = trunc nuw i8 %135 to i1
  %137 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %136) #4
  %138 = zext i1 %137 to i32
  %139 = add nuw nsw i32 %133, %138
  %140 = add nuw nsw i64 %132, 1
  %141 = icmp eq i64 %140, 8
  br i1 %141, label %111, label %131, !llvm.loop !25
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
!6 = !{!7, !7, i64 0}
!7 = !{!"_Bool", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{!11, !11, i64 0}
!11 = !{!"_BitInt(8)", !8, i64 0}
!12 = !{i64 2148334784}
!13 = !{i64 2148339608}
!14 = !{i8 0, i8 2}
!15 = !{}
!16 = distinct !{!16, !17, !18}
!17 = !{!"llvm.loop.mustprogress"}
!18 = !{!"llvm.loop.unroll.disable"}
!19 = !{i64 2148347036}
!20 = !{!21, !21, i64 0}
!21 = !{!"double", !8, i64 0}
!22 = distinct !{!22, !17, !18}
!23 = !{i64 2148351860}
!24 = distinct !{!24, !17, !18}
!25 = distinct !{!25, !17, !18}
