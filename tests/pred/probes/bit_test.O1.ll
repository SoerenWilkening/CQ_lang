; ModuleID = 'bit_test.c'
source_filename = "bit_test.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

; Function Attrs: nounwind ssp uwtable
define zeroext i1 @sign_ge(i16 noundef zeroext %0) local_unnamed_addr #0 {
  %2 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %0, double noundef 4.000000e-01) #2
  %3 = icmp sgt i16 %2, -1
  br i1 %3, label %4, label %6

4:                                                ; preds = %1
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FE6666666666666) #2
  br label %6

6:                                                ; preds = %4, %1
  %7 = phi i1 [ %5, %4 ], [ false, %1 ]
  ret i1 %7
}

declare zeroext i16 @cq_theta_ui16(i16 noundef zeroext, double noundef) local_unnamed_addr #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #1

; Function Attrs: nounwind ssp uwtable
define zeroext i1 @sign_lt(i16 noundef zeroext %0) local_unnamed_addr #0 {
  %2 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %0, double noundef 4.000000e-01) #2
  %3 = icmp slt i16 %2, 0
  br i1 %3, label %4, label %6

4:                                                ; preds = %1
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FE6666666666666) #2
  br label %6

6:                                                ; preds = %4, %1
  %7 = phi i1 [ %5, %4 ], [ false, %1 ]
  ret i1 %7
}

; Function Attrs: nounwind ssp uwtable
define zeroext i1 @sign_ge_false(i16 noundef zeroext %0) local_unnamed_addr #0 {
  %2 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %0, double noundef 4.000000e-01) #2
  %3 = icmp sgt i16 %2, -1
  br i1 %3, label %6, label %4

4:                                                ; preds = %1
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FE6666666666666) #2
  br label %6

6:                                                ; preds = %4, %1
  %7 = phi i1 [ %5, %4 ], [ false, %1 ]
  ret i1 %7
}

; Function Attrs: nounwind ssp uwtable
define zeroext i1 @mid_bit(i16 noundef zeroext %0) local_unnamed_addr #0 {
  %2 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %0, double noundef 4.000000e-01) #2
  %3 = and i16 %2, 16
  %4 = icmp eq i16 %3, 0
  br i1 %4, label %7, label %5

5:                                                ; preds = %1
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FE6666666666666) #2
  br label %7

7:                                                ; preds = %5, %1
  %8 = phi i1 [ %6, %5 ], [ false, %1 ]
  ret i1 %8
}

; Function Attrs: nounwind ssp uwtable
define zeroext i1 @mid_value(i16 noundef zeroext %0) local_unnamed_addr #0 {
  %2 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %0, double noundef 4.000000e-01) #2
  %3 = and i16 %2, 8
  %4 = icmp ne i16 %3, 0
  ret i1 %4
}

; Function Attrs: nounwind ssp uwtable
define zeroext i1 @low_bit(i16 noundef zeroext %0) local_unnamed_addr #0 {
  %2 = tail call zeroext i16 @cq_theta_ui16(i16 noundef zeroext %0, double noundef 4.000000e-01) #2
  %3 = and i16 %2, 1
  %4 = icmp eq i16 %3, 0
  br i1 %4, label %7, label %5

5:                                                ; preds = %1
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FE6666666666666) #2
  br label %7

7:                                                ; preds = %5, %1
  %8 = phi i1 [ %6, %5 ], [ false, %1 ]
  ret i1 %8
}

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { nomerge nounwind }

!llvm.module.flags = !{!0, !1, !2, !3, !4}
!llvm.ident = !{!5}

!0 = !{i32 2, !"SDK Version", [2 x i32] [i32 26, i32 4]}
!1 = !{i32 1, !"wchar_size", i32 4}
!2 = !{i32 8, !"PIC Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{i32 7, !"frame-pointer", i32 2}
!5 = !{!"Homebrew clang version 19.1.7"}
