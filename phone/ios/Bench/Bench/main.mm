// Bench: Transcriptor's three models on an iPhone, one live window each, timed with ONNX Runtime and its Core ML
// provider. phone/ios/mac_bench.py is its reference on the Mac: the same models, inputs, settings and counts.
//
// Models, inputs and answers are in the app's data/, copied at build time from the main checkout's data/
// (copy_data.sh): the piano model's note half (keys mode, 2 s at 16 kHz), BTC (chords, 108 constant-Q frames)
// and Beat This! (beats, 10 s of log-mel frames), each with its input and the Mac CPU provider's outputs
// (mac_bench.py --write-ref).
// Settings: ONNX Runtime's CPU provider on 1, 2 and 4 threads; its Core ML provider (an ML program) on all
// compute units, on the CPU and GPU, on the CPU and Neural Engine, on the CPU alone ("coreml-<units>"); then each
// model as a native Core ML package (phone/ios/to_coreml.py, one graph converted from PyTorch) on the same four
// choices, in float32 ("ml32-<units>") and in float16 ("ml16-<units>"; the piano's audio front end stays in
// float32). For each: the session's or model's loading (Core ML compiles it then), the first run, 3 warm-ups,
// 20 runs timed one by one (median and p95), the largest difference from the Mac's outputs, what the app reads
// from them the same or not (Agree), how many nodes Core ML took through ONNX Runtime (its own log line), and the
// phone's thermal state. Then, with --sustain, the piano on all compute units without pauses: does the phone slow down
// as it warms up? Also the MIDI sources and destinations that CoreMIDI sees (the Exquis, through an adapter).
//
// Output: the screen, stdout (`xcrun devicectl device process launch --console`), and Documents/bench-<time>.json
// (`xcrun devicectl device copy from --domain-type appDataContainer`; the Files app shows it too).
// Arguments, after `--` on devicectl's command line:
//   --models piano,btc,beat   --settings cpu1,cpu2,cpu4,coreml-all,coreml-gpu,coreml-ane,coreml-cpu
//   --runs 20   --sustain 30   --timeout 180 (seconds for one setting)   --exit (quit when done, which ends devicectl's console)
//   --diag plan:<model>,piece:<model>,...   --units cpu|ane|gpu|all   --models none (the diagnostics only)
// The diagnostics look into the Neural Engine's float16 loads that never end: Core ML's plan (Plan) and pieces of
// Beat This! (BenchPiece). After one such load the Neural Engine's compiler service stays busy, and every later
// Neural Engine load waits too, until the phone restarts.

#import <CoreMIDI/CoreMIDI.h>
#import <CoreML/CoreML.h>
#import <UIKit/UIKit.h>
#include <sys/sysctl.h>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <mutex>
#include <regex>
#include <string>
#include <vector>

#include <onnxruntime/coreml_provider_factory.h>
#include <onnxruntime/onnxruntime_cxx_api.h>

static UITextView *gText;

static void Log(NSString *line) {
  printf("%s\n", line.UTF8String);
  fflush(stdout);
  dispatch_async(dispatch_get_main_queue(), ^{
    gText.text = [gText.text stringByAppendingFormat:@"%@\n", line];
    [gText scrollRangeToVisible:NSMakeRange(gText.text.length, 0)];
  });
}

// ONNX Runtime logs at the info level through here: only Core ML's count of the nodes it takes is kept.
static std::mutex gCoverageMutex;
static std::string gCoverage;
static void OrtLog(void *, OrtLoggingLevel, const char *, const char *, const char *, const char *message) {
  static const std::regex count("number of nodes in the graph: (\\d+) number of nodes supported by CoreML: (\\d+)");
  std::cmatch m;
  if (std::regex_search(message, m, count)) {
    std::lock_guard<std::mutex> lock(gCoverageMutex);
    gCoverage = m[2].str() + " of " + m[1].str() + " nodes";
  }
}

struct Setting { std::string name; const char *units; int threads; };  // units nullptr: the CPU provider
static const std::vector<Setting> kSettings = {
  {"cpu1", nullptr, 1}, {"cpu2", nullptr, 2}, {"cpu4", nullptr, 4},
  {"coreml-all", "ALL", 0}, {"coreml-gpu", "CPUAndGPU", 0}, {"coreml-ane", "CPUAndNeuralEngine", 0},
  {"coreml-cpu", "CPUOnly", 0}};
static NSDictionary *kFiles = @{@"piano": @"piano_notes.onnx", @"btc": @"btc_large.onnx", @"beat": @"beat_this_final0.onnx"};

