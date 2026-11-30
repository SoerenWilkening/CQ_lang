; ModuleID = 'keep.c'
source_filename = "keep.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@cell = local_unnamed_addr global i8 0, align 1
@__cq_k_ke_loop = internal constant i32 3, align 4
@arr = local_unnamed_addr global [4 x i8] zeroinitializer, align 1
@idx = local_unnamed_addr global [4 x i8] c"\01\02\03\00", align 1
@tk = local_unnamed_addr global [4 x i8] c"\04\05\06\07", align 1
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
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FF921FB54442D18) #10
  tail call void @__cq_tape_begin(i32 noundef 1) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !9
  tail call void @redo_store(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !10
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !11
  tail call void @__cq_tape_begin(i32 noundef 1) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !12
  tail call void @redo_store(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !13
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !14
  tail call void @__cq_invert_end() #11
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef 0xBFF921FB54442D18) #10
  %3 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #12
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
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FF921FB54442D18) #10
  tail call void @__cq_tape_begin(i32 noundef 1) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !15
  tail call void @redo_xor(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !16
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !17
  tail call void @__cq_tape_begin(i32 noundef 1) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !18
  tail call void @redo_xor(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !19
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !20
  tail call void @__cq_invert_end() #11
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef 0xBFF921FB54442D18) #10
  %3 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #12
  %4 = zext i1 %3 to i32
  ret i32 %4
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kb_stores(ptr nocapture noundef writeonly %0, ptr nocapture noundef %1) local_unnamed_addr #2 {
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %4 = select i1 %3, i8 7, i8 2
  tail call void @__cq_tape_begin(i32 noundef 2) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !21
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
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !22
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !23
  tail call void @__cq_tape_begin(i32 noundef 2) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !24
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
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !25
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !26
  tail call void @__cq_invert_end() #11
  %15 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #10
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #12
  %17 = zext i1 %16 to i32
  ret i32 %17
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kb_merge(ptr nocapture noundef writeonly %0, ptr nocapture noundef readonly %1) local_unnamed_addr #2 {
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  tail call void @__cq_tape_begin(i32 noundef 7) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !27
  br i1 %3, label %4, label %6

4:                                                ; preds = %2
  %5 = load i8, ptr %1, align 1, !tbaa !6
  br label %6

6:                                                ; preds = %2, %4
  %7 = phi i8 [ %5, %4 ], [ 1, %2 ]
  store i8 %7, ptr %0, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !28
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !29
  tail call void @__cq_tape_begin(i32 noundef 7) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !30
  br i1 %3, label %8, label %10

8:                                                ; preds = %6
  %9 = load i8, ptr %1, align 1, !tbaa !6
  br label %10

10:                                               ; preds = %6, %8
  %11 = phi i8 [ %9, %8 ], [ 1, %6 ]
  store i8 %11, ptr %0, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !31
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !32
  tail call void @__cq_invert_end() #11
  br i1 %3, label %12, label %14

12:                                               ; preds = %10
  %13 = load i8, ptr %1, align 1, !tbaa !6
  br label %14

14:                                               ; preds = %10, %12
  %15 = phi i8 [ %13, %12 ], [ 1, %10 ]
  %16 = getelementptr inbounds i8, ptr %0, i64 1
  store i8 %15, ptr %16, align 1, !tbaa !6
  %17 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #10
  %18 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %17) #12
  %19 = zext i1 %18 to i32
  ret i32 %19
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kc_overtaken(ptr nocapture noundef %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %3 = select i1 %2, i8 9, i8 4
  tail call void @__cq_tape_begin(i32 noundef 3) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !33
  %4 = load i8, ptr %0, align 1, !tbaa !6
  store i8 %3, ptr %0, align 1, !tbaa !6
  %5 = add i8 %4, 1
  %6 = getelementptr inbounds i8, ptr %0, i64 1
  store i8 %5, ptr %6, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !34
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !35
  tail call void @__cq_tape_begin(i32 noundef 3) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !36
  %7 = load i8, ptr %0, align 1, !tbaa !6
  store i8 %3, ptr %0, align 1, !tbaa !6
  %8 = add i8 %7, 1
  store i8 %8, ptr %6, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !37
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !38
  tail call void @__cq_invert_end() #11
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #10
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %9) #12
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
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %3 = select i1 %2, i8 6, i8 1
  tail call void @__cq_tape_begin(i32 noundef 4) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !39
  tail call void @put(ptr noundef %0, i8 noundef zeroext %3)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !40
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !41
  tail call void @__cq_tape_begin(i32 noundef 4) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !42
  tail call void @put(ptr noundef %0, i8 noundef zeroext %3)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !43
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !44
  tail call void @__cq_invert_end() #11
  %4 = getelementptr inbounds i8, ptr %0, i64 2
  tail call void @put(ptr noundef nonnull %4, i8 noundef zeroext %3)
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #10
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #12
  %7 = zext i1 %6 to i32
  ret i32 %7
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @ke_loop(ptr nocapture noundef writeonly %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  tail call void @__cq_tape_begin(i32 noundef 5) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !45
  %3 = select i1 %2, i32 2, i32 5
  br label %5

4:                                                ; preds = %5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !46
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !47
  tail call void @__cq_tape_begin(i32 noundef 5) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !48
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
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !52
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !53
  tail call void @__cq_invert_end() #11
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #10
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %13) #12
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
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %2 = select i1 %1, i8 8, i8 2
  tail call void @__cq_tape_begin(i32 noundef 6) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !55
  %3 = select i1 %1, i64 3, i64 1
  %4 = getelementptr inbounds [4 x i8], ptr @arr, i64 0, i64 %3
  store i8 %2, ptr %4, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !56
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !57
  tail call void @__cq_tape_begin(i32 noundef 6) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !58
  store i8 %2, ptr %4, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !59
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !60
  tail call void @__cq_invert_end() #11
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef -1.000000e+00) #10
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #12
  %7 = zext i1 %6 to i32
  ret i32 %7
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kf_mem(ptr noundef %0, ptr noundef %1) local_unnamed_addr #2 {
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  tail call void @__cq_tape_begin(i32 noundef 8) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !61
  br i1 %3, label %4, label %5

