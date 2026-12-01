; ModuleID = 'region_lut3.c'
source_filename = "region_lut3.c"
target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"

@TH = internal unnamed_addr constant [8 x double] [double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x4000C152382D7365, double 0x3FF0C152382D7365, double 0x3FF0C152382D7365, double 0x3FF0C152382D7365], align 16
@WS = internal unnamed_addr constant [1 x [8 x i8]] [[8 x i8] c"\00\05\10\15\10\15 %"], align 1
@PS = internal unnamed_addr constant [1 x [8 x i8]] [[8 x i8] c"\00\12\1B-\14&/A"], align 1
@WT = internal unnamed_addr constant [8 x i8] c"\05\10\10\13\13\1E\14\1E", align 1
@PR = internal unnamed_addr constant [8 x i8] c"\12\1B\14\15\08\0C\03\01", align 1
@E = internal unnamed_addr constant [8 x i8] c"\00\00\00\00\00\E6\14\1E", align 1
@D0 = internal unnamed_addr constant [8 x i8] c"\00\00\00\00\00\0A\F6\1E", align 1

; Function Attrs: nounwind ssp uwtable
define noundef i32 @main() local_unnamed_addr #0 {
  %1 = alloca [8 x i8], align 8
  call void @llvm.lifetime.start.p0(i64 8, ptr nonnull %1) #4
  store i64 0, ptr %1, align 8
  %2 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0.000000e+00) #5
  %3 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %4 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %5 = tail call zeroext i8 @cq_theta_reg(i8 noundef zeroext 0, double noundef 0.000000e+00) #4
  %6 = xor i8 %3, 47
  %7 = getelementptr inbounds i8, ptr %1, i64 1
  %8 = getelementptr inbounds i8, ptr %1, i64 2
  %9 = load i8, ptr %7, align 1, !tbaa !6
  %10 = load i8, ptr %8, align 2, !tbaa !6
  %11 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext false, double noundef 0x4000C152382D7365) #5
  %12 = zext i1 %11 to i8
  %13 = trunc nuw i8 %9 to i1
  %14 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %13, double noundef 0x4000C152382D7365) #5
  %15 = zext i1 %14 to i8
  %16 = trunc nuw i8 %10 to i1
  %17 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %16, double noundef 0x4000C152382D7365) #5
  %18 = zext i1 %17 to i8
  %19 = select i1 %14, i8 2, i8 0
  %20 = select i1 %17, i8 4, i8 0
  %21 = or disjoint i8 %19, %12
  %22 = or disjoint i8 %21, %20
  %23 = zext nneg i8 %22 to i64
  %24 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %23
  %25 = load i8, ptr %24, align 1, !tbaa !10
  %26 = sub i8 %6, %25
  %27 = getelementptr inbounds [8 x i8], ptr @PS, i64 0, i64 %23
  %28 = load i8, ptr %27, align 1, !tbaa !10
  %29 = add i8 %28, %4
  %30 = or disjoint i8 %19, %12
  store i8 %15, ptr %7, align 1, !tbaa !6
  store i8 %18, ptr %8, align 2, !tbaa !6
  store i8 %12, ptr %1, align 8, !tbaa !6
  br label %31

31:                                               ; preds = %0, %51
  %32 = phi i64 [ 3, %0 ], [ %54, %51 ]
  %33 = phi i8 [ %29, %0 ], [ %53, %51 ]
  %34 = phi i8 [ %26, %0 ], [ %47, %51 ]
  %35 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %32
  %36 = load i8, ptr %35, align 1, !tbaa !6, !range !12, !noundef !13
  %37 = trunc nuw i8 %36 to i1
  %38 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %32
  %39 = load double, ptr %38, align 8, !tbaa !14
  %40 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %37, double noundef %39) #5
  %41 = zext i1 %40 to i8
  store i8 %41, ptr %35, align 1, !tbaa !6
  br i1 %40, label %42, label %45

42:                                               ; preds = %31
  %43 = getelementptr inbounds [8 x i8], ptr @WT, i64 0, i64 %32
  %44 = load i8, ptr %43, align 1, !tbaa !10
  br label %45

