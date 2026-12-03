; ModuleID = 'cell.c'
source_filename = "cell.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@TH = internal unnamed_addr constant [4 x double] [double 3.000000e-01, double 5.000000e-01, double 0x3FE6666666666666, double 9.000000e-01], align 16
@G = local_unnamed_addr global [2 x i8] zeroinitializer, align 1
@GA = global i32 0, align 4
@GB = global i32 0, align 4
@P = local_unnamed_addr global [2 x ptr] zeroinitializer, align 16
@L = local_unnamed_addr global [2 x i64] zeroinitializer, align 16

; Function Attrs: nounwind ssp uwtable
define i32 @ce_inplace(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %2) #6
  store i32 0, ptr %2, align 4
  br label %3

3:                                                ; preds = %1, %3
  %4 = phi i64 [ 0, %1 ], [ %12, %3 ]
  %5 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %4
  %6 = load i8, ptr %5, align 1, !tbaa !6, !range !10, !noundef !11
  %7 = trunc nuw i8 %6 to i1
  %8 = getelementptr inbounds [4 x double], ptr @TH, i64 0, i64 %4
  %9 = load double, ptr %8, align 8, !tbaa !12
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef %9) #7
  %11 = zext i1 %10 to i8
  store i8 %11, ptr %5, align 1, !tbaa !6
  %12 = add nuw nsw i64 %4, 1
  %13 = icmp eq i64 %12, 4
  br i1 %13, label %15, label %3, !llvm.loop !14

14:                                               ; preds = %15
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %2) #6
  ret i32 %23

15:                                               ; preds = %3, %15
  %16 = phi i64 [ %24, %15 ], [ 0, %3 ]
  %17 = phi i32 [ %23, %15 ], [ 0, %3 ]
  %18 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %16
  %19 = load i8, ptr %18, align 1, !tbaa !6, !range !10, !noundef !11
  %20 = trunc nuw i8 %19 to i1
  %21 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %20) #6
  %22 = zext i1 %21 to i32
  %23 = add nuw nsw i32 %17, %22
  %24 = add nuw nsw i64 %16, 1
  %25 = icmp eq i64 %24, 4
  br i1 %25, label %14, label %15, !llvm.loop !17
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define i32 @ce_add(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i32], align 8
  %3 = and i32 %0, 15
  %4 = tail call i32 @cq_theta_ui32(i32 noundef %3, double noundef 2.500000e-01) #7
  call void @llvm.lifetime.start.p0(i64 8, ptr nonnull %2) #6
  store i64 21474836483, ptr %2, align 8
  %5 = lshr i32 %0, 4
  %6 = and i32 %5, 1
  %7 = zext nneg i32 %6 to i64
  %8 = getelementptr inbounds [2 x i32], ptr %2, i64 0, i64 %7
  %9 = load i32, ptr %8, align 4, !tbaa !18
  %10 = add i32 %9, %4
  %11 = xor i32 %10, 6
  store i32 %11, ptr %8, align 4, !tbaa !18
  %12 = tail call i32 @cq_measure_ui32(i32 noundef %4) #6
  %13 = load i32, ptr %2, align 8, !tbaa !18
  %14 = tail call i32 @cq_measure_ui32(i32 noundef %13) #6
  %15 = add nsw i32 %14, %12
  %16 = getelementptr inbounds i8, ptr %2, i64 4
  %17 = load i32, ptr %16, align 4, !tbaa !18
  %18 = tail call i32 @cq_measure_ui32(i32 noundef %17) #6
  %19 = add nsw i32 %15, %18
  call void @llvm.lifetime.end.p0(i64 8, ptr nonnull %2) #6
  ret i32 %19
}

declare i32 @cq_theta_ui32(i32 noundef, double noundef) local_unnamed_addr #2

declare i32 @cq_measure_ui32(i32 noundef) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define i32 @ce_pred(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 2
  %3 = alloca [2 x i32], align 8
  %4 = and i32 %0, 3
  %5 = tail call i32 @cq_theta_ui32(i32 noundef %4, double noundef 2.500000e-01) #7
  %6 = and i32 %0, 4
  %7 = icmp ne i32 %6, 0
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef 2.500000e-01) #7
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #6
  store i16 0, ptr %2, align 2
  call void @llvm.lifetime.start.p0(i64 8, ptr nonnull %3) #6
  store i64 8589934593, ptr %3, align 8
  br i1 %8, label %9, label %21