4:                                                ; preds = %2
  tail call void @llvm.memcpy.p0.p0.i64(ptr noundef nonnull align 1 dereferenceable(7) %0, ptr noundef nonnull align 1 dereferenceable(7) %1, i64 noundef 7, i1 noundef false) #12
  br label %5

5:                                                ; preds = %4, %2
  %6 = phi i8 [ 3, %4 ], [ 7, %2 ]
  %7 = getelementptr inbounds i8, ptr %1, i64 8
  tail call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(5) %7, i8 noundef %6, i64 noundef 5, i1 noundef false) #12
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !62
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !63
  tail call void @__cq_tape_begin(i32 noundef 8) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !64
  br i1 %3, label %8, label %9

8:                                                ; preds = %5
  tail call void @llvm.memcpy.p0.p0.i64(ptr noundef nonnull align 1 dereferenceable(7) %0, ptr noundef nonnull align 1 dereferenceable(7) %1, i64 noundef 7, i1 noundef false) #12
  br label %9

9:                                                ; preds = %8, %5
  tail call void @llvm.memset.p0.i64(ptr noundef nonnull align 1 dereferenceable(5) %7, i8 noundef %6, i64 noundef 5, i1 noundef false) #12
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !65
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !66
  tail call void @__cq_invert_end() #11
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #10
  %11 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %10) #12
  %12 = zext i1 %11 to i32
  ret i32 %12
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kh_init() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x3FF921FB54442D18) #10
  store i8 9, ptr @cell, align 1, !tbaa !6
  tail call void @__cq_tape_begin(i32 noundef 10) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !67
  tail call void @redo_store(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !68
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !69
  tail call void @__cq_tape_begin(i32 noundef 10) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !70
  tail call void @redo_store(i1 noundef zeroext %1)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !71
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !72
  tail call void @__cq_invert_end() #11
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef 0xBFF921FB54442D18) #10
  %3 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %2) #12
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
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %2 = select i1 %1, i32 2, i32 1
  tail call void @__cq_tape_begin(i32 noundef 9) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !73
  %3 = tail call zeroext i8 @get(i32 noundef %2)
  tail call void @mov()
  store i8 %3, ptr getelementptr inbounds (i8, ptr @arr, i64 3), align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !74
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !75
  tail call void @__cq_tape_begin(i32 noundef 9) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !76
  %4 = tail call zeroext i8 @get(i32 noundef %2)
  tail call void @mov()
  store i8 %4, ptr getelementptr inbounds (i8, ptr @arr, i64 3), align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !77
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !78
  tail call void @__cq_invert_end() #11
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef -1.000000e+00) #10
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #12
  %7 = zext i1 %6 to i32
  ret i32 %7
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kh_loadstore(ptr nocapture noundef writeonly %0, ptr nocapture noundef writeonly %1) local_unnamed_addr #2 {
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %4 = select i1 %3, i8 3, i8 7
  tail call void @__cq_tape_begin(i32 noundef 10) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !79
  store i8 %4, ptr %1, align 1, !tbaa !6
  store i8 %4, ptr %0, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !80
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !81
  tail call void @__cq_tape_begin(i32 noundef 10) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !82
  store i8 %4, ptr %1, align 1, !tbaa !6
  store i8 %4, ptr %0, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !83
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !84
  tail call void @__cq_invert_end() #11
  %5 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #10
  %6 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %5) #12
  %7 = zext i1 %6 to i32
  ret i32 %7
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @ki_paths(ptr nocapture noundef writeonly %0, ptr nocapture noundef writeonly %1, i32 noundef %2) local_unnamed_addr #2 {
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %5 = select i1 %4, i8 3, i8 7
  tail call void @__cq_tape_begin(i32 noundef 11) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !85
  store i8 %5, ptr %0, align 1, !tbaa !6
  %6 = icmp eq i32 %2, 0
  br i1 %6, label %9, label %7

