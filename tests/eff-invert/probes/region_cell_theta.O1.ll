; ModuleID = 'tests/eff-invert/probes/region_cell_theta.c'
source_filename = "tests/eff-invert/probes/region_cell_theta.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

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
!10 = !{i64 2147512248}
!11 = !{i64 2147513344}
!12 = !{i8 0, i8 2}
!13 = !{}
!14 = distinct !{!14, !15, !16}
!15 = !{!"llvm.loop.mustprogress"}
!16 = !{!"llvm.loop.unroll.disable"}
!17 = !{!8, !8, i64 0}
!18 = !{i64 2147515229}
!19 = !{i64 2147516310}
!20 = distinct !{!20, !15, !16}