45:                                               ; preds = %31, %42
  %46 = phi i8 [ %44, %42 ], [ 0, %31 ]
  %47 = sub i8 %34, %46
  br i1 %40, label %48, label %51

48:                                               ; preds = %45
  %49 = getelementptr inbounds [8 x i8], ptr @PR, i64 0, i64 %32
  %50 = load i8, ptr %49, align 1, !tbaa !10
  br label %51

51:                                               ; preds = %45, %48
  %52 = phi i8 [ %50, %48 ], [ 0, %45 ]
  %53 = add i8 %52, %33
  %54 = add nuw nsw i64 %32, 1
  %55 = icmp eq i64 %54, 5
  br i1 %55, label %59, label %31, !llvm.loop !16

56:                                               ; preds = %90
  %57 = or disjoint i8 %30, %20
  %58 = icmp ugt i8 %92, 94
  br i1 %58, label %95, label %96

59:                                               ; preds = %51, %90
  %60 = phi i64 [ %93, %90 ], [ 5, %51 ]
  %61 = phi i8 [ %92, %90 ], [ %53, %51 ]
  %62 = phi i8 [ %86, %90 ], [ %47, %51 ]
  %63 = lshr i8 %62, 7
  %64 = xor i8 %63, %5
  %65 = trunc i8 %64 to i1
  br i1 %65, label %74, label %66

66:                                               ; preds = %59
  %67 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %60
  %68 = load i8, ptr %67, align 1, !tbaa !6, !range !12, !noundef !13
  %69 = trunc nuw i8 %68 to i1
  %70 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %60
  %71 = load double, ptr %70, align 8, !tbaa !14
  %72 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %69, double noundef %71) #5
  %73 = zext i1 %72 to i8
  store i8 %73, ptr %67, align 1, !tbaa !6
  br label %74

74:                                               ; preds = %66, %59
  %75 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %60
  %76 = load i8, ptr %75, align 1, !tbaa !6, !range !12, !noundef !13
  %77 = trunc nuw i8 %76 to i1
  br i1 %77, label %78, label %81

78:                                               ; preds = %74
  %79 = getelementptr inbounds [8 x i8], ptr @E, i64 0, i64 %60
  %80 = load i8, ptr %79, align 1, !tbaa !10
  br label %81

81:                                               ; preds = %74, %78
  %82 = phi i8 [ %80, %78 ], [ 0, %74 ]
  %83 = getelementptr inbounds [8 x i8], ptr @D0, i64 0, i64 %60
  %84 = load i8, ptr %83, align 1, !tbaa !10
  %85 = xor i8 %84, %82
  %86 = add i8 %85, %62
  br i1 %77, label %87, label %90

87:                                               ; preds = %81
  %88 = getelementptr inbounds [8 x i8], ptr @PR, i64 0, i64 %60
  %89 = load i8, ptr %88, align 1, !tbaa !10
  br label %90

90:                                               ; preds = %81, %87
  %91 = phi i8 [ %89, %87 ], [ 0, %81 ]
  %92 = add i8 %91, %61
  %93 = add nuw nsw i64 %60, 1
  %94 = icmp eq i64 %93, 8
  br i1 %94, label %56, label %59, !llvm.loop !19

95:                                               ; preds = %56
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #4
  br label %96

96:                                               ; preds = %56, %95
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !20
  br label %126