7:                                                ; preds = %3
  store i8 1, ptr %1, align 1, !tbaa !6
  %8 = getelementptr inbounds i8, ptr %1, i64 1
  store i8 %5, ptr %8, align 1, !tbaa !6
  br label %9

9:                                                ; preds = %7, %3
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !86
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !87
  tail call void @__cq_tape_begin(i32 noundef 11) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !88
  store i8 %5, ptr %0, align 1, !tbaa !6
  br i1 %6, label %12, label %10

10:                                               ; preds = %9
  store i8 1, ptr %1, align 1, !tbaa !6
  %11 = getelementptr inbounds i8, ptr %1, i64 1
  store i8 %5, ptr %11, align 1, !tbaa !6
  br label %12

12:                                               ; preds = %10, %9
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !89
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !90
  tail call void @__cq_invert_end() #11
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %4, double noundef -1.000000e+00) #10
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %13) #12
  %15 = zext i1 %14 to i32
  ret i32 %15
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kj_addrload() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %2 = select i1 %1, i8 8, i8 2
  tail call void @__cq_tape_begin(i32 noundef 12) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !91
  %3 = select i1 %1, i64 2, i64 1
  %4 = getelementptr inbounds [4 x i8], ptr @idx, i64 0, i64 %3
  %5 = load i8, ptr %4, align 1, !tbaa !6
  %6 = and i8 %5, 3
  %7 = zext nneg i8 %6 to i64
  %8 = getelementptr inbounds [4 x i8], ptr @arr, i64 0, i64 %7
  store i8 %2, ptr %8, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !92
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !93
  tail call void @__cq_tape_begin(i32 noundef 12) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !94
  %9 = load i8, ptr %4, align 1, !tbaa !6
  %10 = and i8 %9, 3
  %11 = zext nneg i8 %10 to i64
  %12 = getelementptr inbounds [4 x i8], ptr @arr, i64 0, i64 %11
  store i8 %2, ptr %12, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !95
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !96
  tail call void @__cq_invert_end() #11
  %13 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef -1.000000e+00) #10
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %13) #12
  %15 = zext i1 %14 to i32
  ret i32 %15
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kk_classloop(ptr nocapture noundef %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %3 = select i1 %2, i8 3, i8 7
  tail call void @__cq_tape_begin(i32 noundef 13) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !97
  br label %5

4:                                                ; preds = %5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !98
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !99
  tail call void @__cq_tape_begin(i32 noundef 13) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !100
  br label %18

5:                                                ; preds = %1, %5
  %6 = phi i64 [ 0, %1 ], [ %7, %5 ]
  %7 = add nuw nsw i64 %6, 1
  %8 = getelementptr inbounds i8, ptr %0, i64 %7
  %9 = load i8, ptr %8, align 1, !tbaa !6
  %10 = shl i8 %9, 1
  %11 = add i8 %10, %3
  %12 = getelementptr inbounds i8, ptr %0, i64 %6
  store i8 %11, ptr %12, align 1, !tbaa !6
  %13 = icmp eq i64 %7, 3
  br i1 %13, label %4, label %5, !llvm.loop !101

14:                                               ; preds = %18
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !102
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !103
  tail call void @__cq_invert_end() #11
  %15 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #10
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #12
  %17 = zext i1 %16 to i32
  ret i32 %17

18:                                               ; preds = %4, %18
  %19 = phi i64 [ 0, %4 ], [ %20, %18 ]
  %20 = add nuw nsw i64 %19, 1
  %21 = getelementptr inbounds i8, ptr %0, i64 %20
  %22 = load i8, ptr %21, align 1, !tbaa !6
  %23 = shl i8 %22, 1
  %24 = add i8 %23, %3
  %25 = getelementptr inbounds i8, ptr %0, i64 %19
  store i8 %24, ptr %25, align 1, !tbaa !6
  %26 = icmp eq i64 %20, 3
  br i1 %26, label %14, label %18, !llvm.loop !104
}

