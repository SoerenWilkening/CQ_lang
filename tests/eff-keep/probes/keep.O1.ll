; ModuleID = 'keep.c'
source_filename = "keep.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@cell = local_unnamed_addr global i8 0, align 1
@__cq_k_ke_loop = internal constant i32 3, align 4
@arr = local_unnamed_addr global [4 x i8] zeroinitializer, align 1
@llvm.used = appending global [1 x ptr] [ptr @__cq_k_ke_loop], section "llvm.metadata"

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(write, argmem: none, inaccessiblemem: none) uwtable
define void @redo_store(i1 noundef zeroext %0) local_unnamed_addr #0 {
  br i1 %0, label %2, label %3

2:                                                ; preds = %1
  store i8 5, ptr @cell, align 1, !tbaa !6
  br label %3

3:                                                ; preds = %2, %1
  ret void
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable
define void @redo_xor(i1 noundef zeroext %0) local_unnamed_addr #1 {
  br i1 %0, label %2, label %5

2:                                                ; preds = %1
  %3 = load i8, ptr @cell, align 1, !tbaa !6
  %4 = xor i8 %3, 5
  store i8 %4, ptr @cell, align 1, !tbaa !6
  br label %5

5:                                                ; preds = %2, %1
  ret void
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @ka_store() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FF921FB54442D18) #9
  tail call void @__cq_tape_begin(i32 noundef 1) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !9
  tail call void @redo_store(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !10
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !11
  tail call void @__cq_tape_begin(i32 noundef 1) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !12
  tail call void @redo_store(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !13
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !14
  tail call void @__cq_invert_end() #10
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef 0xBFF921FB54442D18) #9
  %3 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #11
  %4 = zext i1 %3 to i32
  ret i32 %4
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
define range(i32 0, 2) i32 @ka_xor() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FF921FB54442D18) #9
  tail call void @__cq_tape_begin(i32 noundef 1) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !15
  tail call void @redo_xor(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !16
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !17
  tail call void @__cq_tape_begin(i32 noundef 1) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !18
  tail call void @redo_xor(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !19
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !20
  tail call void @__cq_invert_end() #10
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef 0xBFF921FB54442D18) #9
  %3 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #11
  %4 = zext i1 %3 to i32
  ret i32 %4
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kb_stores(ptr nocapture noundef writeonly %0, ptr nocapture noundef %1) local_unnamed_addr #2 {
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #9
  %4 = select i1 %3, i8 7, i8 2
  tail call void @__cq_tape_begin(i32 noundef 2) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !21
  store i8 %4, ptr %0, align 1, !tbaa !6
  %5 = load i8, ptr %1, align 1, !tbaa !6
  %6 = add i8 %5, %4
  store i8 %6, ptr %0, align 1, !tbaa !6
  br i1 %3, label %7, label %9

7:                                                ; preds = %2
  %8 = xor i8 %4, 3
  store i8 %8, ptr %1, align 1, !tbaa !6
  br label %9

9:                                                ; preds = %7, %2
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !22
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !23
  tail call void @__cq_tape_begin(i32 noundef 2) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !24
  store i8 %4, ptr %0, align 1, !tbaa !6
  %10 = load i8, ptr %1, align 1, !tbaa !6
  %11 = add i8 %10, %4
  store i8 %11, ptr %0, align 1, !tbaa !6
  br i1 %3, label %12, label %14

12:                                               ; preds = %9
  %13 = xor i8 %4, 3
  store i8 %13, ptr %1, align 1, !tbaa !6
  br label %14

14:                                               ; preds = %12, %9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !25
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !26
  tail call void @__cq_invert_end() #10
  %15 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #9
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #11
  %17 = zext i1 %16 to i32
  ret i32 %17
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kb_merge(ptr nocapture noundef writeonly %0, ptr nocapture noundef readonly %1) local_unnamed_addr #2 {
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #9
  tail call void @__cq_tape_begin(i32 noundef 7) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !27
  br i1 %3, label %4, label %6

4:                                                ; preds = %2
  %5 = load i8, ptr %1, align 1, !tbaa !6
  br label %6

6:                                                ; preds = %2, %4
  %7 = phi i8 [ %5, %4 ], [ 1, %2 ]
  store i8 %7, ptr %0, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !28
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !29
  tail call void @__cq_tape_begin(i32 noundef 7) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !30
  br i1 %3, label %8, label %10

8:                                                ; preds = %6
  %9 = load i8, ptr %1, align 1, !tbaa !6
  br label %10

10:                                               ; preds = %6, %8
  %11 = phi i8 [ %9, %8 ], [ 1, %6 ]
  store i8 %11, ptr %0, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !31
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !32
  tail call void @__cq_invert_end() #10
  br i1 %3, label %12, label %14

12:                                               ; preds = %10
  %13 = load i8, ptr %1, align 1, !tbaa !6
  br label %14

14:                                               ; preds = %10, %12
  %15 = phi i8 [ %13, %12 ], [ 1, %10 ]
  %16 = getelementptr inbounds i8, ptr %0, i64 1
  store i8 %15, ptr %16, align 1, !tbaa !6
  %17 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #9
  %18 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %17) #11
  %19 = zext i1 %18 to i32
  ret i32 %19
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kc_overtaken(ptr nocapture noundef %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #9
  %3 = select i1 %2, i8 9, i8 4
  tail call void @__cq_tape_begin(i32 noundef 3) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !33
  %4 = load i8, ptr %0, align 1, !tbaa !6
  store i8 %3, ptr %0, align 1, !tbaa !6
  %5 = add i8 %4, 1
  %6 = getelementptr inbounds i8, ptr %0, i64 1
  store i8 %5, ptr %6, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !34
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !35
  tail call void @__cq_tape_begin(i32 noundef 3) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !36
  %7 = load i8, ptr %0, align 1, !tbaa !6
  store i8 %3, ptr %0, align 1, !tbaa !6
  %8 = add i8 %7, 1
  store i8 %8, ptr %6, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !37
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !38
  tail call void @__cq_invert_end() #10
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #9
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %9) #11
  %11 = zext i1 %10 to i32
  ret i32 %11
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: write) uwtable
define void @put(ptr nocapture noundef writeonly %0, i8 noundef zeroext %1) local_unnamed_addr #5 {
  %3 = mul i8 %1, 3
  %4 = add i8 %3, 1
  store i8 %4, ptr %0, align 1, !tbaa !6
  ret void
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kd_callee(ptr nocapture noundef writeonly %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #9
  %3 = select i1 %2, i8 6, i8 1
  tail call void @__cq_tape_begin(i32 noundef 4) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !39
  tail call void @put(ptr noundef %0, i8 noundef zeroext %3)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !40
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !41
  tail call void @__cq_tape_begin(i32 noundef 4) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !42
  tail call void @put(ptr noundef %0, i8 noundef zeroext %3)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !43
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !44
  tail call void @__cq_invert_end() #10
  %4 = getelementptr inbounds i8, ptr %0, i64 2
  tail call void @put(ptr noundef nonnull %4, i8 noundef zeroext %3)
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #9
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #11
  %7 = zext i1 %6 to i32
  ret i32 %7
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @ke_loop(ptr nocapture noundef writeonly %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #9
  tail call void @__cq_tape_begin(i32 noundef 5) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !45
  %3 = select i1 %2, i32 2, i32 5
  br label %5

4:                                                ; preds = %5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !46
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !47
  tail call void @__cq_tape_begin(i32 noundef 5) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !48
  br label %16

5:                                                ; preds = %1, %5
  %6 = phi i8 [ 0, %1 ], [ %7, %5 ]
  %7 = add i8 %6, 1
  %8 = zext i8 %6 to i64
  %9 = getelementptr inbounds i8, ptr %0, i64 %8
  store i8 %7, ptr %9, align 1, !tbaa !6
  %10 = zext i8 %7 to i32
  %11 = icmp eq i32 %3, %10
  br i1 %11, label %4, label %5, !llvm.loop !49

12:                                               ; preds = %16
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !52
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !53
  tail call void @__cq_invert_end() #10
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #9
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %13) #11
  %15 = zext i1 %14 to i32
  ret i32 %15

16:                                               ; preds = %4, %16
  %17 = phi i8 [ 0, %4 ], [ %18, %16 ]
  %18 = add i8 %17, 1
  %19 = zext i8 %17 to i64
  %20 = getelementptr inbounds i8, ptr %0, i64 %19
  store i8 %18, ptr %20, align 1, !tbaa !6
  %21 = zext i8 %18 to i32
  %22 = icmp eq i32 %3, %21
  br i1 %22, label %12, label %16, !llvm.loop !54
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @ke_addr() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #9
  %2 = select i1 %1, i8 8, i8 2
  tail call void @__cq_tape_begin(i32 noundef 6) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !55
  %3 = select i1 %1, i64 3, i64 1
  %4 = getelementptr inbounds [4 x i8], ptr @arr, i64 0, i64 %3
  store i8 %2, ptr %4, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !56
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !57
  tail call void @__cq_tape_begin(i32 noundef 6) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !58
  store i8 %2, ptr %4, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !59
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !60
  tail call void @__cq_invert_end() #10
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef -1.000000e+00) #9
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #11
  %7 = zext i1 %6 to i32
  ret i32 %7
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kf_mem(ptr noundef %0, ptr noundef %1) local_unnamed_addr #2 {
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #9
  tail call void @__cq_tape_begin(i32 noundef 8) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !61
  br i1 %3, label %4, label %5

