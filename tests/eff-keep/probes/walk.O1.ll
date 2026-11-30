; ModuleID = 'walk.c'
source_filename = "walk.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

%struct.pos = type { [8 x i8], i8, i8 }

@P = global %struct.pos { [8 x i8] c"\01\02\03\04\05\06\07\08", i8 0, i8 0 }, align 1
@Q = global %struct.pos { [8 x i8] c"\09\0A\0B\0C\0D\0E\0F\10", i8 0, i8 1 }, align 1

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: readwrite) uwtable
define void @do_move(ptr nocapture noundef %0, i32 noundef %1, i32 noundef %2) local_unnamed_addr #0 {
  %4 = and i32 %2, 7
  %5 = zext nneg i32 %4 to i64
  %6 = getelementptr inbounds [8 x i8], ptr %0, i64 0, i64 %5
  %7 = load i8, ptr %6, align 1, !tbaa !6
  %8 = getelementptr inbounds i8, ptr %0, i64 8
  store i8 %7, ptr %8, align 1, !tbaa !9
  %9 = and i32 %1, 7
  %10 = zext nneg i32 %9 to i64
  %11 = getelementptr inbounds [8 x i8], ptr %0, i64 0, i64 %10
  %12 = load i8, ptr %11, align 1, !tbaa !6
  store i8 %12, ptr %6, align 1, !tbaa !6
  store i8 0, ptr %11, align 1, !tbaa !6
  %13 = getelementptr inbounds i8, ptr %0, i64 9
  %14 = load i8, ptr %13, align 1, !tbaa !11
  %15 = xor i8 %14, 1
  store i8 %15, ptr %13, align 1, !tbaa !11
  ret void
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 4) i32 @w_fwd_undo() local_unnamed_addr #1 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  br i1 %3, label %4, label %7

4:                                                ; preds = %0
  %5 = select i1 %2, i32 5, i32 6
  %6 = select i1 %1, i32 1, i32 2
  tail call void @__cq_tape_begin(i32 noundef 2) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !12
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %6, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !13
  tail call void @__cq_tape_end() #5
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !14
  tail call void @__cq_tape_begin(i32 noundef 2) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !15
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %6, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !16
  tail call void @__cq_tape_end() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !17
  tail call void @__cq_invert_end() #5
  br label %7

7:                                                ; preds = %0, %4
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #4
  %9 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #6
  %10 = zext i1 %9 to i32
  %11 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #6
  %12 = zext i1 %11 to i32
  %13 = add nuw nsw i32 %12, %10
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %8) #6
  %15 = zext i1 %14 to i32
  %16 = add nuw nsw i32 %13, %15
  ret i32 %16
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: noduplicate
declare void @__cq_tape_begin(i32 noundef) local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_tape_end() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 4) i32 @w_fwd() local_unnamed_addr #1 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  br i1 %3, label %4, label %7

4:                                                ; preds = %0
  %5 = select i1 %2, i32 5, i32 6
  %6 = select i1 %1, i32 1, i32 2
  tail call void @__cq_tape_begin(i32 noundef 2) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !18
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %6, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !19
  tail call void @__cq_tape_end() #5
  br label %7

7:                                                ; preds = %4, %0
  %8 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #6
  %9 = zext i1 %8 to i32
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #6
  %11 = zext i1 %10 to i32
  %12 = add nuw nsw i32 %11, %9
  %13 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %3) #6
  %14 = zext i1 %13 to i32
  %15 = add nuw nsw i32 %12, %14
  ret i32 %15
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 4) i32 @w_two_tapes() local_unnamed_addr #1 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  br i1 %3, label %4, label %7

