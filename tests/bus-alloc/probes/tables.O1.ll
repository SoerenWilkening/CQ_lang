; ModuleID = 'tables.c'
source_filename = "tables.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@W = internal unnamed_addr constant [8 x i8] c"\00\05\10\15\10\15 %", align 1
@P = internal unnamed_addr constant [8 x i8] c"\00\12\1B-\14&/A", align 1
@WS = internal unnamed_addr constant [3 x [8 x i16]] [[8 x i16] [i16 0, i16 5, i16 16, i16 21, i16 16, i16 21, i16 32, i16 37], [8 x i16] [i16 0, i16 3, i16 9, i16 12, i16 7, i16 10, i16 16, i16 19], [8 x i16] [i16 0, i16 1, i16 2, i16 3, i16 4, i16 5, i16 6, i16 7]], align 16
@PS = internal unnamed_addr constant [3 x [8 x i16]] [[8 x i16] [i16 0, i16 18, i16 27, i16 45, i16 20, i16 38, i16 47, i16 65], [8 x i16] [i16 0, i16 2, i16 4, i16 6, i16 8, i16 10, i16 12, i16 14], [8 x i16] [i16 0, i16 9, i16 9, i16 18, i16 1, i16 10, i16 10, i16 19]], align 16
@D1 = internal unnamed_addr constant [6 x i8] c"\05\10\10\13\1E\14", align 1
@D0 = internal unnamed_addr constant [6 x i8] c"\00\00\03\09\0A\F6", align 1

; Function Attrs: nounwind ssp uwtable
define zeroext i8 @tb_one() local_unnamed_addr #0 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #6
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 2.000000e+00) #6
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.500000e+00) #6
  %4 = zext i1 %1 to i64
  %5 = select i1 %2, i64 2, i64 0
  %6 = or disjoint i64 %5, %4
  %7 = select i1 %3, i64 4, i64 0
  %8 = or disjoint i64 %6, %7
  %9 = getelementptr inbounds [8 x i8], ptr @W, i64 0, i64 %8
  %10 = load i8, ptr %9, align 1, !tbaa !6
  %11 = sub i8 100, %10
  %12 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #7
  %13 = zext i1 %12 to i8
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #7
  %15 = zext i1 %14 to i8
  %16 = add nuw nsw i8 %15, %13
  %17 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %3) #7
  %18 = zext i1 %17 to i8
  %19 = add nuw nsw i8 %16, %18
  %20 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %11) #7
  %21 = add i8 %19, %20
  ret i8 %21
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #2

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #3

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: nounwind ssp uwtable
define zeroext i8 @tb_two() local_unnamed_addr #0 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #6
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 2.000000e+00) #6
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.500000e+00) #6
  %4 = zext i1 %1 to i64
  %5 = select i1 %2, i64 2, i64 0
  %6 = or disjoint i64 %5, %4
  %7 = select i1 %3, i64 4, i64 0
  %8 = or disjoint i64 %6, %7
  %9 = getelementptr inbounds [8 x i8], ptr @W, i64 0, i64 %8
  %10 = load i8, ptr %9, align 1, !tbaa !6
  %11 = sub i8 100, %10
  %12 = getelementptr inbounds [8 x i8], ptr @P, i64 0, i64 %8
  %13 = load i8, ptr %12, align 1, !tbaa !6
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #7
  %15 = zext i1 %14 to i8
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #7
  %17 = zext i1 %16 to i8
  %18 = add nuw nsw i8 %17, %15
  %19 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %3) #7
  %20 = zext i1 %19 to i8
  %21 = add nuw nsw i8 %18, %20
  %22 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %11) #7
  %23 = add i8 %21, %22
  %24 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %13) #7
  %25 = add i8 %23, %24
  ret i8 %25
}

; Function Attrs: nounwind ssp uwtable
define zeroext i16 @tb_loop() local_unnamed_addr #0 {
  %1 = alloca [9 x i8], align 1
  call void @llvm.lifetime.start.p0(i64 9, ptr nonnull %1) #7
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(9) %1, i8 0, i64 9, i1 false)
  br label %2

