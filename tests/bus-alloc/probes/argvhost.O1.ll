; ModuleID = 'argvhost.c'
source_filename = "argvhost.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @main(i32 noundef %0, ptr nocapture noundef readonly %1) local_unnamed_addr #0 {
  %3 = alloca [4 x i8], align 4
  %4 = alloca [4 x i8], align 4
  %5 = tail call i32 @cq_theta_si32(i32 noundef 0, double noundef 0.000000e+00) #8
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %3) #9
  store i32 0, ptr %3, align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %4) #9
  store i32 55, ptr %4, align 4
  %6 = getelementptr inbounds i8, ptr %1, i64 8
  %7 = load ptr, ptr %6, align 8, !tbaa !6
  %8 = tail call i32 @atoi(ptr nocapture noundef %7)
  %9 = tail call i64 @strtol(ptr nocapture noundef %7, ptr noundef null, i32 noundef 10)
  %10 = load ptr, ptr %6, align 8, !tbaa !6
  %11 = load i8, ptr %10, align 1, !tbaa !10
  %12 = zext i8 %11 to i64
  %13 = tail call fastcc i32 @av_parse(ptr noundef nonnull %10)
  %14 = sext i32 %0 to i64
  %15 = getelementptr ptr, ptr %1, i64 %14
  %16 = getelementptr i8, ptr %15, i64 -8
  %17 = load ptr, ptr %16, align 8, !tbaa !6
  %18 = tail call fastcc i32 @av_first(ptr noundef %17)
  %19 = call fastcc i32 @av_first(ptr noundef nonnull %4)
  %20 = add nsw i32 %19, %18
  %21 = zext i32 %8 to i64
  %22 = zext i32 %13 to i64
  %23 = zext i32 %20 to i64
  %24 = add nsw i64 %21, -48
  %25 = add i64 %24, %9
  %26 = add i64 %25, %12
  %27 = add i64 %26, %22
  %28 = add i64 %27, %23
  br label %34

29:                                               ; preds = %51
  %30 = load i8, ptr %3, align 4, !tbaa !11, !range !13, !noundef !14
  %31 = trunc nuw i8 %30 to i1
  %32 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %31) #9
  %33 = zext i1 %32 to i32
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %4) #9
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %3) #9
  ret i32 %33

34:                                               ; preds = %2, %51
  %35 = phi i64 [ 1, %2 ], [ %52, %51 ]
  %36 = trunc nuw nsw i64 %35 to i32
  %37 = xor i32 %5, %36
  %38 = icmp eq i32 %37, 2
  br i1 %38, label %39, label %51

39:                                               ; preds = %34
  %40 = load ptr, ptr %6, align 8, !tbaa !6
  %41 = getelementptr inbounds i8, ptr %40, i64 1
  %42 = load i8, ptr %41, align 1, !tbaa !10
  %43 = zext i8 %42 to i64
  %44 = add i64 %28, %35
  %45 = add i64 %44, %43
  %46 = and i64 %45, 3
  %47 = getelementptr inbounds [4 x i8], ptr %3, i64 0, i64 %46
  %48 = trunc nuw nsw i64 %35 to i32
  %49 = uitofp nneg i32 %48 to double
  %50 = fmul double %49, 1.000000e-01
  call fastcc void @av_ry(ptr noundef nonnull %47, double noundef %50)
  br label %51

51:                                               ; preds = %34, %39
  %52 = add nuw nsw i64 %35, 1
  %53 = icmp eq i64 %52, 4
  br i1 %53, label %29, label %34, !llvm.loop !15
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare i32 @cq_theta_si32(i32 noundef, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nofree nounwind willreturn memory(read)
declare i32 @atoi(ptr nocapture noundef) local_unnamed_addr #3

; Function Attrs: mustprogress nofree nounwind willreturn
declare i64 @strtol(ptr noundef readonly, ptr nocapture noundef, i32 noundef) local_unnamed_addr #4

; Function Attrs: nofree noinline norecurse nosync nounwind ssp memory(read, inaccessiblemem: none) uwtable
define internal fastcc i32 @av_parse(ptr nocapture noundef readonly %0) unnamed_addr #5 {
  %2 = load i8, ptr %0, align 1, !tbaa !10
  %3 = add i8 %2, -48
  %4 = icmp ult i8 %3, 10
  br i1 %4, label %5, label %17

5:                                                ; preds = %1, %5
  %6 = phi i8 [ %14, %5 ], [ %2, %1 ]
  %7 = phi i32 [ %13, %5 ], [ 0, %1 ]
  %8 = phi ptr [ %10, %5 ], [ %0, %1 ]
  %9 = mul nsw i32 %7, 10
  %10 = getelementptr inbounds i8, ptr %8, i64 1
  %11 = add nsw i8 %6, -48
  %12 = zext nneg i8 %11 to i32
  %13 = add nsw i32 %9, %12
  %14 = load i8, ptr %10, align 1, !tbaa !10
  %15 = add i8 %14, -48
  %16 = icmp ult i8 %15, 10
  br i1 %16, label %5, label %17, !llvm.loop !18

17:                                               ; preds = %5, %1
  %18 = phi i32 [ 0, %1 ], [ %13, %5 ]
  ret i32 %18
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: read) uwtable
define internal fastcc range(i32 -128, 128) i32 @av_first(ptr nocapture noundef readonly %0) unnamed_addr #6 {
  %2 = load i8, ptr %0, align 1, !tbaa !10
  %3 = sext i8 %2 to i32
  ret i32 %3
}

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @av_ry(ptr nocapture noundef %0, double noundef %1) unnamed_addr #7 {
  %3 = load i8, ptr %0, align 1, !tbaa !11, !range !13, !noundef !14
  %4 = trunc nuw i8 %3 to i1
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef %1) #8
  %6 = zext i1 %5 to i8
  store i8 %6, ptr %0, align 1, !tbaa !11
  ret void
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nofree nounwind willreturn memory(read) "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { mustprogress nofree nounwind willreturn "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { nofree noinline norecurse nosync nounwind ssp memory(read, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #6 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: read) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #7 = { noinline nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #8 = { nomerge nounwind }
attributes #9 = { nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{!7, !7, i64 0}
!7 = !{!"any pointer", !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{!8, !8, i64 0}
!11 = !{!12, !12, i64 0}
!12 = !{!"_Bool", !8, i64 0}
!13 = !{i8 0, i8 2}
!14 = !{}
!15 = distinct !{!15, !16, !17}
!16 = !{!"llvm.loop.mustprogress"}
!17 = !{!"llvm.loop.unroll.disable"}
!18 = distinct !{!18, !16, !17}