97:                                               ; preds = %157
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !21
  tail call void @__cq_invert_end() #6
  tail call void @__cq_invert_begin() #6
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !22
  %98 = load i8, ptr %1, align 8, !tbaa !6
  %99 = getelementptr inbounds i8, ptr %1, i64 1
  %100 = getelementptr inbounds i8, ptr %1, i64 2
  %101 = load i8, ptr %99, align 1, !tbaa !6
  %102 = load i8, ptr %100, align 2, !tbaa !6
  %103 = trunc nuw i8 %98 to i1
  %104 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %103, double noundef 0x4000C152382D7365) #5
  %105 = zext i1 %104 to i8
  %106 = trunc nuw i8 %101 to i1
  %107 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %106, double noundef 0x4000C152382D7365) #5
  %108 = zext i1 %107 to i8
  %109 = trunc nuw i8 %102 to i1
  %110 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %109, double noundef 0x4000C152382D7365) #5
  %111 = zext i1 %110 to i8
  %112 = select i1 %107, i8 2, i8 0
  %113 = select i1 %110, i8 4, i8 0
  %114 = or disjoint i8 %112, %105
  %115 = xor i8 %57, %114
  %116 = xor i8 %115, %22
  %117 = xor i8 %116, %113
  %118 = zext nneg i8 %117 to i64
  %119 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %118
  %120 = load i8, ptr %119, align 1, !tbaa !10
  %121 = sub i8 %153, %120
  %122 = getelementptr inbounds [8 x i8], ptr @PS, i64 0, i64 %118
  %123 = load i8, ptr %122, align 1, !tbaa !10
  %124 = add i8 %123, %159
  %125 = or disjoint i8 %112, %105
  store i8 %108, ptr %99, align 1, !tbaa !6
  store i8 %111, ptr %100, align 2, !tbaa !6
  store i8 %105, ptr %1, align 8, !tbaa !6
  br label %163

126:                                              ; preds = %96, %157
  %127 = phi i64 [ 5, %96 ], [ %160, %157 ]
  %128 = phi i8 [ %92, %96 ], [ %159, %157 ]
  %129 = phi i8 [ %86, %96 ], [ %153, %157 ]
  %130 = lshr i8 %129, 7
  %131 = xor i8 %130, %5
  %132 = trunc i8 %131 to i1
  br i1 %132, label %141, label %133

133:                                              ; preds = %126
  %134 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %127
  %135 = load i8, ptr %134, align 1, !tbaa !6, !range !12, !noundef !13
  %136 = trunc nuw i8 %135 to i1
  %137 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %127
  %138 = load double, ptr %137, align 8, !tbaa !14
  %139 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %136, double noundef %138) #5
  %140 = zext i1 %139 to i8
  store i8 %140, ptr %134, align 1, !tbaa !6
  br label %141

141:                                              ; preds = %133, %126
  %142 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %127
  %143 = load i8, ptr %142, align 1, !tbaa !6, !range !12, !noundef !13
  %144 = trunc nuw i8 %143 to i1
  br i1 %144, label %145, label %148

145:                                              ; preds = %141
  %146 = getelementptr inbounds [8 x i8], ptr @E, i64 0, i64 %127
  %147 = load i8, ptr %146, align 1, !tbaa !10
  br label %148

148:                                              ; preds = %141, %145
  %149 = phi i8 [ %147, %145 ], [ 0, %141 ]
  %150 = getelementptr inbounds [8 x i8], ptr @D0, i64 0, i64 %127
  %151 = load i8, ptr %150, align 1, !tbaa !10
  %152 = xor i8 %151, %149
  %153 = add i8 %152, %129
  br i1 %144, label %154, label %157

154:                                              ; preds = %148
  %155 = getelementptr inbounds [8 x i8], ptr @PR, i64 0, i64 %127
  %156 = load i8, ptr %155, align 1, !tbaa !10
  br label %157

157:                                              ; preds = %148, %154
  %158 = phi i8 [ %156, %154 ], [ 0, %148 ]
  %159 = add i8 %158, %128
  %160 = add nuw nsw i64 %127, 1
  %161 = icmp eq i64 %160, 8
  br i1 %161, label %97, label %126, !llvm.loop !23

162:                                              ; preds = %183
  tail call void asm sideeffect "", "~{memory},~{dirflag},~{fpsr},~{flags}"() #4, !srcloc !24
  tail call void @__cq_invert_end() #6
  br label %190