// Native Core ML (phone/ios/to_coreml.py, compiled by copy_data.sh): each model in float32 ("ml32-<units>") and in
// reduced precision ("ml16-<units>"): float16, except the piano's audio front end, kept in float32 ("-mixed").
// From the safest choice to the riskiest: one can hang (the watchdog in RunAll ends the run there).
static const std::vector<std::pair<std::string, MLComputeUnits>> kMLUnits = {
  {"cpu", MLComputeUnitsCPUOnly}, {"ane", MLComputeUnitsCPUAndNeuralEngine}, {"gpu", MLComputeUnitsCPUAndGPU},
  {"all", MLComputeUnitsAll}};
static NSDictionary *kMLFiles = @{@"piano": @"piano_notes", @"btc": @"btc_large", @"beat": @"beat_this_final0"};
static NSDictionary *kMLLow = @{@"piano": @"-mixed", @"btc": @"", @"beat": @""};

static NSString *DataPath(NSString *name) {
  return [NSBundle.mainBundle.resourcePath stringByAppendingFormat:@"/data/%@", name];
}

static std::vector<float> Floats(NSString *name) {
  NSData *d = [NSData dataWithContentsOfFile:DataPath(name)];
  if (!d) throw std::runtime_error(std::string("missing ") + name.UTF8String);
  std::vector<float> v(d.length / sizeof(float));
  memcpy(v.data(), d.bytes, v.size() * sizeof(float));
  return v;
}

static double Ms(std::chrono::steady_clock::time_point t0) {
  return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
}
static double Median(std::vector<double> v) { std::sort(v.begin(), v.end()); return v[v.size() / 2]; }
static double P95(std::vector<double> v) {
  std::sort(v.begin(), v.end());
  return v[std::min(v.size() - 1, (size_t)std::floor(v.size() * 0.95))];
}

static NSString *Thermal() {
  switch (NSProcessInfo.processInfo.thermalState) {
    case NSProcessInfoThermalStateNominal: return @"nominal";
    case NSProcessInfoThermalStateFair: return @"fair";
    case NSProcessInfoThermalStateSerious: return @"serious";
    case NSProcessInfoThermalStateCritical: return @"critical";
  }
  return @"?";
}

static Ort::SessionOptions Options(const Setting &s) {
  Ort::SessionOptions so;
  so.SetGraphOptimizationLevel(GraphOptimizationLevel::ORT_ENABLE_ALL);
  so.SetLogSeverityLevel(1);  // info: Core ML says how many nodes it takes
  if (s.units) so.AppendExecutionProvider("CoreML", {{"ModelFormat", "MLProgram"}, {"MLComputeUnits", s.units}});
  else so.SetIntraOpNumThreads(s.threads);
  return so;
}

// One model with one setting: a new session, then the runs.
struct Model {
  std::string input;
  std::vector<int64_t> shape;
  std::vector<std::string> outputs;
  std::vector<float> x;
  std::vector<std::vector<float>> want;
};

static Model LoadModel(NSDictionary *manifest, NSString *name) {
  NSDictionary *m = manifest[name];
  Model model;
  model.input = [m[@"input"] UTF8String];
  for (NSNumber *n in m[@"shape"]) model.shape.push_back(n.longLongValue);
  model.x = Floats([name stringByAppendingString:@".in.f32"]);
  for (NSDictionary *o in m[@"outputs"]) {
    model.outputs.push_back([o[@"name"] UTF8String]);
    model.want.push_back(Floats([NSString stringWithFormat:@"%@.%@.f32", name, o[@"name"]]));
  }
  return model;
}

// What the app reads from the outputs, the same as the Mac's or not (a share, 1 = all the same), as
// phone/ios/to_coreml.py checks it: BTC, the chord (argmax) of each frame; Beat This!, beat or not (logit > 0);
// the piano, the cells over the onset (0.3) and frame (0.1) thresholds (over both, as a share of over either).
static NSDictionary *Agree(NSString *name, Model &model, const std::vector<const float *> &got) {
  auto at = [&](const char *k) {
    return (size_t)(std::find(model.outputs.begin(), model.outputs.end(), k) - model.outputs.begin());
  };
  if ([name isEqualToString:@"btc"]) {
    size_t labels = 170, frames = model.want[0].size() / labels, same = 0;
    for (size_t f = 0; f < frames; f++) {
      const float *g = got[0] + f * labels, *w = model.want[0].data() + f * labels;
      same += std::max_element(g, g + labels) - g == std::max_element(w, w + labels) - w;
    }
    return @{@"same_chord": @((double)same / frames)};
  }
  if ([name isEqualToString:@"beat"]) {
    NSMutableDictionary *r = [NSMutableDictionary dictionary];
    for (const char *k : {"beat", "downbeat"}) {
      size_t i = at(k), same = 0, n = model.want[i].size();
      for (size_t j = 0; j < n; j++) same += (got[i][j] > 0) == (model.want[i][j] > 0);
      r[[NSString stringWithFormat:@"same_%s", k]] = @((double)same / n);
    }
    return r;
  }
  NSMutableDictionary *r = [NSMutableDictionary dictionary];
  for (auto [k, thr, label] : {std::tuple{"reg_onset_output", 0.3f, "same_onset_cells"}, {"frame_output", 0.1f, "same_frame_cells"}}) {
    size_t i = at(k), both = 0, either = 0;
    for (size_t j = 0; j < model.want[i].size(); j++) {
      bool a = got[i][j] > thr, b = model.want[i][j] > thr;
      both += a && b;
      either += a || b;
    }
    r[@(label)] = @((double)both / std::max<size_t>(1, either));
  }
  return r;
}

