; ModuleID = 'gen_result.c'
source_filename = "gen_result.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@sz = internal unnamed_addr constant [4 x i32] [i32 2, i32 1, i32 0, i32 2], align 16
@tab = internal unnamed_addr constant [4 x [2 x i8]] [[2 x i8] c"\01\02", [2 x i8] c"\03\00", [2 x i8] zeroinitializer, [2 x i8] c"\02\01"], align 1

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: read) uwtable
define i32 @genr(ptr nocapture noundef readonly %0) local_unnamed_addr #0 {
  %2 = load i8, ptr %0, align 1, !tbaa !6
  %3 = zext i8 %2 to i64
  %4 = getelementptr inbounds [4 x i32], ptr @sz, i64 0, i64 %3
  %5 = load i32, ptr %4, align 4, !tbaa !9
  ret i32 %5
}

; Function Attrs: nofree noinline norecurse nosync nounwind ssp memory(argmem: readwrite) uwtable
define i32 @gen(ptr nocapture noundef readonly %0, ptr nocapture noundef writeonly %1) local_unnamed_addr #1 {
  br label %8

3:                                                ; preds = %8
  %4 = load i8, ptr %0, align 1, !tbaa !6
  %5 = zext i8 %4 to i64
  %6 = getelementptr inbounds [4 x i32], ptr @sz, i64 0, i64 %5
  %7 = load i32, ptr %6, align 4, !tbaa !9
  ret i32 %7

8:                                                ; preds = %2, %8
  %9 = phi i64 [ 0, %2 ], [ %15, %8 ]
  %10 = load i8, ptr %0, align 1, !tbaa !6
  %11 = zext i8 %10 to i64
  %12 = getelementptr inbounds [4 x [2 x i8]], ptr @tab, i64 0, i64 %11, i64 %9
  %13 = load i8, ptr %12, align 1, !tbaa !6
  %14 = getelementptr inbounds i8, ptr %1, i64 %9
  store i8 %13, ptr %14, align 1, !tbaa !6
  %15 = add nuw nsw i64 %9, 1
  %16 = icmp eq i64 %9, 0
  br i1 %16, label %8, label %3, !llvm.loop !11
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #2

; Function Attrs: nounwind ssp uwtable
define i32 @g_res() local_unnamed_addr #3 {
  %1 = alloca i8, align 1
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  call void @llvm.lifetime.start.p0(i64 1, ptr nonnull %1) #8
  %5 = zext i1 %3 to i8
  %6 = select i1 %4, i8 2, i8 0
  %7 = or disjoint i8 %6, %5
  store i8 %7, ptr %1, align 1, !tbaa !6
  br i1 %2, label %8, label %10

8:                                                ; preds = %0
  tail call void @__cq_tape_begin(i32 noundef 1) #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !14
  %9 = call i32 @genr(ptr noundef nonnull %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !15
  tail call void @__cq_tape_end() #9
  br label %10

10:                                               ; preds = %8, %0
  %11 = phi i32 [ %9, %8 ], [ 0, %0 ]
  br i1 %2, label %12, label %15

12:                                               ; preds = %10
  tail call void @__cq_invert_begin() #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !16
  tail call void @__cq_tape_begin(i32 noundef 1) #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !17
  %13 = call i32 @genr(ptr noundef nonnull %1)
  %14 = xor i32 %13, %11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !18
  tail call void @__cq_tape_end() #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !19
  tail call void @__cq_invert_end() #9
  br label %15

15:                                               ; preds = %12, %10
  %16 = phi i32 [ %14, %12 ], [ %11, %10 ]
  %17 = tail call i32 @cq_measure_si32(i32 noundef %16) #8
  call void @llvm.lifetime.end.p0(i64 1, ptr nonnull %1) #8
  ret i32 %17
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #4

; Function Attrs: noduplicate
declare void @__cq_tape_begin(i32 noundef) local_unnamed_addr #5

; Function Attrs: noduplicate
declare void @__cq_tape_end() local_unnamed_addr #5

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #5

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #5

declare i32 @cq_measure_si32(i32 noundef) local_unnamed_addr #4

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 18361) i32 @g_list() local_unnamed_addr #3 {
  %1 = alloca i8, align 1
  %2 = alloca [2 x i8], align 2
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  call void @llvm.lifetime.start.p0(i64 1, ptr nonnull %1) #8
  %6 = zext i1 %4 to i8
  %7 = select i1 %5, i8 2, i8 0
  %8 = or disjoint i8 %7, %6
  store i8 %8, ptr %1, align 1, !tbaa !6
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #8
  store i16 0, ptr %2, align 2
  br i1 %3, label %9, label %12