163:                                              ; preds = %97, %183
  %164 = phi i64 [ 3, %97 ], [ %186, %183 ]
  %165 = phi i8 [ %124, %97 ], [ %185, %183 ]
  %166 = phi i8 [ %121, %97 ], [ %179, %183 ]
  %167 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %164
  %168 = load i8, ptr %167, align 1, !tbaa !6, !range !12, !noundef !13
  %169 = trunc nuw i8 %168 to i1
  %170 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %164
  %171 = load double, ptr %170, align 8, !tbaa !14
  %172 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %169, double noundef %171) #5
  %173 = zext i1 %172 to i8
  store i8 %173, ptr %167, align 1, !tbaa !6
  br i1 %172, label %174, label %177

174:                                              ; preds = %163
  %175 = getelementptr inbounds [8 x i8], ptr @WT, i64 0, i64 %164
  %176 = load i8, ptr %175, align 1, !tbaa !10
  br label %177

177:                                              ; preds = %163, %174
  %178 = phi i8 [ %176, %174 ], [ 0, %163 ]
  %179 = sub i8 %166, %178
  br i1 %172, label %180, label %183

180:                                              ; preds = %177
  %181 = getelementptr inbounds [8 x i8], ptr @PR, i64 0, i64 %164
  %182 = load i8, ptr %181, align 1, !tbaa !10
  br label %183

183:                                              ; preds = %177, %180
  %184 = phi i8 [ %182, %180 ], [ 0, %177 ]
  %185 = add i8 %184, %165
  %186 = add nuw nsw i64 %164, 1
  %187 = icmp eq i64 %186, 5
  br i1 %187, label %162, label %163, !llvm.loop !25

188:                                              ; preds = %198
  %189 = or disjoint i8 %125, %113
  br i1 %199, label %202, label %203

190:                                              ; preds = %162, %198
  %191 = phi i64 [ 0, %162 ], [ %200, %198 ]
  %192 = phi i1 [ true, %162 ], [ %199, %198 ]
  br i1 %192, label %193, label %198

193:                                              ; preds = %190
  %194 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %191
  %195 = load i8, ptr %194, align 1, !tbaa !6, !range !12, !noundef !13
  %196 = trunc nuw i8 %195 to i1
  %197 = xor i1 %196, true
  br label %198

198:                                              ; preds = %193, %190
  %199 = phi i1 [ false, %190 ], [ %197, %193 ]
  %200 = add nuw nsw i64 %191, 1
  %201 = icmp eq i64 %200, 8
  br i1 %201, label %188, label %190, !llvm.loop !26

202:                                              ; preds = %188
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #4
  br label %203

203:                                              ; preds = %202, %188
  %204 = load i8, ptr %1, align 8, !tbaa !6
  %205 = getelementptr inbounds i8, ptr %1, i64 1
  %206 = getelementptr inbounds i8, ptr %1, i64 2
  %207 = load i8, ptr %205, align 1, !tbaa !6
  %208 = load i8, ptr %206, align 2, !tbaa !6
  %209 = trunc nuw i8 %204 to i1
  %210 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %209, double noundef 0x4000C152382D7365) #5
  %211 = zext i1 %210 to i8
  %212 = trunc nuw i8 %207 to i1
  %213 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %212, double noundef 0x4000C152382D7365) #5
  %214 = zext i1 %213 to i8
  %215 = trunc nuw i8 %208 to i1
  %216 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %215, double noundef 0x4000C152382D7365) #5
  %217 = zext i1 %216 to i8
  %218 = select i1 %213, i8 2, i8 0
  %219 = select i1 %216, i8 4, i8 0
  %220 = or disjoint i8 %218, %211
  %221 = xor i8 %189, %220
  %222 = xor i8 %221, %117
  %223 = xor i8 %222, %219
  %224 = zext nneg i8 %223 to i64
  %225 = getelementptr inbounds [8 x i8], ptr @WS, i64 0, i64 %224
  %226 = load i8, ptr %225, align 1, !tbaa !10
  %227 = sub i8 %179, %226
  %228 = getelementptr inbounds [8 x i8], ptr @PS, i64 0, i64 %224
  %229 = load i8, ptr %228, align 1, !tbaa !10
  %230 = add i8 %229, %185
  store i8 %214, ptr %205, align 1, !tbaa !6
  store i8 %217, ptr %206, align 2, !tbaa !6
  store i8 %211, ptr %1, align 8, !tbaa !6
  br label %231