static NSString *Shown(NSDictionary *agree) {
  NSMutableArray *parts = [NSMutableArray array];
  for (NSString *k in [agree.allKeys sortedArrayUsingSelector:@selector(compare:)])
    [parts addObject:[NSString stringWithFormat:@"%@ %.1f%%", [k substringFromIndex:5], 100 * [agree[k] doubleValue]]];
  return [parts componentsJoinedByString:@", "];
}

// An output as float32 in logical order, whatever its type and strides (the Neural Engine pads rows).
static std::vector<float> Flat(MLMultiArray *a) {
  size_t n = a.count, d = a.shape.count;
  std::vector<NSInteger> shape(d), strides(d), idx(d, 0);
  for (size_t k = 0; k < d; k++) { shape[k] = a.shape[k].integerValue; strides[k] = a.strides[k].integerValue; }
  std::vector<float> v(n);
  float *out = v.data();  // the block copies what it captures: it writes through pointers
  NSInteger *at = idx.data();
  const NSInteger *dims = shape.data(), *steps = strides.data();
  MLMultiArrayDataType type = a.dataType;
  [a getBytesWithHandler:^(const void *bytes, NSInteger) {
    for (size_t i = 0; i < n; i++) {
      NSInteger off = 0;
      for (size_t k = 0; k < d; k++) off += at[k] * steps[k];
      out[i] = type == MLMultiArrayDataTypeFloat16 ? (float)((const __fp16 *)bytes)[off]
             : type == MLMultiArrayDataTypeDouble ? (float)((const double *)bytes)[off] : ((const float *)bytes)[off];
      for (size_t k = d; k-- > 0;) {
        if (++at[k] < dims[k]) break;
        at[k] = 0;
      }
    }
  }];
  return v;
}

