; ModuleID = 'repoint.c'
source_filename = "repoint.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

%struct.S = type { i64, [6 x i32] }

@s0 = global %struct.S { i64 7, [6 x i32] [i32 1, i32 3, i32 0, i32 0, i32 0, i32 0] }, align 8
@s1 = global %struct.S { i64 9, [6 x i32] [i32 2, i32 4, i32 0, i32 0, i32 0, i32 0] }, align 8
@s2 = global %struct.S { i64 11, [6 x i32] [i32 5, i32 6, i32 0, i32 0, i32 0, i32 0] }, align 8
@p = local_unnamed_addr global ptr @s0, align 8
@g = local_unnamed_addr global i8 3, align 1
@h = local_unnamed_addr global i8 1, align 1

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: read, inaccessiblemem: none) uwtable
define void @mv() local_unnamed_addr #0 {
  %1 = load ptr, ptr @p, align 8, !tbaa !6
  %2 = load i64, ptr %1, align 8, !tbaa !10
  %3 = xor i64 %2, 5
  store i64 %3, ptr @s1, align 8, !tbaa !10
  %4 = getelementptr inbounds i8, ptr %1, i64 12
  %5 = load i32, ptr %4, align 4, !tbaa !13
  %6 = add nsw i32 %5, 1
  store i32 %6, ptr getelementptr inbounds (i8, ptr @s1, i64 12), align 4, !tbaa !13
  store ptr @s1, ptr @p, align 8, !tbaa !6
  %7 = load i32, ptr getelementptr inbounds (i8, ptr @s1, i64 16), align 8, !tbaa !13
  %8 = add nsw i32 %7, %6
  store i32 %8, ptr getelementptr inbounds (i8, ptr @s1, i64 16), align 8, !tbaa !13
  ret void
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable
define void @raise() local_unnamed_addr #1 {
  %1 = load i8, ptr @g, align 1, !tbaa !15
  %2 = icmp ugt i8 %1, 3
  br i1 %2, label %3, label %6

3:                                                ; preds = %0
  %4 = load i8, ptr @h, align 1, !tbaa !15
  %5 = add i8 %4, %1
  store i8 %5, ptr @h, align 1, !tbaa !15
  store i8 7, ptr @g, align 1, !tbaa !15
  br label %6

6:                                                ; preds = %3, %0
  ret void
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable
define void @clamp() local_unnamed_addr #1 {
  %1 = load i8, ptr @g, align 1, !tbaa !15
  %2 = icmp ugt i8 %1, 3
  br i1 %2, label %3, label %6

3:                                                ; preds = %0
  %4 = load i8, ptr @h, align 1, !tbaa !15
  %5 = add i8 %4, %1
  store i8 %5, ptr @h, align 1, !tbaa !15
  store i8 0, ptr @g, align 1, !tbaa !15
  br label %6

6:                                                ; preds = %3, %0
  ret void
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @rp_undo() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #5
  br i1 %1, label %2, label %3

2:                                                ; preds = %0
  tail call void @__cq_tape_begin(i32 noundef 1) #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !16
  tail call void @mv()
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !17
  tail call void @__cq_tape_end() #6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !18
  tail call void @__cq_tape_begin(i32 noundef 1) #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !19
  tail call void @mv()
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !20
  tail call void @__cq_tape_end() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !21
  tail call void @__cq_invert_end() #6
  br label %3

3:                                                ; preds = %0, %2
  %4 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #7
  %5 = zext i1 %4 to i32
  ret i32 %5
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_tape_begin(i32 noundef) local_unnamed_addr #4

; Function Attrs: noduplicate
declare void @__cq_tape_end() local_unnamed_addr #4

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #4

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #4

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #3

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @rp_ctl_off() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #5
  br i1 %1, label %2, label %3

2:                                                ; preds = %0
  tail call void @__cq_tape_begin(i32 noundef 1) #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !22
  tail call void @mv()
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !23
  tail call void @__cq_tape_end() #6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !24
  tail call void @__cq_tape_begin(i32 noundef 1) #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !25
  tail call void @mv()
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !26
  tail call void @__cq_tape_end() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !27
  tail call void @__cq_invert_end() #6
  br label %4

3:                                                ; preds = %0
  store ptr @s2, ptr @p, align 8, !tbaa !6
  br label %4

4:                                                ; preds = %3, %2
  %5 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #7
  %6 = zext i1 %5 to i32
  ret i32 %6
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @rp_control() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #5
  %2 = select i1 %1, i8 5, i8 2
  store i8 %2, ptr @g, align 1, !tbaa !15
  tail call void @__cq_tape_begin(i32 noundef 2) #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !28
  tail call void @raise()
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !29
  tail call void @__cq_tape_end() #6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !30
  tail call void @__cq_tape_begin(i32 noundef 2) #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !31
  tail call void @raise()
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !32
  tail call void @__cq_tape_end() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !33
  tail call void @__cq_invert_end() #6
  %3 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #7
  %4 = zext i1 %3 to i32
  ret i32 %4
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @rp_control_flip() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #5
  %2 = select i1 %1, i8 5, i8 2
  store i8 %2, ptr @g, align 1, !tbaa !15
  tail call void @__cq_tape_begin(i32 noundef 3) #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !34
  tail call void @clamp()
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !35
  tail call void @__cq_tape_end() #6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !36
  tail call void @__cq_tape_begin(i32 noundef 3) #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !37
  tail call void @clamp()
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !38
  tail call void @__cq_tape_end() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #7, !srcloc !39
  tail call void @__cq_invert_end() #6
  %3 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #7
  %4 = zext i1 %3 to i32
  ret i32 %4
}

attributes #0 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: read, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { nomerge nounwind }
attributes #6 = { noduplicate nounwind }
attributes #7 = { nounwind }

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
!10 = !{!11, !12, i64 0}
!11 = !{!"S", !12, i64 0, !8, i64 8}
!12 = !{!"long", !8, i64 0}
!13 = !{!14, !14, i64 0}
!14 = !{!"int", !8, i64 0}
!15 = !{!8, !8, i64 0}
!16 = !{i64 2148329366}
!17 = !{i64 2148329424}
!18 = !{i64 2148329518}
!19 = !{i64 2148329595}
!20 = !{i64 2148329653}
!21 = !{i64 2148329726}
!22 = !{i64 2148331602}
!23 = !{i64 2148331660}
!24 = !{i64 2148331754}
!25 = !{i64 2148331831}
!26 = !{i64 2148331889}
!27 = !{i64 2148331962}
!28 = !{i64 2148333838}
!29 = !{i64 2148333896}
!30 = !{i64 2148333990}
!31 = !{i64 2148334067}
!32 = !{i64 2148334125}
!33 = !{i64 2148334198}
!34 = !{i64 2148336074}
!35 = !{i64 2148336132}
!36 = !{i64 2148336226}
!37 = !{i64 2148336303}
!38 = !{i64 2148336361}
!39 = !{i64 2148336434}
