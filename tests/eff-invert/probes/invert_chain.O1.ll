; ModuleID = 'invert_chain.c'
source_filename = "invert_chain.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 258) i32 @inv_chain() local_unnamed_addr #0 {
  %1 = tail call zeroext i8 @cq_theta_ui8(i8 noundef zeroext 0, double noundef 0.000000e+00) #3
  %2 = xor i8 %1, 118
  %3 = icmp eq i8 %1, 118
  br i1 %3, label %7, label %4

4:                                                ; preds = %0
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 2.300000e+00) #3
  %6 = zext i1 %5 to i8
  br label %7

7:                                                ; preds = %4, %0
  %8 = phi i8 [ %6, %4 ], [ 0, %0 ]
  %9 = trunc nuw i8 %8 to i1
  %10 = sub i8 %2, %8
  %11 = icmp ugt i8 %10, 3
  br i1 %11, label %12, label %14

12:                                               ; preds = %7
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 8.400000e-01) #3
  br label %14

14:                                               ; preds = %12, %7
  %15 = phi i1 [ %13, %12 ], [ false, %7 ]
  %16 = select i1 %15, i8 -4, i8 0
  %17 = add i8 %16, %10
  tail call void @__cq_invert_begin() #4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !6
  %18 = icmp eq i8 %17, 0
  br i1 %18, label %22, label %19

19:                                               ; preds = %14
  %20 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %9, double noundef 2.300000e+00) #3
  %21 = zext i1 %20 to i8
  br label %22

22:                                               ; preds = %19, %14
  %23 = phi i8 [ %21, %19 ], [ %8, %14 ]
  %24 = trunc nuw i8 %23 to i1
  %25 = and i8 %23, 1
  %26 = sub i8 %17, %25
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #5, !srcloc !7
  tail call void @__cq_invert_end() #4
  %27 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %24) #5
  %28 = zext i1 %27 to i32
  %29 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #5
  %30 = zext i1 %29 to i32
  %31 = add nuw nsw i32 %30, %28
  %32 = tail call zeroext i8 @cq_measure_ui8(i8 noundef zeroext %26) #5
  %33 = zext i8 %32 to i32
  %34 = add nuw nsw i32 %31, %33
  ret i32 %34
}

declare zeroext i8 @cq_theta_ui8(i8 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #1

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #2

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #2

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #1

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
!6 = !{i64 2147513239}
!7 = !{i64 2147514314}
