; ModuleID = 'region_operand.c'
source_filename = "region_operand.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 8) i32 @rop_xor() local_unnamed_addr #0 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 3.000000e-01) #3
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 3.000000e-01) #3
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 3.000000e-01) #3
  tail call void @__cq_invert_begin() #4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !6
  %4 = xor i1 %1, %2
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !7
  tail call void @__cq_invert_end() #4
  %5 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #5
  %6 = zext i1 %5 to i32
  %7 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %4) #5
  %8 = select i1 %7, i32 2, i32 0
  %9 = or disjoint i32 %8, %6
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %3) #5
  %11 = select i1 %10, i32 4, i32 0
  %12 = or disjoint i32 %9, %11
  ret i32 %12
}

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #2

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 8) i32 @rop_bfirst() local_unnamed_addr #0 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 3.000000e-01) #3
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 3.000000e-01) #3
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 3.000000e-01) #3
  tail call void @__cq_invert_begin() #4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !8
  %4 = xor i1 %1, %2
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !9
  tail call void @__cq_invert_end() #4
  %5 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %4) #5
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %1) #5
  %7 = zext i1 %6 to i32
  %8 = select i1 %5, i32 2, i32 0
  %9 = or disjoint i32 %8, %7
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %3) #5
  %11 = select i1 %10, i32 4, i32 0
  %12 = or disjoint i32 %9, %11
  ret i32 %12
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 65536) i32 @rop_add() local_unnamed_addr #0 {
  %1 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 3.000000e-01) #3
  %2 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0x3FE6666666666666) #3
  tail call void @__cq_invert_begin() #4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !10
  %3 = add i8 %2, %1
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !11
  tail call void @__cq_invert_end() #4
  %4 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %1) #5
  %5 = zext i8 %4 to i32
  %6 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %3) #5
  %7 = zext i8 %6 to i32
  %8 = shl nuw nsw i32 %7, 8
  %9 = or disjoint i32 %8, %5
  ret i32 %9
}

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i8 @cq_measure_ui8(i8 noundef zeroext) local_unnamed_addr #1

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { nomerge nounwind }
attributes #4 = { noduplicate nounwind }
attributes #5 = { nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
!6 = !{i64 2147513604}
!7 = !{i64 2147513660}
!8 = !{i64 2147519108}
!9 = !{i64 2147519164}
!10 = !{i64 2147523578}
!11 = !{i64 2147523634}