; Function Attrs: nofree noinline nosync nounwind ssp memory(argmem: write) uwtable
define void @rec(ptr nocapture noundef writeonly %0, i32 noundef %1) local_unnamed_addr #7 {
  br label %3

3:                                                ; preds = %6, %2
  %4 = phi i32 [ %1, %2 ], [ %11, %6 ]
  %5 = icmp eq i32 %4, 0
  br i1 %5, label %12, label %6

6:                                                ; preds = %3
  %7 = trunc i32 %4 to i8
  %8 = and i32 %4, 3
  %9 = zext nneg i32 %8 to i64
  %10 = getelementptr inbounds i8, ptr %0, i64 %9
  store i8 %7, ptr %10, align 1, !tbaa !6
  %11 = add i32 %4, -1
  br label %3

12:                                               ; preds = %3
  ret void
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kl_rec(ptr nocapture noundef writeonly %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %3 = select i1 %2, i32 2, i32 3
  tail call void @__cq_tape_begin(i32 noundef 14) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !105
  tail call void @rec(ptr noundef %0, i32 noundef %3)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !106
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !107
  tail call void @__cq_tape_begin(i32 noundef 14) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !108
  tail call void @rec(ptr noundef %0, i32 noundef %3)
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !109
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !110
  tail call void @__cq_invert_end() #11
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #10
  %5 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %4) #12
  %6 = zext i1 %5 to i32
  ret i32 %6
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @km_merge(ptr nocapture noundef %0, ptr nocapture noundef writeonly %1) local_unnamed_addr #2 {
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  tail call void @__cq_tape_begin(i32 noundef 15) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !111
  br i1 %3, label %4, label %6

4:                                                ; preds = %2
  %5 = load i8, ptr %0, align 1, !tbaa !6
  store i8 0, ptr %0, align 1, !tbaa !6
  br label %6

6:                                                ; preds = %2, %4
  %7 = phi i8 [ %5, %4 ], [ 1, %2 ]
  store i8 %7, ptr %1, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !112
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !113
  tail call void @__cq_tape_begin(i32 noundef 15) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !114
  br i1 %3, label %8, label %10

8:                                                ; preds = %6
  %9 = load i8, ptr %0, align 1, !tbaa !6
  store i8 0, ptr %0, align 1, !tbaa !6
  br label %10

