// Batch text-to-speech with Apple's AVSpeechSynthesizer, so Siri/premium voices (e.g. Riya) can be used.
//   swift tts.swift <voice identifier> <rate 0..1> <jobs.json>
// jobs.json = [["out.caf", "text"], ...]. Each text is spoken as ONE utterance (natural phrasing), and
// the word timings are written next to the audio as out.json: [[char location, char length, sample], ...]
// Run it as a script: a compiled binary in a temp folder does not get access to the installed voices.
import AVFoundation

let args = CommandLine.arguments
guard args.count == 4,
      let voice = AVSpeechSynthesisVoice.speechVoices().first(where: { $0.identifier == args[1] }) else {
    print("voice not found:", args.count > 1 ? args[1] : "?")
    exit(1)
}
let rate = Float(args[2])!
let jobs = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: args[3]))) as! [[String]]
let synth = AVSpeechSynthesizer()

for job in jobs {
    let u = AVSpeechUtterance(string: job[1])
    u.voice = voice
    u.rate = rate
    var file: AVAudioFile? = nil
    var bytesPerFrame = 4
    var sampleRate = 0.0
    var marks: [[Int]] = []
    var done = false
    synth.write(u, toBufferCallback: { buf in
        guard let pcm = buf as? AVAudioPCMBuffer else { return }
        if pcm.frameLength == 0 { done = true; return }
        if file == nil {
            bytesPerFrame = Int(pcm.format.streamDescription.pointee.mBytesPerFrame)
            sampleRate = pcm.format.sampleRate
            file = try? AVAudioFile(forWriting: URL(fileURLWithPath: job[0]), settings: pcm.format.settings,
                                    commonFormat: pcm.format.commonFormat, interleaved: pcm.format.isInterleaved)
        }
        try? file?.write(from: pcm)
    }, toMarkerCallback: { ms in
        for m in ms where m.mark == .word {
            marks.append([m.textRange.location, m.textRange.length, m.byteSampleOffset])
        }
    })
    let t0 = Date()
    while !done && Date().timeIntervalSince(t0) < 60 { RunLoop.current.run(until: Date().addingTimeInterval(0.05)) }
    file = nil
    let words = marks.map { [$0[0], $0[1], $0[2] / max(1, bytesPerFrame)] }
    let jp = (job[0] as NSString).deletingPathExtension + ".json"
    try! JSONSerialization.data(withJSONObject: ["sample_rate": sampleRate, "words": words] as [String: Any]).write(to: URL(fileURLWithPath: jp))
    print("ok", job[0])
}