2:                                                ; preds = %0, %2
  %3 = phi i64 [ 0, %0 ], [ %39, %2 ]
  %4 = phi i16 [ 0, %0 ], [ %38, %2 ]
  %5 = phi i16 [ 0, %0 ], [ %37, %2 ]
  %6 = phi i16 [ 100, %0 ], [ %34, %2 ]
  %7 = mul nuw nsw i64 %3, 3
  %8 = getelementptr inbounds [9 x i8], ptr %1, i64 0, i64 %7
  %9 = load i8, ptr %8, align 1, !tbaa !9, !range !11, !noundef !12
  %10 = trunc nuw i8 %9 to i1
  %11 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %10, double noundef 1.000000e+00) #6
  %12 = zext i1 %11 to i8
  store i8 %12, ptr %8, align 1, !tbaa !9
  %13 = add nuw nsw i64 %7, 1
  %14 = getelementptr inbounds [9 x i8], ptr %1, i64 0, i64 %13
  %15 = load i8, ptr %14, align 1, !tbaa !9, !range !11, !noundef !12
  %16 = trunc nuw i8 %15 to i1
  %17 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %16, double noundef 2.000000e+00) #6
  %18 = zext i1 %17 to i8
  store i8 %18, ptr %14, align 1, !tbaa !9
  %19 = add nuw nsw i64 %7, 2
  %20 = getelementptr inbounds [9 x i8], ptr %1, i64 0, i64 %19
  %21 = load i8, ptr %20, align 1, !tbaa !9, !range !11, !noundef !12
  %22 = trunc nuw i8 %21 to i1
  %23 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %22, double noundef 1.500000e+00) #6
  %24 = zext i1 %23 to i8
  store i8 %24, ptr %20, align 1, !tbaa !9
  %25 = zext i1 %11 to i16
  %26 = select i1 %17, i16 2, i16 0
  %27 = or disjoint i16 %26, %25
  %28 = select i1 %23, i16 4, i16 0
  %29 = or disjoint i16 %28, %27
  %30 = xor i16 %29, %4
  %31 = zext nneg i16 %30 to i64
  %32 = getelementptr inbounds [3 x [8 x i16]], ptr @WS, i64 0, i64 %3, i64 %31
  %33 = load i16, ptr %32, align 2, !tbaa !13
  %34 = sub i16 %6, %33
  %35 = getelementptr inbounds [3 x [8 x i16]], ptr @PS, i64 0, i64 %3, i64 %31
  %36 = load i16, ptr %35, align 2, !tbaa !13
  %37 = add i16 %36, %5
  %38 = xor i16 %30, %27
  %39 = add nuw nsw i64 %3, 1
  %40 = icmp eq i64 %39, 3
  br i1 %40, label %49, label %2, !llvm.loop !15

41:                                               ; preds = %49
  %42 = tail call zeroext i16 @cq_measure_ui16(i16 noundef zeroext %34) #7
  %43 = tail call zeroext i16 @cq_measure_ui16(i16 noundef zeroext %37) #7
  %44 = tail call zeroext i16 @cq_measure_ui16(i16 noundef zeroext %38) #7
  %45 = trunc i32 %57 to i16
  %46 = add i16 %42, %45
  %47 = add i16 %46, %43
  %48 = add i16 %47, %44
  call void @llvm.lifetime.end.p0(i64 9, ptr nonnull %1) #7
  ret i16 %48

49:                                               ; preds = %2, %49
  %50 = phi i64 [ %58, %49 ], [ 0, %2 ]
  %51 = phi i32 [ %57, %49 ], [ 0, %2 ]
  %52 = getelementptr inbounds [9 x i8], ptr %1, i64 0, i64 %50
  %53 = load i8, ptr %52, align 1, !tbaa !9, !range !11, !noundef !12
  %54 = trunc nuw i8 %53 to i1
  %55 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %54) #7
  %56 = zext i1 %55 to i32
  %57 = add nuw nsw i32 %51, %56
  %58 = add nuw nsw i64 %50, 1
  %59 = icmp eq i64 %58, 9
  br i1 %59, label %41, label %49, !llvm.loop !18
}

declare zeroext i16 @cq_measure_ui16(i16 noundef zeroext) local_unnamed_addr #3