4:                                                ; preds = %2
  tail call void @llvm.memcpy.p0.p0.i64(ptr noundef nonnull align 1 dereferenceable(7) %0, ptr noundef nonnull align 1 dereferenceable(7) %1, i64 noundef 7, i1 noundef false) #11
  br label %5

5:                                                ; preds = %4, %2
  %6 = phi i8 [ 3, %4 ], [ 7, %2 ]
  %7 = getelementptr inbounds i8, ptr %1, i64 8
  tail call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(5) %7, i8 noundef %6, i64 noundef 5, i1 noundef false) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !62
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !63
  tail call void @__cq_tape_begin(i32 noundef 8) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !64
  br i1 %3, label %8, label %9

8:                                                ; preds = %5
  tail call void @llvm.memcpy.p0.p0.i64(ptr noundef nonnull align 1 dereferenceable(7) %0, ptr noundef nonnull align 1 dereferenceable(7) %1, i64 noundef 7, i1 noundef false) #11
  br label %9

9:                                                ; preds = %8, %5
  tail call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(5) %7, i8 noundef %6, i64 noundef 5, i1 noundef false) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !65
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !66
  tail call void @__cq_invert_end() #10
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #9
  %11 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %10) #11
  %12 = zext i1 %11 to i32
  ret i32 %12
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kh_init() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FF921FB54442D18) #9
  store i8 9, ptr @cell, align 1, !tbaa !6
  tail call void @__cq_tape_begin(i32 noundef 10) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !67
  tail call void @redo_store(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !68
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !69
  tail call void @__cq_tape_begin(i32 noundef 10) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !70
  tail call void @redo_store(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !71
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !72
  tail call void @__cq_invert_end() #10
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef 0xBFF921FB54442D18) #9
  %3 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #11
  %4 = zext i1 %3 to i32
  ret i32 %4
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(read, argmem: none, inaccessiblemem: none) uwtable
define zeroext i8 @get(i32 noundef %0) local_unnamed_addr #6 {
  %2 = and i32 %0, 3
  %3 = zext nneg i32 %2 to i64
  %4 = getelementptr inbounds [4 x i8], ptr @arr, i64 0, i64 %3
  %5 = load i8, ptr %4, align 1, !tbaa !6
  %6 = add i8 %5, 1
  ret i8 %6
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable
define void @mov() local_unnamed_addr #1 {
  %1 = load i8, ptr getelementptr inbounds (i8, ptr @arr, i64 1), align 1, !tbaa !6
  store i8 %1, ptr @arr, align 1, !tbaa !6
  ret void
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kg_result() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #9
  %2 = select i1 %1, i32 2, i32 1
  tail call void @__cq_tape_begin(i32 noundef 9) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !73
  %3 = tail call zeroext i8 @get(i32 noundef %2)
  tail call void @mov()
  store i8 %3, ptr getelementptr inbounds (i8, ptr @arr, i64 3), align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !74
  tail call void @__cq_tape_end() #10
  tail call void @__cq_invert_begin() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !75
  tail call void @__cq_tape_begin(i32 noundef 9) #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !76
  %4 = tail call zeroext i8 @get(i32 noundef %2)
  tail call void @mov()
  store i8 %4, ptr getelementptr inbounds (i8, ptr @arr, i64 3), align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !77
  tail call void @__cq_tape_end() #10
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #11, !srcloc !78
  tail call void @__cq_invert_end() #10
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef -1.000000e+00) #9
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #11
  %7 = zext i1 %6 to i32
  ret i32 %7
}

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: readwrite)
declare void @llvm.memcpy.p0.p0.i64(ptr noalias nocapture writeonly, ptr noalias nocapture readonly, i64, i1 immarg) #7

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #8

