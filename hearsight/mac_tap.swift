// Streams what the Mac is playing (every process, mixed to stereo) to stdout, through a Core Audio process tap
// (macOS 14.2+): macOS has no loopback device. Built and started by hearsight/mac_capture.py.
//
// stdout: one JSON line {"name", "rate", "channels"} (or {"error"}), then each buffer as its frame count and its
// sample rate (uint32 each), then its float32 samples, interleaved, little-endian. It stops when the reader goes
// (a broken pipe) or on SIGTERM.
//   mac_tap            stream
//   mac_tap --probe    print the tap's format, the device's rate and the first buffers' layout to stderr, then stop
//
// The rate: the buffers come at the aggregate device's rate, which is the output device's own (MacBook Pro
// speakers: 44.1 kHz), not the tap format's (48 kHz there): read as 48 kHz, they played 8.8% fast. The output
// device's rate can change while it runs (an app can set it), so each buffer carries the rate it was made at.
//
// Permission: macOS asks the "responsible" process for system audio access, by default the app that started this
// program (a terminal, an editor), and refuses with no prompt when that app's Info.plist has no
// NSAudioCaptureUsageDescription. So the program starts itself again as its own responsible process (as VS Code and
// Qt do for their helpers): the prompt then names this program, with the text of its embedded Info.plist
// (mac_tap.plist), and the access given covers it alone.
import CoreAudio
import Darwin
import Foundation

@_silgen_name("responsibility_spawnattrs_setdisclaim")
func responsibility_spawnattrs_setdisclaim(_ attrs: UnsafeMutablePointer<posix_spawnattr_t?>, _ disclaim: Int32) -> Int32

var child: pid_t = 0
if getenv("TRANSCRIPTOR_TAP_CHILD") == nil {
    var attrs: posix_spawnattr_t?
    posix_spawnattr_init(&attrs)
    _ = responsibility_spawnattrs_setdisclaim(&attrs, 1)
    setenv("TRANSCRIPTOR_TAP_CHILD", "1", 1)
    let path = Bundle.main.executablePath ?? CommandLine.arguments[0]
    let started = posix_spawn(&child, path, nil, &attrs, CommandLine.unsafeArgv, environ)
    if started != 0 {
        FileHandle.standardOutput.write("{\"error\": \"posix_spawn failed (\(started))\"}\n".data(using: .utf8)!)
        exit(1)
    }
    for sig in [SIGTERM, SIGINT] {
        signal(sig) { s in kill(child, s) }  // the reader stops this one: pass it on
    }
    var status: Int32 = 0
    while waitpid(child, &status, 0) == -1 && errno == EINTR {}
    exit(status & 0x7f == 0 ? (status >> 8) & 0xff : 1)
}

func say(_ object: [String: Any]) {
    var line = try! JSONSerialization.data(withJSONObject: object)
    line.append(0x0A)
    FileHandle.standardOutput.write(line)
}

func check(_ status: OSStatus, _ what: String) {
    if status != noErr {
        say(["error": "\(what) failed (OSStatus \(status))"])
        exit(1)
    }
}

func address(_ selector: AudioObjectPropertySelector) -> AudioObjectPropertyAddress {
    AudioObjectPropertyAddress(mSelector: selector, mScope: kAudioObjectPropertyScopeGlobal,
                               mElement: kAudioObjectPropertyElementMain)
}

func property<T>(_ object: AudioObjectID, _ selector: AudioObjectPropertySelector, _ value: inout T, _ what: String) {
    var addr = address(selector)
    var size = UInt32(MemoryLayout<T>.size)
    check(withUnsafeMutablePointer(to: &value) { AudioObjectGetPropertyData(object, &addr, 0, nil, &size, $0) }, what)
}

func string(_ object: AudioObjectID, _ selector: AudioObjectPropertySelector, _ what: String) -> String {
    var value: Unmanaged<CFString>?
    property(object, selector, &value, what)
    return value!.takeRetainedValue() as String
}

let probe = CommandLine.arguments.contains("--probe")

// The default output device clocks the aggregate device that carries the tap
var output = AudioObjectID(kAudioObjectUnknown)
property(AudioObjectID(kAudioObjectSystemObject), kAudioHardwarePropertyDefaultOutputDevice, &output, "default output")
let outputUID = string(output, kAudioDevicePropertyDeviceUID, "output UID")
let outputName = string(output, kAudioObjectPropertyName, "output name")

let tap = CATapDescription(stereoGlobalTapButExcludeProcesses: [])
tap.uuid = UUID()
tap.muteBehavior = .unmuted  // the Mac keeps playing as usual
tap.isPrivate = true
tap.name = "transcriptor"
var tapID = AudioObjectID(kAudioObjectUnknown)
check(AudioHardwareCreateProcessTap(tap, &tapID), "AudioHardwareCreateProcessTap")
var format = AudioStreamBasicDescription()
property(tapID, kAudioTapPropertyFormat, &format, "tap format")
let channels = Int(format.mChannelsPerFrame)
let interleaved = format.mFormatFlags & kAudioFormatFlagIsNonInterleaved == 0
guard format.mFormatID == kAudioFormatLinearPCM, format.mFormatFlags & kAudioFormatFlagIsFloat != 0,
      format.mBitsPerChannel == 32 else {
    say(["error": "tap format not float32: id \(format.mFormatID), flags \(format.mFormatFlags), bits \(format.mBitsPerChannel)"])
    exit(1)
}