10:                                               ; preds = %6, %8
  %11 = phi i8 [ %9, %8 ], [ 1, %6 ]
  store i8 %11, ptr %1, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !115
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !116
  tail call void @__cq_invert_end() #11
  %12 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef -1.000000e+00) #10
  %13 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %12) #12
  %14 = zext i1 %13 to i32
  ret i32 %14
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable
define zeroext i8 @take(i32 noundef %0) local_unnamed_addr #1 {
  %2 = and i32 %0, 3
  %3 = zext nneg i32 %2 to i64
  %4 = getelementptr inbounds [4 x i8], ptr @tk, i64 0, i64 %3
  %5 = load i8, ptr %4, align 1, !tbaa !6
  store i8 0, ptr %4, align 1, !tbaa !6
  ret i8 %5
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kn_notwin() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %2 = select i1 %1, i32 2, i32 1
  tail call void @__cq_tape_begin(i32 noundef 16) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !117
  %3 = tail call zeroext i8 @take(i32 noundef %2)
  %4 = add nuw nsw i32 %2, 1
  %5 = and i32 %4, 3
  %6 = zext nneg i32 %5 to i64
  %7 = getelementptr inbounds [4 x i8], ptr @tk, i64 0, i64 %6
  store i8 %3, ptr %7, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !118
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !119
  tail call void @__cq_tape_begin(i32 noundef 16) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !120
  %8 = tail call zeroext i8 @take(i32 noundef %2)
  store i8 %8, ptr %7, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !121
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !122
  tail call void @__cq_invert_end() #11
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef -1.000000e+00) #10
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %9) #12
  %11 = zext i1 %10 to i32
  ret i32 %11
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @ko_loopcall(ptr nocapture noundef writeonly %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %3 = select i1 %2, i32 2, i32 1
  tail call void @__cq_tape_begin(i32 noundef 17) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !123
  br label %5

4:                                                ; preds = %5
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !124
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !125
  tail call void @__cq_tape_begin(i32 noundef 17) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !126
  br label %17

5:                                                ; preds = %1, %5
  %6 = phi i64 [ 0, %1 ], [ %11, %5 ]
  %7 = trunc i64 %6 to i32
  %8 = add i32 %3, %7
  %9 = tail call zeroext i8 @get(i32 noundef %8)
  %10 = getelementptr inbounds i8, ptr %0, i64 %6
  store i8 %9, ptr %10, align 1, !tbaa !6
  %11 = add nuw nsw i64 %6, 1
  %12 = icmp eq i64 %11, 3
  br i1 %12, label %4, label %5, !llvm.loop !127

13:                                               ; preds = %17
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !128
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !129
  tail call void @__cq_invert_end() #11
  %14 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #10
  %15 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %14) #12
  %16 = zext i1 %15 to i32
  ret i32 %16