attributes #0 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(write, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: write) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #6 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(read, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #7 = { nocallback nofree nounwind willreturn memory(argmem: readwrite) }
attributes #8 = { nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #9 = { nomerge nounwind }
attributes #10 = { noduplicate nounwind }
attributes #11 = { nounwind }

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
!9 = !{i64 2148533812}
!10 = !{i64 2148533870}
!11 = !{i64 2148533964}
!12 = !{i64 2148534041}
!13 = !{i64 2148534099}
!14 = !{i64 2148534172}
!15 = !{i64 2148537627}
!16 = !{i64 2148537685}
!17 = !{i64 2148537779}
!18 = !{i64 2148537856}
!19 = !{i64 2148537914}
!20 = !{i64 2148537987}
!21 = !{i64 2148541506}
!22 = !{i64 2148541564}
!23 = !{i64 2148541658}
!24 = !{i64 2148541735}
!25 = !{i64 2148541793}
!26 = !{i64 2148541866}
!27 = !{i64 2148545228}
!28 = !{i64 2148545286}
!29 = !{i64 2148545380}
!30 = !{i64 2148545457}
!31 = !{i64 2148545515}
!32 = !{i64 2148545588}
!33 = !{i64 2148548996}
!34 = !{i64 2148549054}
!35 = !{i64 2148549148}
!36 = !{i64 2148549225}
!37 = !{i64 2148549283}
!38 = !{i64 2148549356}
!39 = !{i64 2148552654}
!40 = !{i64 2148552712}
!41 = !{i64 2148552806}
!42 = !{i64 2148552883}
!43 = !{i64 2148552941}
!44 = !{i64 2148553014}
!45 = !{i64 2148556523}
!46 = !{i64 2148556581}
!47 = !{i64 2148556675}
!48 = !{i64 2148556752}
!49 = distinct !{!49, !50, !51}
!50 = !{!"llvm.loop.mustprogress"}
!51 = !{!"llvm.loop.unroll.disable"}
!52 = !{i64 2148556810}
!53 = !{i64 2148556883}
!54 = distinct !{!54, !50, !51}
!55 = !{i64 2148560191}
!56 = !{i64 2148560249}
!57 = !{i64 2148560343}
!58 = !{i64 2148560420}
!59 = !{i64 2148560478}
!60 = !{i64 2148560551}
!61 = !{i64 2148564469}
!62 = !{i64 2148564527}
!63 = !{i64 2148564621}
!64 = !{i64 2148564698}
!65 = !{i64 2148564756}
!66 = !{i64 2148564829}
!67 = !{i64 2148568213}
!68 = !{i64 2148568272}
!69 = !{i64 2148568366}
!70 = !{i64 2148568443}
!71 = !{i64 2148568502}
!72 = !{i64 2148568575}
!73 = !{i64 2148572028}
!74 = !{i64 2148572086}
!75 = !{i64 2148572180}
!76 = !{i64 2148572257}
!77 = !{i64 2148572315}
!78 = !{i64 2148572388}