let description: [String: Any] = [
    kAudioAggregateDeviceNameKey: "transcriptor tap",
    kAudioAggregateDeviceUIDKey: UUID().uuidString,
    kAudioAggregateDeviceMainSubDeviceKey: outputUID,
    kAudioAggregateDeviceIsPrivateKey: true,
    kAudioAggregateDeviceIsStackedKey: false,
    kAudioAggregateDeviceTapAutoStartKey: true,
    kAudioAggregateDeviceSubDeviceListKey: [[kAudioSubDeviceUIDKey: outputUID]],
    kAudioAggregateDeviceTapListKey: [[kAudioSubTapDriftCompensationKey: true, kAudioSubTapUIDKey: tap.uuid.uuidString]],
]
var aggregate = AudioObjectID(kAudioObjectUnknown)
check(AudioHardwareCreateAggregateDevice(description as CFDictionary, &aggregate), "AudioHardwareCreateAggregateDevice")

func cleanUp() {
    AudioHardwareDestroyAggregateDevice(aggregate)
    AudioHardwareDestroyProcessTap(tapID)
}

func deviceRate() -> UInt32 {
    var rate = Float64(0)
    property(aggregate, kAudioDevicePropertyNominalSampleRate, &rate, "device rate")
    return UInt32(rate.rounded())
}

let queue = DispatchQueue(label: "transcriptor.tap", qos: .userInteractive)
var rate = deviceRate()  // read and changed on `queue` only, as the buffers are
var rateAddress = address(kAudioDevicePropertyNominalSampleRate)
check(AudioObjectAddPropertyListenerBlock(aggregate, &rateAddress, queue) { _, _ in rate = deviceRate() },
      "listen to the device rate")

if probe {
    FileHandle.standardError.write("tap format: \(format.mSampleRate) Hz, \(channels) channels, interleaved \(interleaved), flags \(format.mFormatFlags); device: \(rate) Hz; output \(outputName)\n".data(using: .utf8)!)
}

let out = FileHandle.standardOutput
var probed = 0
var procID: AudioDeviceIOProcID?
check(AudioDeviceCreateIOProcIDWithBlock(&procID, aggregate, queue) { _, input, _, _, _ in
    let buffers = UnsafeMutableAudioBufferListPointer(UnsafeMutablePointer(mutating: input))
    if probe {
        let layout = buffers.map { "\($0.mNumberChannels) ch, \($0.mDataByteSize) bytes" }.joined(separator: "; ")
        FileHandle.standardError.write("buffers: \(buffers.count): \(layout) at \(rate) Hz\n".data(using: .utf8)!)
        probed += 1
        if probed == 5 { cleanUp(); exit(0) }
        return
    }
    // The tap's buffers come last (an output device with inputs of its own would put them first)
    var block = Data()
    var hz = rate.littleEndian
    if interleaved {
        guard let buffer = buffers.last, let data = buffer.mData else { return }
        let frames = Int(buffer.mDataByteSize) / (4 * channels)
        var count = UInt32(frames).littleEndian
        block.append(Data(bytes: &count, count: 4))
        block.append(Data(bytes: &hz, count: 4))
        block.append(Data(bytes: data, count: frames * channels * 4))
    } else {
        let planes = Array(buffers.suffix(channels))
        guard planes.count == channels, planes.allSatisfy({ $0.mData != nil }) else { return }
        let frames = Int(planes[0].mDataByteSize) / 4
        var count = UInt32(frames).littleEndian
        block.append(Data(bytes: &count, count: 4))
        block.append(Data(bytes: &hz, count: 4))
        var samples = [Float32](repeating: 0, count: frames * channels)
        for (c, plane) in planes.enumerated() {
            let p = plane.mData!.assumingMemoryBound(to: Float32.self)
            for i in 0..<frames { samples[i * channels + c] = p[i] }
        }
        samples.withUnsafeBytes { block.append(contentsOf: $0) }
    }
    out.write(block)
}, "AudioDeviceCreateIOProcIDWithBlock")

let stop = DispatchSource.makeSignalSource(signal: SIGTERM, queue: .main)
signal(SIGTERM, SIG_IGN)
stop.setEventHandler { cleanUp(); exit(0) }
stop.resume()

if !probe {
    say(["name": "system audio (\(outputName))", "rate": Int(rate), "channels": channels])
}
check(AudioDeviceStart(aggregate, procID), "AudioDeviceStart")
dispatchMain()