// One model as a native Core ML package (`low`: its float16 or mixed version) on one choice of compute units.
static NSDictionary *BenchML(NSString *name, Model &model, bool low, const std::string &label, MLComputeUnits units, int runs) {
  NSString *file = [NSString stringWithFormat:@"coreml/%@%@.mlmodelc", kMLFiles[name], low ? kMLLow[name] : @"-fp32"];
  if (![NSFileManager.defaultManager fileExistsAtPath:DataPath(file)]) throw std::runtime_error("not in the app");
  Log([NSString stringWithFormat:@"  %-5@ %-10s loading %@", name, label.c_str(), file.lastPathComponent]);
  NSString *thermalBefore = Thermal();
  MLModelConfiguration *config = [MLModelConfiguration new];
  config.computeUnits = units;
  NSError *err = nil;
  auto t0 = std::chrono::steady_clock::now();
  MLModel *ml = [MLModel modelWithContentsOfURL:[NSURL fileURLWithPath:DataPath(file)] configuration:config error:&err];
  if (!ml) throw std::runtime_error(err.localizedDescription.UTF8String);
  double create = Ms(t0);
  NSMutableArray *shape = [NSMutableArray array], *strides = [NSMutableArray array];
  int64_t stride = 1;
  for (auto it = model.shape.rbegin(); it != model.shape.rend(); ++it) {
    [shape insertObject:@(*it) atIndex:0];
    [strides insertObject:@(stride) atIndex:0];
    stride *= *it;
  }
  MLMultiArray *x = [[MLMultiArray alloc] initWithDataPointer:model.x.data() shape:shape dataType:MLMultiArrayDataTypeFloat32
                                                      strides:strides deallocator:nil error:&err];
  MLDictionaryFeatureProvider *in = [[MLDictionaryFeatureProvider alloc] initWithDictionary:@{@(model.input.c_str()): x} error:&err];
  auto run = [&] {
    id<MLFeatureProvider> out = [ml predictionFromFeatures:in error:&err];
    if (!out) throw std::runtime_error(err.localizedDescription.UTF8String);
    return out;
  };
  t0 = std::chrono::steady_clock::now();
  id<MLFeatureProvider> first = run();
  double firstMs = Ms(t0);
  for (int i = 0; i < 3; i++) run();
  std::vector<double> times;
  for (int i = 0; i < runs; i++) {
    t0 = std::chrono::steady_clock::now();
    @autoreleasepool { run(); }
    times.push_back(Ms(t0));
  }
  std::vector<std::vector<float>> outs;
  std::vector<const float *> got;
  double diff = 0;
  for (size_t k = 0; k < model.outputs.size(); k++) {
    outs.push_back(Flat([first featureValueForName:@(model.outputs[k].c_str())].multiArrayValue));
    for (size_t i = 0; i < model.want[k].size(); i++) diff = std::max(diff, (double)std::fabs(outs[k][i] - model.want[k][i]));
  }
  for (auto &o : outs) got.push_back(o.data());
  NSDictionary *agree = Agree(name, model, got);
  Log([NSString stringWithFormat:@"  %-5@ %-10s load %7.0f ms  first %7.1f  median %7.1f / p95 %7.1f ms  diff %.1e  same: %@  [%@]",
       name, label.c_str(), create, firstMs, Median(times), P95(times), diff, Shown(agree), Thermal()]);
  NSMutableDictionary *r = [@{@"create_ms": @(create), @"first_ms": @(firstMs), @"median_ms": @(Median(times)), @"p95_ms": @(P95(times)),
                              @"max_diff": @(diff), @"thermal_before": thermalBefore, @"thermal_after": Thermal(), @"file": file} mutableCopy];
  [r addEntriesFromDictionary:agree];
  return r;
}

static MLComputeUnits Units(NSString *name) {
  for (auto &[n, cu] : kMLUnits)
    if ([name isEqualToString:@(n.c_str())]) return cu;
  return MLComputeUnitsCPUAndNeuralEngine;
}

// A compiled model under data/coreml/ (the pieces of Beat This!, phone/ios/to_coreml.py --pieces), loaded on `units`
// and timed on random inputs of its own shapes. Nothing checks its outputs: the question is whether it loads.
static NSDictionary *BenchPiece(NSString *file, MLComputeUnits units, NSString *unitName, int runs) {
  NSString *path = DataPath([NSString stringWithFormat:@"coreml/%@.mlmodelc", file]);
  if (![NSFileManager.defaultManager fileExistsAtPath:path]) throw std::runtime_error("not in the app");
  Log([NSString stringWithFormat:@"  %@ on %@: loading", file, unitName]);
  MLModelConfiguration *config = [MLModelConfiguration new];
  config.computeUnits = units;
  NSError *err = nil;
  auto t0 = std::chrono::steady_clock::now();
  MLModel *ml = [MLModel modelWithContentsOfURL:[NSURL fileURLWithPath:path] configuration:config error:&err];
  if (!ml) throw std::runtime_error(err.localizedDescription.UTF8String);
  double load = Ms(t0);
  NSMutableDictionary *feed = [NSMutableDictionary dictionary];
  for (NSString *name in ml.modelDescription.inputDescriptionsByName) {
    MLMultiArray *a = [[MLMultiArray alloc] initWithShape:ml.modelDescription.inputDescriptionsByName[name].multiArrayConstraint.shape
                                                 dataType:MLMultiArrayDataTypeFloat32 error:&err];
    float *p = (float *)a.dataPointer;
    for (NSInteger i = 0; i < a.count; i++) p[i] = (float)arc4random_uniform(2000) / 1000.0f - 1.0f;
    feed[name] = a;
  }
  MLDictionaryFeatureProvider *in = [[MLDictionaryFeatureProvider alloc] initWithDictionary:feed error:&err];
  t0 = std::chrono::steady_clock::now();
  if (![ml predictionFromFeatures:in error:&err]) throw std::runtime_error(err.localizedDescription.UTF8String);
  double first = Ms(t0);
  for (int i = 0; i < 3; i++) [ml predictionFromFeatures:in error:&err];
  std::vector<double> times;
  for (int i = 0; i < runs; i++) {
    t0 = std::chrono::steady_clock::now();
    @autoreleasepool { [ml predictionFromFeatures:in error:&err]; }
    times.push_back(Ms(t0));
  }
  Log([NSString stringWithFormat:@"  %@ on %@: load %.0f ms, first %.1f, median %.2f / p95 %.2f ms  [%@]", file, unitName, load,
       first, Median(times), P95(times), Thermal()]);
  return @{@"load_ms": @(load), @"first_ms": @(first), @"median_ms": @(Median(times)), @"p95_ms": @(P95(times)),
           @"thermal_after": Thermal()};
}