9:                                                ; preds = %0
  tail call void @__cq_tape_begin(i32 noundef 1) #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !20
  %10 = call i32 @gen(ptr noundef nonnull %1, ptr noundef nonnull %2)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !21
  tail call void @__cq_tape_end() #9
  tail call void @__cq_invert_begin() #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !22
  tail call void @__cq_tape_begin(i32 noundef 1) #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !23
  %11 = call i32 @gen(ptr noundef nonnull %1, ptr noundef nonnull %2)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !24
  tail call void @__cq_tape_end() #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !25
  tail call void @__cq_invert_end() #9
  br label %12

12:                                               ; preds = %0, %9
  %13 = load i8, ptr %2, align 2, !tbaa !6
  %14 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %13) #8
  %15 = zext i8 %14 to i32
  %16 = shl nuw nsw i32 %15, 3
  %17 = getelementptr inbounds i8, ptr %2, i64 1
  %18 = load i8, ptr %17, align 1, !tbaa !6
  %19 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %18) #8
  %20 = zext i8 %19 to i32
  %21 = shl nuw nsw i32 %20, 6
  %22 = add nuw nsw i32 %21, %16
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #8
  call void @llvm.lifetime.end.p0(i64 1, ptr nonnull %1) #8
  ret i32 %22
}

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #4

; Function Attrs: noinline nounwind ssp uwtable
define i32 @tid_run(i32 noundef %0) local_unnamed_addr #6 {
  %2 = alloca i8, align 1
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #7
  call void @llvm.lifetime.start.p0(i64 1, ptr nonnull %2) #8
  %6 = zext i1 %4 to i8
  %7 = select i1 %5, i8 2, i8 0
  %8 = or disjoint i8 %7, %6
  store i8 %8, ptr %2, align 1, !tbaa !6
  br i1 %3, label %9, label %12

9:                                                ; preds = %1
  %10 = add nsw i32 %0, 1
  tail call void @__cq_tape_begin(i32 noundef %10) #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !26
  %11 = call i32 @genr(ptr noundef nonnull %2)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !27
  tail call void @__cq_tape_end() #9
  br label %12

12:                                               ; preds = %9, %1
  %13 = phi i32 [ %11, %9 ], [ 0, %1 ]
  br i1 %3, label %14, label %18

14:                                               ; preds = %12
  tail call void @__cq_invert_begin() #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !28
  %15 = add nsw i32 %0, 1
  tail call void @__cq_tape_begin(i32 noundef %15) #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !29
  %16 = call i32 @genr(ptr noundef nonnull %2)
  %17 = xor i32 %16, %13
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !30
  tail call void @__cq_tape_end() #9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #8, !srcloc !31
  tail call void @__cq_invert_end() #9
  br label %18

18:                                               ; preds = %14, %12
  %19 = phi i32 [ %17, %14 ], [ %13, %12 ]
  %20 = tail call i32 @cq_measure_si32(i32 noundef %19) #8
  call void @llvm.lifetime.end.p0(i64 1, ptr nonnull %2) #8
  ret i32 %20
}

; Function Attrs: nounwind ssp uwtable
define i32 @g_tid() local_unnamed_addr #3 {
  %1 = tail call i32 @tid_run(i32 noundef 2)
  ret i32 %1
}

attributes #0 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: read) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { nofree noinline norecurse nosync nounwind ssp memory(argmem: readwrite) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #3 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #6 = { noinline nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #7 = { nomerge nounwind }
attributes #8 = { nounwind }
attributes #9 = { noduplicate nounwind }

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
!10 = !{!"int", !7, i64 0}
!11 = distinct !{!11, !12, !13}
!12 = !{!"llvm.loop.mustprogress"}
!13 = !{!"llvm.loop.unroll.disable"}
!14 = !{i64 2148331462}
!15 = !{i64 2148331520}
!16 = !{i64 2148331614}
!17 = !{i64 2148331691}
!18 = !{i64 2148331749}
!19 = !{i64 2148331822}
!20 = !{i64 2148335742}
!21 = !{i64 2148335800}
!22 = !{i64 2148335894}
!23 = !{i64 2148335971}
!24 = !{i64 2148336029}
!25 = !{i64 2148336102}
!26 = !{i64 2148340798}
!27 = !{i64 2148340860}
!28 = !{i64 2148340954}
!29 = !{i64 2148341031}
!30 = !{i64 2148341093}
!31 = !{i64 2148341166}