4:                                                ; preds = %0
  %5 = select i1 %2, i32 5, i32 6
  %6 = select i1 %1, i32 1, i32 2
  tail call void @__cq_tape_begin(i32 noundef 0) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !20
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %6, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !21
  tail call void @__cq_tape_end() #5
  tail call void @__cq_tape_begin(i32 noundef 1) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !22
  tail call void @do_move(ptr noundef nonnull @Q, i32 noundef %5, i32 noundef %6)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !23
  tail call void @__cq_tape_end() #5
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !24
  tail call void @__cq_tape_begin(i32 noundef 0) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !25
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %6, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !26
  tail call void @__cq_tape_end() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !27
  tail call void @__cq_invert_end() #5
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !28
  tail call void @__cq_tape_begin(i32 noundef 1) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !29
  tail call void @do_move(ptr noundef nonnull @Q, i32 noundef %5, i32 noundef %6)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !30
  tail call void @__cq_tape_end() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !31
  tail call void @__cq_invert_end() #5
  br label %7

7:                                                ; preds = %4, %0
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #4
  %9 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #6
  %10 = zext i1 %9 to i32
  %11 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #6
  %12 = zext i1 %11 to i32
  %13 = add nuw nsw i32 %12, %10
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %8) #6
  %15 = zext i1 %14 to i32
  %16 = add nuw nsw i32 %13, %15
  ret i32 %16
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 4) i32 @w_nested() local_unnamed_addr #1 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #4
  br i1 %3, label %4, label %7

4:                                                ; preds = %0
  %5 = select i1 %2, i32 5, i32 6
  %6 = select i1 %1, i32 1, i32 2
  tail call void @__cq_tape_begin(i32 noundef 2) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !32
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %6, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !33
  tail call void @__cq_tape_end() #5
  tail call void @__cq_tape_begin(i32 noundef 3) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !34
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %5, i32 noundef 3)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !35
  tail call void @__cq_tape_end() #5
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !36
  tail call void @__cq_tape_begin(i32 noundef 3) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !37
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %5, i32 noundef 3)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !38
  tail call void @__cq_tape_end() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !39
  tail call void @__cq_invert_end() #5
  tail call void @__cq_invert_begin() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !40
  tail call void @__cq_tape_begin(i32 noundef 2) #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !41
  tail call void @do_move(ptr noundef nonnull @P, i32 noundef %6, i32 noundef %5)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !42
  tail call void @__cq_tape_end() #5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !43
  tail call void @__cq_invert_end() #5
  br label %7

7:                                                ; preds = %4, %0
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #4
  %9 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #6
  %10 = zext i1 %9 to i32
  %11 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #6
  %12 = zext i1 %11 to i32
  %13 = add nuw nsw i32 %12, %10
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %8) #6
  %15 = zext i1 %14 to i32
  %16 = add nuw nsw i32 %13, %15
  ret i32 %16
}

attributes #0 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: readwrite) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { nomerge nounwind }
attributes #5 = { noduplicate nounwind }
attributes #6 = { nounwind }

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
!9 = !{!10, !7, i64 8}
!10 = !{!"pos", !7, i64 0, !7, i64 8, !7, i64 9}
!11 = !{!10, !7, i64 9}
!12 = !{i64 2148331922}
!13 = !{i64 2148331982}
!14 = !{i64 2148332078}
!15 = !{i64 2148332155}
!16 = !{i64 2148332215}
!17 = !{i64 2148332288}
!18 = !{i64 2148338735}
!19 = !{i64 2148338795}
!20 = !{i64 2148344223}
!21 = !{i64 2148344281}
!22 = !{i64 2148344375}
!23 = !{i64 2148344433}
!24 = !{i64 2148344527}
!25 = !{i64 2148344604}
!26 = !{i64 2148344662}
!27 = !{i64 2148344735}
!28 = !{i64 2148344831}
!29 = !{i64 2148344908}
!30 = !{i64 2148344966}
!31 = !{i64 2148345039}
!32 = !{i64 2148351486}
!33 = !{i64 2148351546}
!34 = !{i64 2148351640}
!35 = !{i64 2148351704}
!36 = !{i64 2148351798}
!37 = !{i64 2148351875}
!38 = !{i64 2148351939}
!39 = !{i64 2148352012}
!40 = !{i64 2148352108}
!41 = !{i64 2148352185}
!42 = !{i64 2148352245}
!43 = !{i64 2148352318}