// Core ML's own plan for a compiled model on `units` (iOS 17.4+), without running it: for each operation, the
// unit Core ML would choose and the units that can run it. Summed by unit, with the operations the Neural Engine
// cannot take.
static NSDictionary *Plan(NSString *file, MLComputeUnits units, NSString *unitName) {
  if (@available(iOS 17.4, *)) {
    NSString *path = DataPath([NSString stringWithFormat:@"coreml/%@.mlmodelc", file]);
    if (![NSFileManager.defaultManager fileExistsAtPath:path]) throw std::runtime_error("not in the app");
    Log([NSString stringWithFormat:@"  plan of %@ on %@: loading", file, unitName]);
    MLModelConfiguration *config = [MLModelConfiguration new];
    config.computeUnits = units;
    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    __block MLComputePlan *plan = nil;
    __block NSError *error = nil;
    auto t0 = std::chrono::steady_clock::now();
    [MLComputePlan loadContentsOfURL:[NSURL fileURLWithPath:path] configuration:config
                   completionHandler:^(MLComputePlan *p, NSError *e) { plan = p; error = e; dispatch_semaphore_signal(done); }];
    dispatch_semaphore_wait(done, DISPATCH_TIME_FOREVER);
    double load = Ms(t0);
    if (!plan) throw std::runtime_error(error.localizedDescription.UTF8String);
    NSMutableDictionary *preferred = [NSMutableDictionary dictionary], *noNeural = [NSMutableDictionary dictionary],
                        *cost = [NSMutableDictionary dictionary];
    auto kind = [](id<MLComputeDeviceProtocol> d) {
      return [(NSObject *)d isKindOfClass:MLNeuralEngineComputeDevice.class] ? @"neural_engine"
           : [(NSObject *)d isKindOfClass:MLGPUComputeDevice.class] ? @"gpu" : @"cpu";
    };
    for (MLModelStructureProgramOperation *op in plan.modelStructure.program.functions[@"main"].block.operations) {
      MLComputePlanDeviceUsage *usage = [plan computeDeviceUsageForMLProgramOperation:op];
      if (!usage) continue;  // constants
      NSString *k = kind(usage.preferredComputeDevice);
      preferred[k] = @([preferred[k] intValue] + 1);
      cost[k] = @([cost[k] doubleValue] + [plan estimatedCostOfMLProgramOperation:op].weight);
      BOOL ane = NO;
      for (id<MLComputeDeviceProtocol> d in usage.supportedComputeDevices) ane |= [kind(d) isEqualToString:@"neural_engine"];
      if (!ane) noNeural[op.operatorName] = @([noNeural[op.operatorName] intValue] + 1);
    }
    Log([NSString stringWithFormat:@"  plan of %@ on %@ in %.0f ms: operations by unit %@, cost by unit %@, not on the Neural Engine %@",
         file, unitName, load, preferred, cost, noNeural]);
    return @{@"load_ms": @(load), @"preferred": preferred, @"cost": cost, @"not_on_neural_engine": noNeural};
  }
  throw std::runtime_error("needs iOS 17.4");
}

