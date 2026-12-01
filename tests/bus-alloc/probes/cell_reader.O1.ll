; ModuleID = 'cell_reader.c'
source_filename = "cell_reader.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@T = internal unnamed_addr constant [8 x i8] c"\00\05\10\15\10\15 %", align 1

; Function Attrs: nounwind ssp uwtable
define zeroext i8 @cr_reader() local_unnamed_addr #0 {
  %1 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %1) #3
  store i32 0, ptr %1, align 4
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #4
  %3 = zext i1 %2 to i8
  store i8 %3, ptr %1, align 4, !tbaa !6
  %4 = getelementptr inbounds i8, ptr %1, i64 1
  %5 = load i8, ptr %4, align 1, !tbaa !6, !range !10, !noundef !11
  %6 = trunc nuw i8 %5 to i1
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %6, double noundef 0x4000C152382D7365) #4
  %8 = zext i1 %7 to i8
  store i8 %8, ptr %4, align 1, !tbaa !6
  %9 = getelementptr inbounds i8, ptr %1, i64 2
  %10 = load i8, ptr %9, align 2, !tbaa !6, !range !10, !noundef !11
  %11 = trunc nuw i8 %10 to i1
  %12 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %11, double noundef 0x4000C152382D7365) #4
  %13 = zext i1 %12 to i8
  store i8 %13, ptr %9, align 2, !tbaa !6
  %14 = select i1 %7, i8 2, i8 0
  %15 = select i1 %12, i8 4, i8 0
  %16 = or disjoint i8 %14, %15
  %17 = or disjoint i8 %16, %3
  %18 = zext nneg i8 %17 to i64
  %19 = getelementptr inbounds [8 x i8], ptr @T, i64 0, i64 %18
  %20 = load i8, ptr %19, align 1, !tbaa !12
  %21 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef 0x4000C152382D7365) #4
  %22 = zext i1 %21 to i8
  store i8 %22, ptr %1, align 4, !tbaa !6
  %23 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 0x4000C152382D7365) #4
  %24 = zext i1 %23 to i8
  store i8 %24, ptr %4, align 1, !tbaa !6
  %25 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %12, double noundef 0x4000C152382D7365) #4
  %26 = zext i1 %25 to i8
  store i8 %26, ptr %9, align 2, !tbaa !6
  %27 = select i1 %23, i32 2, i32 0
  %28 = select i1 %25, i32 4, i32 0
  %29 = or disjoint i32 %28, %27
  %30 = trunc nuw nsw i32 %29 to i8
  %31 = or disjoint i8 %30, %22
  %32 = zext nneg i8 %31 to i64
  %33 = getelementptr inbounds [8 x i8], ptr @T, i64 0, i64 %32
  %34 = load i8, ptr %33, align 1, !tbaa !12
  %35 = add i8 %20, %34
  %36 = or disjoint i32 %28, %27
  %37 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %21, double noundef 0x4000C152382D7365) #4
  %38 = zext i1 %37 to i8
  store i8 %38, ptr %1, align 4, !tbaa !6
  %39 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %23, double noundef 0x4000C152382D7365) #4
  %40 = zext i1 %39 to i8
  store i8 %40, ptr %4, align 1, !tbaa !6
  %41 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %25, double noundef 0x4000C152382D7365) #4
  %42 = zext i1 %41 to i8
  store i8 %42, ptr %9, align 2, !tbaa !6
  %43 = select i1 %39, i32 2, i32 0
  %44 = select i1 %41, i32 4, i32 0
  %45 = xor i32 %29, %36
  %46 = xor i32 %45, %43
  %47 = xor i32 %46, %44
  %48 = trunc nuw nsw i32 %47 to i8
  %49 = xor i8 %48, %38
  %50 = zext nneg i8 %49 to i64
  %51 = getelementptr inbounds [8 x i8], ptr @T, i64 0, i64 %50
  %52 = load i8, ptr %51, align 1, !tbaa !12
  %53 = add i8 %35, %52
  %54 = sub i8 0, %53
  br label %62

55:                                               ; preds = %62
  %56 = or disjoint i32 %44, %43
  %57 = xor i32 %47, %56
  %58 = trunc nuw nsw i32 %57 to i8
  %59 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %70) #3
  %60 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %58) #3
  %61 = add i8 %60, %59
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %1) #3
  ret i8 %61

62:                                               ; preds = %0, %62
  %63 = phi i64 [ 0, %0 ], [ %71, %62 ]
  %64 = phi i8 [ %54, %0 ], [ %70, %62 ]
  %65 = getelementptr inbounds [4 x i8], ptr %1, i64 0, i64 %63
  %66 = load i8, ptr %65, align 1, !tbaa !6, !range !10, !noundef !11
  %67 = trunc nuw i8 %66 to i1
  %68 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %67) #3
  %69 = zext i1 %68 to i8
  %70 = add i8 %64, %69
  %71 = add nuw nsw i64 %63, 1
  %72 = icmp eq i64 %71, 4
  br i1 %72, label %55, label %62, !llvm.loop !13
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #2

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
!12 = !{!8, !8, i64 0}
!13 = distinct !{!13, !14, !15}
!14 = !{!"llvm.loop.mustprogress"}
!15 = !{!"llvm.loop.unroll.disable"}