; Function Attrs: nounwind ssp uwtable
define zeroext i8 @tb_inv() local_unnamed_addr #0 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #6
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #6
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #6
  tail call void @__cq_invert_begin() #8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !19
  %4 = zext i1 %1 to i32
  %5 = select i1 %2, i32 2, i32 0
  %6 = or disjoint i32 %5, %4
  %7 = select i1 %3, i32 4, i32 0
  %8 = or disjoint i32 %6, %7
  %9 = zext nneg i32 %8 to i64
  %10 = getelementptr inbounds [8 x i8], ptr @W, i64 0, i64 %9
  %11 = load i8, ptr %10, align 1, !tbaa !6
  %12 = getelementptr inbounds [8 x i8], ptr @P, i64 0, i64 %9
  %13 = load i8, ptr %12, align 1, !tbaa !6
  %14 = sub i8 %13, %11
  %15 = or disjoint i32 %5, %4
  %16 = or disjoint i32 %15, %7
  %17 = xor i32 %16, %8
  %18 = trunc nuw nsw i32 %17 to i8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !20
  tail call void @__cq_invert_end() #8
  %19 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #7
  %20 = zext i1 %19 to i8
  %21 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #7
  %22 = zext i1 %21 to i8
  %23 = add nuw nsw i8 %22, %20
  %24 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %3) #7
  %25 = zext i1 %24 to i8
  %26 = add nuw nsw i8 %23, %25
  %27 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %14) #7
  %28 = add i8 %26, %27
  %29 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %18) #7
  %30 = add i8 %28, %29
  ret i8 %30
}

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #4

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #4

; Function Attrs: nounwind ssp uwtable
define zeroext i8 @tb_sel() local_unnamed_addr #0 {
  %1 = alloca [6 x i8], align 1
  call void @llvm.lifetime.start.p0(i64 6, ptr nonnull %1) #7
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(6) %1, i8 0, i64 6, i1 false)
  br label %2

2:                                                ; preds = %0, %2
  %3 = phi i64 [ 0, %0 ], [ %17, %2 ]
  %4 = phi i8 [ -56, %0 ], [ %16, %2 ]
  %5 = getelementptr inbounds [6 x i8], ptr %1, i64 0, i64 %3
  %6 = load i8, ptr %5, align 1, !tbaa !9, !range !11, !noundef !12
  %7 = trunc nuw i8 %6 to i1
  %8 = trunc nuw nsw i64 %3 to i32
  %9 = uitofp nneg i32 %8 to double
  %10 = tail call double @llvm.fmuladd.f64(double %9, double 1.000000e-01, double 1.000000e+00)
  %11 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef %10) #6
  %12 = zext i1 %11 to i8
  store i8 %12, ptr %5, align 1, !tbaa !9
  %13 = select i1 %11, ptr @D1, ptr @D0
  %14 = getelementptr inbounds [6 x i8], ptr %13, i64 0, i64 %3
  %15 = load i8, ptr %14, align 1, !tbaa !6
  %16 = sub i8 %4, %15
  %17 = add nuw nsw i64 %3, 1
  %18 = icmp eq i64 %17, 6
  br i1 %18, label %23, label %2, !llvm.loop !21

19:                                               ; preds = %23
  %20 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %16) #7
  %21 = trunc i32 %31 to i8
  %22 = add i8 %20, %21
  call void @llvm.lifetime.end.p0(i64 6, ptr nonnull %1) #7
  ret i8 %22

23:                                               ; preds = %2, %23
  %24 = phi i64 [ %32, %23 ], [ 0, %2 ]
  %25 = phi i32 [ %31, %23 ], [ 0, %2 ]
  %26 = getelementptr inbounds [6 x i8], ptr %1, i64 0, i64 %24
  %27 = load i8, ptr %26, align 1, !tbaa !9, !range !11, !noundef !12
  %28 = trunc nuw i8 %27 to i1
  %29 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %28) #7
  %30 = zext i1 %29 to i32
  %31 = add nuw nsw i32 %25, %30
  %32 = add nuw nsw i64 %24, 1
  %33 = icmp eq i64 %32, 6
  br i1 %33, label %19, label %23, !llvm.loop !22
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare double @llvm.fmuladd.f64(double, double, double) #5

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { mustprogress nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #3 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #6 = { nomerge nounwind }
attributes #7 = { nounwind }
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
!7 = !{!"omnipotent char", !8, i64 0}
!8 = !{!"Simple C/C++ TBAA"}
!9 = !{!10, !10, i64 0}
!10 = !{!"_Bool", !7, i64 0}
!11 = !{i8 0, i8 2}
!12 = !{}
!13 = !{!14, !14, i64 0}
!14 = !{!"short", !7, i64 0}
!15 = distinct !{!15, !16, !17}
!16 = !{!"llvm.loop.mustprogress"}
!17 = !{!"llvm.loop.unroll.disable"}
!18 = distinct !{!18, !16, !17}
!19 = !{i64 2147535525}
!20 = !{i64 2147535581}
!21 = distinct !{!21, !16, !17}
!22 = distinct !{!22, !16, !17}