9:                                                ; preds = %1
  %10 = lshr i32 %0, 3
  %11 = and i32 %10, 1
  %12 = zext nneg i32 %11 to i64
  %13 = getelementptr inbounds [2 x i8], ptr %2, i64 0, i64 %12
  %14 = load i8, ptr %13, align 1, !tbaa !6, !range !10, !noundef !11
  %15 = trunc nuw i8 %14 to i1
  %16 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %15, double noundef 5.000000e-01) #7
  %17 = zext i1 %16 to i8
  store i8 %17, ptr %13, align 1, !tbaa !6
  %18 = getelementptr inbounds [2 x i32], ptr %3, i64 0, i64 %12
  %19 = load i32, ptr %18, align 4, !tbaa !18
  %20 = add i32 %19, %5
  store i32 %20, ptr %18, align 4, !tbaa !18
  br label %21

21:                                               ; preds = %9, %1
  %22 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %8) #6
  %23 = zext i1 %22 to i32
  %24 = tail call i32 @cq_measure_ui32(i32 noundef %5) #6
  %25 = add nsw i32 %24, %23
  %26 = load i8, ptr %2, align 2, !tbaa !6, !range !10, !noundef !11
  %27 = trunc nuw i8 %26 to i1
  %28 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %27) #6
  %29 = zext i1 %28 to i32
  %30 = add nsw i32 %25, %29
  %31 = getelementptr inbounds i8, ptr %2, i64 1
  %32 = load i8, ptr %31, align 1, !tbaa !6, !range !10, !noundef !11
  %33 = trunc nuw i8 %32 to i1
  %34 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %33) #6
  %35 = zext i1 %34 to i32
  %36 = add nsw i32 %30, %35
  %37 = load i32, ptr %3, align 8, !tbaa !18
  %38 = tail call i32 @cq_measure_ui32(i32 noundef %37) #6
  %39 = add nsw i32 %36, %38
  %40 = getelementptr inbounds i8, ptr %3, i64 4
  %41 = load i32, ptr %40, align 4, !tbaa !18
  %42 = tail call i32 @cq_measure_ui32(i32 noundef %41) #6
  %43 = add nsw i32 %39, %42
  call void @llvm.lifetime.end.p0(i64 8, ptr nonnull %3) #6
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #6
  ret i32 %43
}

; Function Attrs: nounwind ssp uwtable
define i32 @ce_load(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %2) #6
  store i32 0, ptr %2, align 4
  br label %15

3:                                                ; preds = %15
  %4 = and i32 %0, 3
  %5 = zext nneg i32 %4 to i64
  %6 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %5
  %7 = load i8, ptr %6, align 1, !tbaa !6, !range !10, !noundef !11
  %8 = add i32 %0, 1
  %9 = and i32 %8, 3
  %10 = zext nneg i32 %9 to i64
  %11 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %10
  %12 = load i8, ptr %11, align 1, !tbaa !6, !range !10, !noundef !11
  %13 = icmp eq i8 %7, %12
  br i1 %13, label %14, label %26

14:                                               ; preds = %26, %3
  br label %28

15:                                               ; preds = %1, %15
  %16 = phi i64 [ 0, %1 ], [ %24, %15 ]
  %17 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %16
  %18 = load i8, ptr %17, align 1, !tbaa !6, !range !10, !noundef !11
  %19 = trunc nuw i8 %18 to i1
  %20 = getelementptr inbounds [4 x double], ptr @TH, i64 0, i64 %16
  %21 = load double, ptr %20, align 8, !tbaa !12
  %22 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %19, double noundef %21) #7
  %23 = zext i1 %22 to i8
  store i8 %23, ptr %17, align 1, !tbaa !6
  %24 = add nuw nsw i64 %16, 1
  %25 = icmp eq i64 %24, 4
  br i1 %25, label %3, label %15, !llvm.loop !20

26:                                               ; preds = %3
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #6
  br label %14