231:                                              ; preds = %203, %251
  %232 = phi i64 [ 3, %203 ], [ %254, %251 ]
  %233 = phi i8 [ %230, %203 ], [ %253, %251 ]
  %234 = phi i8 [ %227, %203 ], [ %247, %251 ]
  %235 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %232
  %236 = load i8, ptr %235, align 1, !tbaa !6, !range !12, !noundef !13
  %237 = trunc nuw i8 %236 to i1
  %238 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %232
  %239 = load double, ptr %238, align 8, !tbaa !14
  %240 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %237, double noundef %239) #5
  %241 = zext i1 %240 to i8
  store i8 %241, ptr %235, align 1, !tbaa !6
  br i1 %240, label %242, label %245

242:                                              ; preds = %231
  %243 = getelementptr inbounds [8 x i8], ptr @WT, i64 0, i64 %232
  %244 = load i8, ptr %243, align 1, !tbaa !10
  br label %245

245:                                              ; preds = %231, %242
  %246 = phi i8 [ %244, %242 ], [ 0, %231 ]
  %247 = sub i8 %234, %246
  br i1 %240, label %248, label %251

248:                                              ; preds = %245
  %249 = getelementptr inbounds [8 x i8], ptr @PR, i64 0, i64 %232
  %250 = load i8, ptr %249, align 1, !tbaa !10
  br label %251

251:                                              ; preds = %245, %248
  %252 = phi i8 [ %250, %248 ], [ 0, %245 ]
  %253 = add i8 %252, %233
  %254 = add nuw nsw i64 %232, 1
  %255 = icmp eq i64 %254, 5
  br i1 %255, label %259, label %231, !llvm.loop !27

256:                                              ; preds = %290
  %257 = icmp ugt i8 %292, 94
  br i1 %257, label %295, label %258

258:                                              ; preds = %295, %256
  br label %306

259:                                              ; preds = %251, %290
  %260 = phi i64 [ %293, %290 ], [ 5, %251 ]
  %261 = phi i8 [ %292, %290 ], [ %253, %251 ]
  %262 = phi i8 [ %286, %290 ], [ %247, %251 ]
  %263 = lshr i8 %262, 7
  %264 = xor i8 %263, %5
  %265 = trunc i8 %264 to i1
  br i1 %265, label %274, label %266

266:                                              ; preds = %259
  %267 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %260
  %268 = load i8, ptr %267, align 1, !tbaa !6, !range !12, !noundef !13
  %269 = trunc nuw i8 %268 to i1
  %270 = getelementptr inbounds [8 x double], ptr @TH, i64 0, i64 %260
  %271 = load double, ptr %270, align 8, !tbaa !14
  %272 = tail call zeroext i1 @cq_theta_i1(i1 noundef zeroext %269, double noundef %271) #5
  %273 = zext i1 %272 to i8
  store i8 %273, ptr %267, align 1, !tbaa !6
  br label %274

274:                                              ; preds = %266, %259
  %275 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %260
  %276 = load i8, ptr %275, align 1, !tbaa !6, !range !12, !noundef !13
  %277 = trunc nuw i8 %276 to i1
  br i1 %277, label %278, label %281

278:                                              ; preds = %274
  %279 = getelementptr inbounds [8 x i8], ptr @E, i64 0, i64 %260
  %280 = load i8, ptr %279, align 1, !tbaa !10
  br label %281

281:                                              ; preds = %274, %278
  %282 = phi i8 [ %280, %278 ], [ 0, %274 ]
  %283 = getelementptr inbounds [8 x i8], ptr @D0, i64 0, i64 %260
  %284 = load i8, ptr %283, align 1, !tbaa !10
  %285 = xor i8 %284, %282
  %286 = add i8 %285, %262
  br i1 %277, label %287, label %290