17:                                               ; preds = %4, %17
  %18 = phi i64 [ 0, %4 ], [ %23, %17 ]
  %19 = trunc i64 %18 to i32
  %20 = add i32 %3, %19
  %21 = tail call zeroext i8 @get(i32 noundef %20)
  %22 = getelementptr inbounds i8, ptr %0, i64 %18
  store i8 %21, ptr %22, align 1, !tbaa !6
  %23 = add nuw nsw i64 %18, 1
  %24 = icmp eq i64 %23, 3
  br i1 %24, label %13, label %17, !llvm.loop !130
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kp_memmove(ptr noundef %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  tail call void @__cq_tape_begin(i32 noundef 18) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !131
  br i1 %2, label %3, label %5

3:                                                ; preds = %1
  %4 = getelementptr inbounds i8, ptr %0, i64 1
  tail call void @llvm.memmove.p0.p0.i64(ptr noundef nonnull align 1 dereferenceable(5) %4, ptr noundef nonnull align 1 dereferenceable(5) %0, i64 noundef 5, i1 noundef false) #12
  br label %5

5:                                                ; preds = %1, %3
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !132
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !133
  tail call void @__cq_tape_begin(i32 noundef 18) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !134
  br i1 %2, label %6, label %8

6:                                                ; preds = %5
  %7 = getelementptr inbounds i8, ptr %0, i64 1
  tail call void @llvm.memmove.p0.p0.i64(ptr noundef nonnull align 1 dereferenceable(5) %7, ptr noundef nonnull align 1 dereferenceable(5) %0, i64 noundef 5, i1 noundef false) #12
  br label %8

8:                                                ; preds = %5, %6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !135
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !136
  tail call void @__cq_invert_end() #11
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #10
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %9) #12
  %11 = zext i1 %10 to i32
  ret i32 %11
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kq_reg(ptr nocapture noundef %0) local_unnamed_addr #2 {
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %3 = select i1 %2, i8 3, i8 7
  tail call void @__cq_tape_begin(i32 noundef 19) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !137
  %4 = load i8, ptr %0, align 1, !tbaa !6
  %5 = add i8 %4, %3
  %6 = getelementptr inbounds i8, ptr %0, i64 1
  store i8 %3, ptr %6, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !138
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !139
  tail call void @__cq_tape_begin(i32 noundef 19) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !140
  %7 = load i8, ptr %0, align 1, !tbaa !6
  %8 = add i8 %7, %5
  store i8 %5, ptr %6, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !141
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !142
  tail call void @__cq_invert_end() #11
  %9 = getelementptr inbounds i8, ptr %0, i64 2
  store i8 %8, ptr %9, align 1, !tbaa !6
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %2, double noundef -1.000000e+00) #10
  %11 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %10) #12
  %12 = zext i1 %11 to i32
  ret i32 %12
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable
define zeroext i8 @bump(i32 noundef %0) local_unnamed_addr #1 {
  %2 = and i32 %0, 3
  %3 = zext nneg i32 %2 to i64
  %4 = getelementptr inbounds [4 x i8], ptr @tk, i64 0, i64 %3
  %5 = load i8, ptr %4, align 1, !tbaa !6
  store i8 1, ptr %4, align 1, !tbaa !6
  %6 = trunc i32 %0 to i8
  %7 = mul i8 %6, 3
  %8 = add i8 %5, %7
  ret i8 %8
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 2) i32 @kr_image() local_unnamed_addr #2 {
  %1 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 1.000000e+00) #10
  %2 = select i1 %1, i32 2, i32 1
  tail call void @__cq_tape_begin(i32 noundef 20) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !143
  %3 = tail call zeroext i8 @bump(i32 noundef %2)
  %4 = add nuw nsw i32 %2, 1
  %5 = and i32 %4, 3
  %6 = zext nneg i32 %5 to i64
  %7 = getelementptr inbounds [4 x i8], ptr @tk, i64 0, i64 %6
  store i8 %3, ptr %7, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !144
  tail call void @__cq_tape_end() #11
  tail call void @__cq_invert_begin() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !145
  tail call void @__cq_tape_begin(i32 noundef 20) #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !146
  %8 = tail call zeroext i8 @bump(i32 noundef %2)
  store i8 %8, ptr %7, align 1, !tbaa !6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !147
  tail call void @__cq_tape_end() #11
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #12, !srcloc !148
  tail call void @__cq_invert_end() #11
  %9 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %1, double noundef -1.000000e+00) #10
  %10 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %9) #12
  %11 = zext i1 %10 to i32
  ret i32 %11
}

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: readwrite)
declare void @llvm.memcpy.p0.p0.i64(ptr noalias nocapture writeonly, ptr noalias nocapture readonly, i64, i1 immarg) #8

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #9

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: readwrite)
declare void @llvm.memmove.p0.p0.i64(ptr nocapture writeonly, ptr nocapture readonly, i64, i1 immarg) #8