27:                                               ; preds = %28
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %2) #6
  ret i32 %36

28:                                               ; preds = %14, %28
  %29 = phi i64 [ %37, %28 ], [ 0, %14 ]
  %30 = phi i32 [ %36, %28 ], [ 0, %14 ]
  %31 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %29
  %32 = load i8, ptr %31, align 1, !tbaa !6, !range !10, !noundef !11
  %33 = trunc nuw i8 %32 to i1
  %34 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %33) #6
  %35 = zext i1 %34 to i32
  %36 = add nuw nsw i32 %30, %35
  %37 = add nuw nsw i64 %29, 1
  %38 = icmp eq i64 %37, 4
  br i1 %38, label %27, label %28, !llvm.loop !21
}

declare void @cq_phi(double noundef) local_unnamed_addr #2

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 3) i32 @ce_stale(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [2 x i8], align 2
  call void @llvm.lifetime.start.p0(i64 2, ptr nonnull %2) #6
  store i16 0, ptr %2, align 2
  %3 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 5.000000e-01) #7
  %4 = zext i1 %3 to i8
  store i8 %4, ptr %2, align 2, !tbaa !6
  %5 = and i32 %0, 1
  %6 = zext nneg i32 %5 to i64
  %7 = getelementptr inbounds [2 x i8], ptr %2, i64 0, i64 %6
  %8 = load i8, ptr %7, align 1, !tbaa !6, !range !10, !noundef !11
  %9 = trunc nuw i8 %8 to i1
  %10 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %9, double noundef 0x3FE6666666666666) #7
  %11 = zext i1 %10 to i8
  store i8 %11, ptr %7, align 1, !tbaa !6
  br i1 %9, label %12, label %13

12:                                               ; preds = %1
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #6
  br label %13

13:                                               ; preds = %12, %1
  %14 = load i8, ptr %2, align 2, !tbaa !6, !range !10, !noundef !11
  %15 = trunc nuw i8 %14 to i1
  %16 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %15) #6
  %17 = zext i1 %16 to i32
  %18 = getelementptr inbounds i8, ptr %2, i64 1
  %19 = load i8, ptr %18, align 1, !tbaa !6, !range !10, !noundef !11
  %20 = trunc nuw i8 %19 to i1
  %21 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %20) #6
  %22 = zext i1 %21 to i32
  %23 = add nuw nsw i32 %22, %17
  call void @llvm.lifetime.end.p0(i64 2, ptr nonnull %2) #6
  ret i32 %23
}

; Function Attrs: nounwind ssp uwtable
define range(i32 0, 3) i32 @ce_store(i32 noundef %0) local_unnamed_addr #0 {
  store i8 0, ptr @G, align 1, !tbaa !6
  store i8 0, ptr getelementptr inbounds (i8, ptr @G, i64 1), align 1, !tbaa !6
  %2 = and i32 %0, 1
  %3 = zext nneg i32 %2 to i64
  %4 = getelementptr inbounds [2 x i8], ptr @G, i64 0, i64 %3
  %5 = load i8, ptr %4, align 1, !tbaa !6, !range !10, !noundef !11
  %6 = trunc nuw i8 %5 to i1
  %7 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %6, double noundef 5.000000e-01) #7
  %8 = zext i1 %7 to i8
  store i8 %8, ptr %4, align 1, !tbaa !6
  %9 = xor i32 %2, 1
  %10 = zext nneg i32 %9 to i64
  %11 = getelementptr inbounds [2 x i8], ptr @G, i64 0, i64 %10
  store i8 %8, ptr %11, align 1, !tbaa !6
  %12 = load i8, ptr @G, align 1, !tbaa !6, !range !10, !noundef !11
  %13 = trunc nuw i8 %12 to i1
  %14 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %13) #6
  %15 = zext i1 %14 to i32
  %16 = load i8, ptr getelementptr inbounds (i8, ptr @G, i64 1), align 1, !tbaa !6, !range !10, !noundef !11
  %17 = trunc nuw i8 %16 to i1
  %18 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %17) #6
  %19 = zext i1 %18 to i32
  %20 = add nuw nsw i32 %19, %15
  ret i32 %20
}