287:                                              ; preds = %281
  %288 = getelementptr inbounds [8 x i8], ptr @PR, i64 0, i64 %260
  %289 = load i8, ptr %288, align 1, !tbaa !10
  br label %290

290:                                              ; preds = %281, %287
  %291 = phi i8 [ %289, %287 ], [ 0, %281 ]
  %292 = add i8 %291, %261
  %293 = add nuw nsw i64 %260, 1
  %294 = icmp eq i64 %293, 8
  br i1 %294, label %256, label %259, !llvm.loop !28

295:                                              ; preds = %256
  tail call void @cq_phi(double noundef 0x400921FB54442D18) #4
  br label %258

296:                                              ; preds = %306
  %297 = or disjoint i8 %218, %211
  %298 = or disjoint i8 %297, %219
  %299 = xor i8 %298, %223
  %300 = xor i1 %2, true
  %301 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %300) #4
  %302 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %286) #4
  %303 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %292) #4
  %304 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %5) #4
  %305 = tail call zeroext i8 @cq_measure_reg(i8 noundef zeroext %299) #4
  call void @llvm.lifetime.end.p0(i64 8, ptr nonnull %1) #4
  ret i32 0

306:                                              ; preds = %258, %306
  %307 = phi i64 [ %312, %306 ], [ 0, %258 ]
  %308 = getelementptr inbounds [8 x i8], ptr %1, i64 0, i64 %307
  %309 = load i8, ptr %308, align 1, !tbaa !6, !range !12, !noundef !13
  %310 = trunc nuw i8 %309 to i1
  %311 = tail call zeroext i1 @cq_measure_i1(i1 noundef zeroext %310) #4
  %312 = add nuw nsw i64 %307, 1
  %313 = icmp eq i64 %312, 8
  br i1 %313, label %296, label %306, !llvm.loop !29
}

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.start.p0(i64 immarg, ptr nocapture) #1

declare zeroext i1 @cq_theta_i1(i1 noundef zeroext, double noundef) local_unnamed_addr #2

declare zeroext i8 @cq_theta_reg(i8 noundef zeroext, double noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite)
declare void @llvm.lifetime.end.p0(i64 immarg, ptr nocapture) #1

declare void @cq_phi(double noundef) local_unnamed_addr #2

; Function Attrs: noduplicate
declare void @__cq_invert_begin() local_unnamed_addr #3

; Function Attrs: noduplicate
declare void @__cq_invert_end() local_unnamed_addr #3

declare zeroext i1 @cq_measure_i1(i1 noundef zeroext) local_unnamed_addr #2

declare zeroext i8 @cq_measure_reg(i8 noundef zeroext) local_unnamed_addr #2

attributes #0 = { nounwind ssp uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #1 = { mustprogress nocallback nofree nosync nounwind willreturn memory(argmem: readwrite) }
attributes #2 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #3 = { noduplicate "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="penryn" "target-features"="+cmov,+cx16,+cx8,+fxsr,+mmx,+sahf,+sse,+sse2,+sse3,+sse4.1,+ssse3,+x87" "tune-cpu"="generic" }
attributes #4 = { nounwind }
attributes #5 = { nomerge nounwind }
attributes #6 = { noduplicate nounwind }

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
!10 = !{!11, !11, i64 0}
!11 = !{!"_BitInt(8)", !8, i64 0}
!12 = !{i8 0, i8 2}
!13 = !{}
!14 = !{!15, !15, i64 0}
!15 = !{!"double", !8, i64 0}
!16 = distinct !{!16, !17, !18}
!17 = !{!"llvm.loop.mustprogress"}
!18 = !{!"llvm.loop.unroll.disable"}
!19 = distinct !{!19, !17, !18}
!20 = !{i64 2148335752}
!21 = !{i64 2148337048}
!22 = !{i64 2148337144}
!23 = distinct !{!23, !17, !18}
!24 = !{i64 2148341968}
!25 = distinct !{!25, !17, !18}
!26 = distinct !{!26, !17, !18}
!27 = distinct !{!27, !17, !18}
!28 = distinct !{!28, !17, !18}
!29 = distinct !{!29, !17, !18}