static NSDictionary *Bench(Ort::Env &env, NSString *name, Model &model, const Setting &s, int runs) {
  {
    std::lock_guard<std::mutex> lock(gCoverageMutex);
    gCoverage.clear();
  }
  NSString *thermalBefore = Thermal();
  auto t0 = std::chrono::steady_clock::now();
  Ort::Session session(env, DataPath(kFiles[name]).UTF8String, Options(s));
  double create = Ms(t0);
  auto mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
  Ort::Value x = Ort::Value::CreateTensor<float>(mem, model.x.data(), model.x.size(), model.shape.data(), model.shape.size());
  const char *in = model.input.c_str();
  std::vector<const char *> outs;
  for (auto &o : model.outputs) outs.push_back(o.c_str());
  auto run = [&] { return session.Run(Ort::RunOptions{nullptr}, &in, &x, 1, outs.data(), outs.size()); };

  t0 = std::chrono::steady_clock::now();
  auto first = run();
  double firstMs = Ms(t0);
  for (int i = 0; i < 3; i++) run();
  std::vector<double> times;
  for (int i = 0; i < runs; i++) {
    t0 = std::chrono::steady_clock::now();
    run();
    times.push_back(Ms(t0));
  }
  double diff = 0;
  std::vector<const float *> gotAll;
  for (size_t k = 0; k < outs.size(); k++) {
    const float *got = first[k].GetTensorData<float>();
    gotAll.push_back(got);
    for (size_t i = 0; i < model.want[k].size(); i++) diff = std::max(diff, (double)std::fabs(got[i] - model.want[k][i]));
  }
  NSDictionary *agree = Agree(name, model, gotAll);
  std::string coverage;
  {
    std::lock_guard<std::mutex> lock(gCoverageMutex);
    coverage = gCoverage;
  }
  NSMutableDictionary *r = [@{@"create_ms": @(create), @"first_ms": @(firstMs), @"median_ms": @(Median(times)), @"p95_ms": @(P95(times)),
                              @"max_diff": @(diff), @"coreml_nodes": @(coverage.c_str()), @"thermal_before": thermalBefore,
                              @"thermal_after": Thermal()} mutableCopy];
  [r addEntriesFromDictionary:agree];
  Log([NSString stringWithFormat:@"  %-5@ %-10s create %7.0f ms  first %7.1f  median %7.1f / p95 %7.1f ms  diff %.1e  same: %@  %s  [%@]",
       name, s.name.c_str(), create, firstMs, Median(times), P95(times), diff, Shown(agree), coverage.c_str(), Thermal()]);
  return r;
}

static NSDictionary *Sustain(Ort::Env &env, Model &model, double seconds) {
  Ort::Session session(env, DataPath(kFiles[@"piano"]).UTF8String, Options(kSettings[3]));
  auto mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
  Ort::Value x = Ort::Value::CreateTensor<float>(mem, model.x.data(), model.x.size(), model.shape.data(), model.shape.size());
  const char *in = model.input.c_str();
  std::vector<const char *> outs;
  for (auto &o : model.outputs) outs.push_back(o.c_str());
  std::vector<double> times;
  auto end = std::chrono::steady_clock::now() + std::chrono::duration<double>(seconds);
  while (std::chrono::steady_clock::now() < end) {
    auto t0 = std::chrono::steady_clock::now();
    session.Run(Ort::RunOptions{nullptr}, &in, &x, 1, outs.data(), outs.size());
    times.push_back(Ms(t0));
  }
  std::vector<double> early(times.begin(), times.begin() + times.size() / 2), late(times.begin() + times.size() / 2, times.end());
  Log([NSString stringWithFormat:@"  piano coreml-all for %.0f s: %zu runs, median %.1f ms in the first half, %.1f / p95 %.1f ms in the second [%@]",
       seconds, times.size(), Median(early), Median(late), P95(late), Thermal()]);
  return @{@"seconds": @(seconds), @"runs": @(times.size()), @"first_half_median_ms": @(Median(early)),
           @"last_half_median_ms": @(Median(late)), @"last_half_p95_ms": @(P95(late)), @"thermal_after": Thermal()};
}

static NSDictionary *Midi() {
  NSMutableArray *sources = [NSMutableArray array], *destinations = [NSMutableArray array];
  auto name = [](MIDIObjectRef o) {
    CFStringRef s = nullptr;
    MIDIObjectGetStringProperty(o, kMIDIPropertyDisplayName, &s);
    return s ? (__bridge_transfer NSString *)s : @"?";
  };
  for (ItemCount i = 0; i < MIDIGetNumberOfSources(); i++) [sources addObject:name(MIDIGetSource(i))];
  for (ItemCount i = 0; i < MIDIGetNumberOfDestinations(); i++) [destinations addObject:name(MIDIGetDestination(i))];
  Log([NSString stringWithFormat:@"CoreMIDI: sources %@; destinations %@",
       [sources componentsJoinedByString:@", "] ?: @"", [destinations componentsJoinedByString:@", "] ?: @""]);
  return @{@"sources": sources, @"destinations": destinations};
}

static NSString *Arg(NSString *flag, NSString *fallback) {
  NSArray *a = NSProcessInfo.processInfo.arguments;
  NSUInteger i = [a indexOfObject:flag];
  return i != NSNotFound && i + 1 < a.count ? a[i + 1] : fallback;
}

// The report is saved after each setting, and a watchdog ends the run when one setting takes longer than
// --timeout seconds (default 180): a Core ML model can hang on one choice of compute units.
static NSMutableDictionary *gReport;
static NSString *gReportPath;
static std::mutex gStepMutex;
static std::string gStep;
static std::chrono::steady_clock::time_point gStepStart;