; Function Attrs: nounwind ssp uwtable
define i32 @ce_invert(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %2) #6
  store i32 0, ptr %2, align 4
  tail call void @__cq_invert_begin() #8
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !22
  br label %4

3:                                                ; preds = %4
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #6, !srcloc !23
  tail call void @__cq_invert_end() #8
  br label %16

4:                                                ; preds = %1, %4
  %5 = phi i64 [ 0, %1 ], [ %13, %4 ]
  %6 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %5
  %7 = load i8, ptr %6, align 1, !tbaa !6, !range !10, !noundef !11
  %8 = trunc nuw i8 %7 to i1
  %9 = getelementptr inbounds [4 x double], ptr @TH, i64 0, i64 %5
  %10 = load double, ptr %9, align 8, !tbaa !12
  %11 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %8, double noundef %10) #7
  %12 = zext i1 %11 to i8
  store i8 %12, ptr %6, align 1, !tbaa !6
  %13 = add nuw nsw i64 %5, 1
  %14 = icmp eq i64 %13, 4
  br i1 %14, label %3, label %4, !llvm.loop !24

15:                                               ; preds = %16
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %2) #6
  ret i32 %24

16:                                               ; preds = %3, %16
  %17 = phi i64 [ 0, %3 ], [ %25, %16 ]
  %18 = phi i32 [ 0, %3 ], [ %24, %16 ]
  %19 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %17
  %20 = load i8, ptr %19, align 1, !tbaa !6, !range !10, !noundef !11
  %21 = trunc nuw i8 %20 to i1
  %22 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %21) #6
  %23 = zext i1 %22 to i32
  %24 = add nuw nsw i32 %18, %23
  %25 = add nuw nsw i64 %17, 1
  %26 = icmp eq i64 %25, 4
  br i1 %26, label %15, label %16, !llvm.loop !25
}

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

; Function Attrs: nounwind ssp uwtable
define i32 @ce_callee(i32 noundef %0) local_unnamed_addr #0 {
  %2 = alloca [4 x i8], align 4
  call void @llvm.lifetime.start.p0(i64 4, ptr nonnull %2) #6
  store i32 0, ptr %2, align 4
  br label %7

3:                                                ; preds = %7
  %4 = and i32 %0, 1
  %5 = icmp ne i32 %4, 0
  %6 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %5, double noundef 2.500000e-01) #7
  br i1 %6, label %14, label %17

7:                                                ; preds = %1, %7
  %8 = phi i64 [ 0, %1 ], [ %12, %7 ]
  %9 = getelementptr inbounds [4 x double], ptr @TH, i64 0, i64 %8
  %10 = load double, ptr %9, align 8, !tbaa !12
  %11 = trunc nuw nsw i64 %8 to i32
  call fastcc void @rot(ptr noundef nonnull %2, i32 noundef %11, double noundef %10)
  %12 = add nuw nsw i64 %8, 1
  %13 = icmp eq i64 %12, 4
  br i1 %13, label %3, label %7, !llvm.loop !26

14:                                               ; preds = %3
  %15 = lshr i32 %0, 1
  %16 = and i32 %15, 3
  call fastcc void @rot(ptr noundef nonnull %2, i32 noundef %16, double noundef 5.000000e-01)
  br label %17

17:                                               ; preds = %14, %3
  %18 = lshr i32 %0, 3
  %19 = and i32 %18, 1
  %20 = call fastcc zeroext i1 @rd(ptr noundef nonnull %2, i32 noundef %19)
  br i1 %20, label %21, label %22

21:                                               ; preds = %17
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #6
  br label %22

22:                                               ; preds = %21, %17
  %23 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %6) #6
  %24 = zext i1 %23 to i32
  br label %26

25:                                               ; preds = %26
  call void @llvm.lifetime.end.p0(i64 4, ptr nonnull %2) #6
  ret i32 %34

