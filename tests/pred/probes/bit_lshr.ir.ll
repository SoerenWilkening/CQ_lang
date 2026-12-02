; USERCHECK top15
; USERCHECK mid16
; USERCHECK shared
; cq-810fs: trunc (lshr x, b) to i1 of a register (a shape -O1 folds to the and / sign test from C): the lshr emits
; nothing of its own, the bit is read into a fresh i1 rail. top15: bit 14 of an i15 (lshr_hl, trunc); mid16: bit 4
; of an i16 (and_hl, lshr_hl, trunc). shared: an lshr read by a trunc and by an add is no bit piece (lowered as it is).
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

declare i16 @cq_theta_ui16(i16, double)
declare i1 @cq_theta_i1(i1, double)

define i1 @top15(i16 %r) {
  %q = call i16 @cq_theta_ui16(i16 %r, double 0.4)
  %x = trunc i16 %q to i15
  %s = lshr i15 %x, 14
  %t = trunc i15 %s to i1
  br i1 %t, label %then, label %end

then:
  %b = call i1 @cq_theta_i1(i1 false, double 0.7)
  br label %end

end:
  %m = phi i1 [ false, %0 ], [ %b, %then ]
  ret i1 %m
}

define i1 @mid16(i16 %r) {
  %q = call i16 @cq_theta_ui16(i16 %r, double 0.4)
  %s = lshr i16 %q, 4
  %t = trunc i16 %s to i1
  br i1 %t, label %end, label %else

else:
  %b = call i1 @cq_theta_i1(i1 false, double 0.7)
  br label %end

end:
  %m = phi i1 [ false, %0 ], [ %b, %else ]
  ret i1 %m
}

define i16 @shared(i16 %r) {
  %q = call i16 @cq_theta_ui16(i16 %r, double 0.4)
  %s = lshr i16 %q, 15
  %t = trunc i16 %s to i1
  %z = zext i1 %t to i16
  %a = add i16 %s, %z
  ret i16 %a
}