static void Save() {
  @synchronized(gReport) {
    [[NSJSONSerialization dataWithJSONObject:gReport options:NSJSONWritingPrettyPrinted | NSJSONWritingSortedKeys error:nil]
        writeToFile:gReportPath atomically:YES];
  }
}

static void Step(const std::string &step) {
  std::lock_guard<std::mutex> lock(gStepMutex);
  gStep = step;
  gStepStart = std::chrono::steady_clock::now();
}

static void Watchdog(double timeout) {
  dispatch_source_t timer = dispatch_source_create(DISPATCH_SOURCE_TYPE_TIMER, 0, 0, dispatch_get_global_queue(QOS_CLASS_UTILITY, 0));
  dispatch_source_set_timer(timer, dispatch_time(DISPATCH_TIME_NOW, 5 * NSEC_PER_SEC), 5 * NSEC_PER_SEC, NSEC_PER_SEC);
  dispatch_source_set_event_handler(timer, ^{
    std::string step;
    double elapsed;
    {
      std::lock_guard<std::mutex> lock(gStepMutex);
      step = gStep;
      elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - gStepStart).count();
    }
    if (step.empty() || elapsed < timeout) return;
    NSString *msg = [NSString stringWithFormat:@"%s: no answer after %.0f s, the run stops here", step.c_str(), elapsed];
    Log(msg);
    @synchronized(gReport) { [gReport[@"errors"] addObject:msg]; }
    Save();
    printf("done\n");
    fflush(stdout);
    exit(3);
  });
  dispatch_resume(timer);
  static dispatch_source_t keep;
  keep = timer;
}

static void RunAll() {
  char machine[64] = {0};
  size_t size = sizeof(machine);
  sysctlbyname("hw.machine", machine, &size, nullptr, 0);
  NSMutableDictionary *report = gReport = [@{
    @"device": @(machine), @"ios": UIDevice.currentDevice.systemVersion, @"ort": @(OrtGetApiBase()->GetVersionString()),
    @"memory_gb": @(NSProcessInfo.processInfo.physicalMemory / 1e9), @"cores": @(NSProcessInfo.processInfo.activeProcessorCount),
    @"started": [NSDate.date description], @"models": [NSMutableDictionary dictionary], @"errors": [NSMutableArray array]} mutableCopy];
  Log([NSString stringWithFormat:@"%s, iOS %@, %.1f GB, %lu cores, ONNX Runtime %s, thermal %@", machine,
       UIDevice.currentDevice.systemVersion, NSProcessInfo.processInfo.physicalMemory / 1e9,
       (unsigned long)NSProcessInfo.processInfo.activeProcessorCount, OrtGetApiBase()->GetVersionString(), Thermal()]);
  report[@"midi"] = Midi();
  NSDateFormatter *f = [NSDateFormatter new];
  f.dateFormat = @"yyyyMMdd-HHmmss";
  NSString *docs = NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES)[0];
  gReportPath = [docs stringByAppendingFormat:@"/bench-%@.json", [f stringFromDate:NSDate.date]];
  Watchdog(Arg(@"--timeout", @"180").doubleValue);

  // --diag plan:<model>,piece:<model>,... in that order, on --units (default ane): Core ML's plan for a compiled
  // model under data/coreml/, or a piece (data/coreml/pieces/) loaded and timed
  NSString *unitName = Arg(@"--units", @"ane");
  report[@"diag"] = [NSMutableDictionary dictionary];
  for (NSString *item in [Arg(@"--diag", @"") componentsSeparatedByString:@","]) {
    NSArray *kv = [item componentsSeparatedByString:@":"];
    if (kv.count != 2) continue;
    Step(std::string(item.UTF8String) + " on " + unitName.UTF8String);
    NSDictionary *r;
    @autoreleasepool {
      try {
        r = [kv[0] isEqualToString:@"plan"] ? Plan(kv[1], Units(unitName), unitName)
                                            : BenchPiece([@"pieces/" stringByAppendingString:kv[1]], Units(unitName), unitName, 10);
      } catch (std::exception &e) {
        Log([NSString stringWithFormat:@"  %@ on %@: %s", item, unitName, e.what()]);
        r = @{@"error": @(e.what())};
      }
    }
    @synchronized(report) { report[@"diag"][[NSString stringWithFormat:@"%@/%@", item, unitName]] = r; }
    Step("");
    Save();
  }

  NSArray *names = [Arg(@"--models", @"piano,btc,beat") componentsSeparatedByString:@","];
  if ([names containsObject:@"none"]) names = @[];
  NSArray *wanted = [Arg(@"--settings", @"") componentsSeparatedByString:@","];
  int runs = Arg(@"--runs", @"20").intValue;
  double sustain = Arg(@"--sustain", @"0").doubleValue;
  NSDictionary *manifest = [NSJSONSerialization JSONObjectWithData:[NSData dataWithContentsOfFile:DataPath(@"manifest.json")]
                                                           options:0 error:nil];
  Ort::Env env(ORT_LOGGING_LEVEL_INFO, "bench", OrtLog, nullptr);
  for (NSString *name in names) {
    Model model;
    try { model = LoadModel(manifest, name); } catch (std::exception &e) {
      Log([NSString stringWithFormat:@"%@: %s", name, e.what()]);
      [report[@"errors"] addObject:[NSString stringWithFormat:@"%@: %s", name, e.what()]];
      continue;
    }
    Log([NSString stringWithFormat:@"%@: %@", name, kFiles[name]]);
    NSMutableDictionary *res = [NSMutableDictionary dictionary];
    @synchronized(report) { report[@"models"][name] = res; }
    auto keep = [&](const std::string &label, NSDictionary *r) {
      @synchronized(report) { res[@(label.c_str())] = r; }
      Step("");
      Save();
    };
    for (auto &s : kSettings) {
      if (wanted.count > 0 && [wanted[0] length] > 0 && ![wanted containsObject:@(s.name.c_str())]) continue;
      Step(std::string(name.UTF8String) + " " + s.name);
      @autoreleasepool {
        try { keep(s.name, Bench(env, name, model, s, runs)); } catch (std::exception &e) {
          Log([NSString stringWithFormat:@"  %@ %s: %s", name, s.name.c_str(), e.what()]);
          keep(s.name, @{@"error": @(e.what())});
        }
      }
    }
    for (bool low : {false, true}) {  // float32 first: float16 on the GPU can hang
      for (auto &[units, cu] : kMLUnits) {
        std::string label = (low ? "ml16-" : "ml32-") + units;
        if (wanted.count > 0 && [wanted[0] length] > 0 && ![wanted containsObject:@(label.c_str())]) continue;
        Step(std::string(name.UTF8String) + " " + label);
        @autoreleasepool {
          try { keep(label, BenchML(name, model, low, label, cu, runs)); } catch (std::exception &e) {
            Log([NSString stringWithFormat:@"  %@ %s: %s", name, label.c_str(), e.what()]);
            keep(label, @{@"error": @(e.what())});
          }
        }
      }
    }
    if ([name isEqualToString:@"piano"] && sustain > 0) {
      Step("piano sustain");
      try { report[@"sustain"] = Sustain(env, model, sustain); } catch (std::exception &e) {
        Log([NSString stringWithFormat:@"  sustain: %s", e.what()]);
      }
      Step("");
    }
  }

  report[@"finished"] = [NSDate.date description];
  Save();
  Log([NSString stringWithFormat:@"wrote %@", gReportPath.lastPathComponent]);
  Log(@"done");
  if ([NSProcessInfo.processInfo.arguments containsObject:@"--exit"]) exit(0);
}