26:                                               ; preds = %22, %26
  %27 = phi i64 [ 0, %22 ], [ %35, %26 ]
  %28 = phi i32 [ %24, %22 ], [ %34, %26 ]
  %29 = getelementptr inbounds [4 x i8], ptr %2, i64 0, i64 %27
  %30 = load i8, ptr %29, align 1, !tbaa !6, !range !10, !noundef !11
  %31 = trunc nuw i8 %30 to i1
  %32 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %31) #6
  %33 = zext i1 %32 to i32
  %34 = add nuw nsw i32 %28, %33
  %35 = add nuw nsw i64 %27, 1
  %36 = icmp eq i64 %35, 4
  br i1 %36, label %25, label %26, !llvm.loop !27
}

; Function Attrs: noinline nounwind ssp uwtable
define internal fastcc void @rot(ptr nocapture noundef %0, i32 noundef %1, double noundef %2) unnamed_addr #4 {
  %4 = sext i32 %1 to i64
  %5 = getelementptr inbounds i8, ptr %0, i64 %4
  %6 = load i8, ptr %5, align 1, !tbaa !6, !range !10, !noundef !11
  %7 = trunc nuw i8 %6 to i1
  %8 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %7, double noundef %2) #7
  %9 = zext i1 %8 to i8
  store i8 %9, ptr %5, align 1, !tbaa !6
  ret void
}

; Function Attrs: mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: read) uwtable
define internal fastcc noundef zeroext i1 @rd(ptr nocapture noundef readonly %0, i32 noundef %1) unnamed_addr #5 {
  %3 = zext nneg i32 %1 to i64
  %4 = getelementptr inbounds i8, ptr %0, i64 %3
  %5 = load i8, ptr %4, align 1, !tbaa !6, !range !10, !noundef !11
  %6 = sext i32 %1 to i64
  %7 = getelementptr i8, ptr %0, i64 %6
  %8 = getelementptr i8, ptr %7, i64 1
  %9 = load i8, ptr %8, align 1, !tbaa !6, !range !10, !noundef !11
  %10 = icmp ne i8 %5, %9
  ret i1 %10
}

; Function Attrs: nounwind ssp uwtable
define i32 @ce_data(i32 noundef %0) local_unnamed_addr #0 {
  %2 = and i32 %0, 1
  %3 = icmp ne i32 %2, 0
  %4 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %3, double noundef 5.000000e-01) #7
  %5 = select i1 %4, ptr @GA, ptr @GB
  store ptr %5, ptr getelementptr inbounds (i8, ptr @P, i64 8), align 8, !tbaa !28
  %6 = select i1 %4, i64 8, i64 7
  store i64 %6, ptr getelementptr inbounds (i8, ptr @L, i64 8), align 8, !tbaa !30
  %7 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %4) #6
  %8 = zext i1 %7 to i32
  %9 = load i64, ptr getelementptr inbounds (i8, ptr @L, i64 8), align 8, !tbaa !30
  %10 = tail call i64 @cq_measure_sl(i64 noundef %9) #6
  %11 = trunc i64 %10 to i32
  %12 = add nsw i32 %11, %8
  ret i32 %12
}

declare i64 @cq_measure_sl(i64 noundef) local_unnamed_addr #2

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { noinline nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #5 = { mustprogress nofree noinline norecurse nosync nounwind ssp willreturn memory(argmem: read) uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #6 = { nounwind }
attributes #7 = { nomerge nounwind }
attributes #8 = { noduplicate nounwind }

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
!10 = !{i8 0, i8 2}
!11 = !{}
!12 = !{!13, !13, i64 0}
!13 = !{!"double", !8, i64 0}
!14 = distinct !{!14, !15, !16}
!15 = !{!"llvm.loop.mustprogress"}
!16 = !{!"llvm.loop.unroll.disable"}
!17 = distinct !{!17, !15, !16}
!18 = !{!19, !19, i64 0}
!19 = !{!"int", !8, i64 0}
!20 = distinct !{!20, !15, !16}
!21 = distinct !{!21, !15, !16}
!22 = !{i64 2148350370}
!23 = !{i64 2148351455}
!24 = distinct !{!24, !15, !16}
!25 = distinct !{!25, !15, !16}
!26 = distinct !{!26, !15, !16}
!27 = distinct !{!27, !15, !16}
!28 = !{!29, !29, i64 0}
!29 = !{!"any pointer", !8, i64 0}
!30 = !{!31, !31, i64 0}
!31 = !{!"long", !8, i64 0}