attributes #0 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(write, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(readwrite, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #2 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: write) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #6 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(read, argmem: none, inaccessiblemem: none) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #7 = { nofree noinline nosync nounwind ssp memory(argmem: write) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #8 = { nocallback nofree nounwind willreturn memory(argmem: readwrite) }
attributes #9 = { nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #10 = { nomerge nounwind }
attributes #11 = { noduplicate nounwind }
attributes #12 = { nounwind }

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
!9 = !{i64 2148537793}
!10 = !{i64 2148537851}
!11 = !{i64 2148537945}
!12 = !{i64 2148538022}
!13 = !{i64 2148538080}
!14 = !{i64 2148538153}
!15 = !{i64 2148541608}
!16 = !{i64 2148541666}
!17 = !{i64 2148541760}
!18 = !{i64 2148541837}
!19 = !{i64 2148541895}
!20 = !{i64 2148541968}
!21 = !{i64 2148545487}
!22 = !{i64 2148545545}
!23 = !{i64 2148545639}
!24 = !{i64 2148545716}
!25 = !{i64 2148545774}
!26 = !{i64 2148545847}
!27 = !{i64 2148549209}
!28 = !{i64 2148549267}
!29 = !{i64 2148549361}
!30 = !{i64 2148549438}
!31 = !{i64 2148549496}
!32 = !{i64 2148549569}
!33 = !{i64 2148552977}
!34 = !{i64 2148553035}
!35 = !{i64 2148553129}
!36 = !{i64 2148553206}
!37 = !{i64 2148553264}
!38 = !{i64 2148553337}
!39 = !{i64 2148556635}
!40 = !{i64 2148556693}
!41 = !{i64 2148556787}
!42 = !{i64 2148556864}
!43 = !{i64 2148556922}
!44 = !{i64 2148556995}
!45 = !{i64 2148560504}
!46 = !{i64 2148560562}
!47 = !{i64 2148560656}
!48 = !{i64 2148560733}
!49 = distinct !{!49, !50, !51}
!50 = !{!"llvm.loop.mustprogress"}
!51 = !{!"llvm.loop.unroll.disable"}
!52 = !{i64 2148560791}
!53 = !{i64 2148560864}
!54 = distinct !{!54, !50, !51}
!55 = !{i64 2148564172}
!56 = !{i64 2148564230}
!57 = !{i64 2148564324}
!58 = !{i64 2148564401}
!59 = !{i64 2148564459}
!60 = !{i64 2148564532}
!61 = !{i64 2148568450}
!62 = !{i64 2148568508}
!63 = !{i64 2148568602}
!64 = !{i64 2148568679}
!65 = !{i64 2148568737}
!66 = !{i64 2148568810}
!67 = !{i64 2148572194}
!68 = !{i64 2148572253}
!69 = !{i64 2148572347}
!70 = !{i64 2148572424}
!71 = !{i64 2148572483}
!72 = !{i64 2148572556}
!73 = !{i64 2148576009}
!74 = !{i64 2148576067}
!75 = !{i64 2148576161}
!76 = !{i64 2148576238}
!77 = !{i64 2148576296}
!78 = !{i64 2148576369}
!79 = !{i64 2148579733}
!80 = !{i64 2148579792}
!81 = !{i64 2148579886}
!82 = !{i64 2148579963}
!83 = !{i64 2148580022}
!84 = !{i64 2148580095}
!85 = !{i64 2148583501}
!86 = !{i64 2148583560}
!87 = !{i64 2148583654}
!88 = !{i64 2148583731}
!89 = !{i64 2148583790}
!90 = !{i64 2148583863}
!91 = !{i64 2148587191}
!92 = !{i64 2148587250}
!93 = !{i64 2148587344}
!94 = !{i64 2148587421}
!95 = !{i64 2148587480}
!96 = !{i64 2148587553}
!97 = !{i64 2148590981}
!98 = !{i64 2148591040}
!99 = !{i64 2148591134}
!100 = !{i64 2148591211}
!101 = distinct !{!101, !50, !51}
!102 = !{i64 2148591270}
!103 = !{i64 2148591343}
!104 = distinct !{!104, !50, !51}
!105 = !{i64 2148594643}
!106 = !{i64 2148594702}
!107 = !{i64 2148594796}
!108 = !{i64 2148594873}
!109 = !{i64 2148594932}
!110 = !{i64 2148595005}
!111 = !{i64 2148598421}
!112 = !{i64 2148598480}
!113 = !{i64 2148598574}
!114 = !{i64 2148598651}
!115 = !{i64 2148598710}
!116 = !{i64 2148598783}
!117 = !{i64 2148602167}
!118 = !{i64 2148602226}
!119 = !{i64 2148602320}
!120 = !{i64 2148602397}
!121 = !{i64 2148602456}
!122 = !{i64 2148602529}
!123 = !{i64 2148605911}
!124 = !{i64 2148605970}
!125 = !{i64 2148606064}
!126 = !{i64 2148606141}
!127 = distinct !{!127, !50, !51}
!128 = !{i64 2148606200}
!129 = !{i64 2148606273}
!130 = distinct !{!130, !50, !51}
!131 = !{i64 2148609904}
!132 = !{i64 2148609963}
!133 = !{i64 2148610057}
!134 = !{i64 2148610134}
!135 = !{i64 2148610193}
!136 = !{i64 2148610266}
!137 = !{i64 2148613674}
!138 = !{i64 2148613733}
!139 = !{i64 2148613827}
!140 = !{i64 2148613904}
!141 = !{i64 2148613963}
!142 = !{i64 2148614036}
!143 = !{i64 2148617420}
!144 = !{i64 2148617479}
!145 = !{i64 2148617573}
!146 = !{i64 2148617650}
!147 = !{i64 2148617709}
!148 = !{i64 2148617782}