@interface AppDelegate : UIResponder <UIApplicationDelegate>
@end

@implementation AppDelegate
- (BOOL)application:(UIApplication *)app didFinishLaunchingWithOptions:(NSDictionary *)options {
  return YES;
}
@end

// iOS 27 starts no app without the scene life cycle (UIApplicationSceneManifest in Info.plist): the window is the
// scene's, and the run starts once it shows.
@interface SceneDelegate : UIResponder <UIWindowSceneDelegate>
@property (nonatomic, strong) UIWindow *window;
@end

@implementation SceneDelegate
- (void)scene:(UIScene *)scene willConnectToSession:(UISceneSession *)session options:(UISceneConnectionOptions *)options {
  self.window = [[UIWindow alloc] initWithWindowScene:(UIWindowScene *)scene];
  UIViewController *vc = [UIViewController new];
  gText = [[UITextView alloc] initWithFrame:vc.view.bounds];
  gText.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
  gText.editable = NO;
  gText.font = [UIFont monospacedSystemFontOfSize:10 weight:UIFontWeightRegular];
  gText.textContainerInset = UIEdgeInsetsMake(48, 8, 24, 8);
  [vc.view addSubview:gText];
  self.window.rootViewController = vc;
  [self.window makeKeyAndVisible];
  UIApplication.sharedApplication.idleTimerDisabled = YES;  // a run takes minutes: keep the screen on
  static dispatch_once_t once;
  dispatch_once(&once, ^{ dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{ RunAll(); }); });
}
@end

int main(int argc, char *argv[]) {
  @autoreleasepool {
    return UIApplicationMain(argc, argv, nil, NSStringFromClass(AppDelegate.class));
  }
}
