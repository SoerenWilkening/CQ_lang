; ModuleID = 'region_load.c'
source_filename = "region_load.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@T = internal unnamed_addr constant [8 x i8] c"\03\05\10\15\10\15 %", align 1

; Function Attrs: nounwind ssp uwtable
define zeroext i8 @rld_plain() local_unnamed_addr #0 {
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !6
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  %2 = zext i1 %1 to i64
  %3 = getelementptr inbounds [8 x i8], ptr @T, i64 0, i64 %2
  %4 = load i8, ptr %3, align 1, !tbaa !7
  %5 = sub i8 0, %4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !10
  tail call void @__cq_invert_end() #5
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #6
  %7 = zext i1 %6 to i8
  %8 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %5) #6
  %9 = add i8 %8, %7
  %10 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext 0) #6
  %11 = add i8 %9, %10
  ret i8 %11
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #2

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #3

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #3

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

; Function Attrs: nounwind ssp uwtable
define zeroext i8 @rld_store() local_unnamed_addr #0 {
  %1 = alloca [3 x i8], align 1
  call void @llvm.lifetime.start.p0(i64 3, ptr nonnull %1) #6
  call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(3) %1, i8 0, i64 3, i1 false)
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !11
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #7
  %3 = zext i1 %2 to i8
  store i8 %3, ptr %1, align 1, !tbaa !12
  %4 = getelementptr inbounds i8, ptr %1, i64 1
  %5 = load i8, ptr %4, align 1, !tbaa !12, !range !14, !noundef !15
  %6 = trunc nuw i8 %5 to i1
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %6, double noundef 0x4000C152382D7365) #7
  %8 = zext i1 %7 to i8
  store i8 %8, ptr %4, align 1, !tbaa !12
  %9 = getelementptr inbounds i8, ptr %1, i64 2
  %10 = load i8, ptr %9, align 1, !tbaa !12, !range !14, !noundef !15
  %11 = trunc nuw i8 %10 to i1
  %12 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %11, double noundef 1.000000e+00) #7
  %13 = zext i1 %12 to i8
  store i8 %13, ptr %9, align 1, !tbaa !12
  %14 = select i1 %7, i8 2, i8 0
  %15 = select i1 %12, i8 4, i8 0
  %16 = or disjoint i8 %14, %15
  %17 = or disjoint i8 %16, %3
  %18 = zext nneg i8 %17 to i64
  %19 = getelementptr inbounds [8 x i8], ptr @T, i64 0, i64 %18
  %20 = load i8, ptr %19, align 1, !tbaa !7
  %21 = sub i8 0, %20
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !16
  tail call void @__cq_invert_end() #5
  br label %26

22:                                               ; preds = %26
  %23 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %34) #6
  %24 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext 0) #6
  %25 = add i8 %24, %23
  call void @llvm.lifetime.end.p0(i64 3, ptr nonnull %1) #6
  ret i8 %25

26:                                               ; preds = %0, %26
  %27 = phi i64 [ 0, %0 ], [ %35, %26 ]
  %28 = phi i8 [ %21, %0 ], [ %34, %26 ]
  %29 = getelementptr inbounds [3 x i8], ptr %1, i64 0, i64 %27
  %30 = load i8, ptr %29, align 1, !tbaa !12, !range !14, !noundef !15
  %31 = trunc nuw i8 %30 to i1
  %32 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %31) #6
  %33 = zext i1 %32 to i8
  %34 = add i8 %28, %33
  %35 = add nuw nsw i64 %27, 1
  %36 = icmp eq i64 %35, 3
  br i1 %36, label %22, label %26, !llvm.loop !17
}

; Function Attrs: mustprogress nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #4

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { mustprogress nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #5 = { noduplicate nounwind }
attributes #6 = { nounwind }
attributes #7 = { nomerge nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{i64 2147511456}
!7 = !{!8, !8, i64 0}
!8 = !{!"omnipotent char", !9, i64 0}
!9 = !{!"Simple C/C++ TBAA"}
!10 = !{i64 2147512528}
!11 = !{i64 2147514908}
!12 = !{!13, !13, i64 0}
!13 = !{!"_Bool", !8, i64 0}
!14 = !{i8 0, i8 2}
!15 = !{}
!16 = !{i64 2147518069}
!17 = distinct !{!17, !18, !19}
!18 = !{!"llvm.loop.mustprogress"}
!19 = !{!"llvm.loop.unroll.disable"}
