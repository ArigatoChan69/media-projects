"""Build the production record for the approved, reviewed five edits."""
from transcribe import stamp,Path,save,json
q=json.load(open('reports/quality_control.json'))
cuts=[json.loads(p.read_text()) for p in sorted(Path('output/metadata').glob('*.json'))]
play=json.load(open('reports/playback_check.json'))
assert len(q)==len(cuts)==len(play)==5 and all(x['passed'] for x in q)
assert all(not p['events'] for p in play)
for c,a,p in zip(cuts,q,play):
    assert a['sha256']==c['sha256'] and p['file']==a['file']
out=['''# Marzuki TikTok Studio · Production report

**Five portrait masters passed the technical tests.** The files are ready for private editorial review. No video was published. Before posting, confirm permission for the interview and check [six short passages](listening_notes.md) in the [39-second audio review](listening_review.wav). The checks included frame inspection and automatic analysis of the audio. No human listening or continuous human viewing took place.

## The five cuts

All times in this table are on the [original programme](https://www.youtube.com/live/mxgRNtWgDvM). Each out point is exclusive. The [edit list](../analysis/selected_clips.json) includes exact source frame numbers and the first output frame of every segment. The metadata uses the measured MP4 container duration, which can differ from the video frame count by less than a millisecond.

| Film and post copy | Source in – out | Duration | Cover frame |
|---|---|---:|---:|''']
for c in cuts:
    intervals='<br>'.join(s['source_in']+' – '+s['source_out_exclusive'] for s in c['segments'])
    out.append(f"| [{c['number']:02} · {c['title']}](../{c['files']['mp4']}) · [copy](../output/metadata/{c['stem']}.json) | {intervals} | {c['duration_seconds']:.3f} s | [{c['cover_frame']}](../{c['files']['cover']}) |")
out.append('''
### Editorial review

1. **The hospital visit.** The phrase about being in prison and the short context label establish the situation in the first shot. After 2.736 seconds, the edit skips his account of arranging the visit and the intervening discussion of officials. The two passages come from the same answer and stay in source order. The half hour at the hospital gives the viewer a concrete measure of the visit. The warm serif accent stays small. The music falls away before the closing prayer. The Malay title avoids making a quotation out of a suggested headline. Check the two readings in the listening guide.
2. **Losing track of time.** The interviewer asks about his lowest point. The isolation and the call to prayer explain why the light mattered. The figure “24 JAM” gets one brief accent. The ending includes Anwar’s description of the officers as polite, preserving the distinction he makes between the conditions and the people. The profile cut is tight but leaves his mouth visible. Check the phrase immediately before “azan”.
3. **Relationship advice.** The “Nasihat cinta” label gives the opening “Alhamdulillah” a subject. The exchange moves from patience with parents to sincerity in love. The pointing gesture and “DUA MINGGU” carry the punchline. The host’s response and a simultaneous view of both men laughing finish it. The split draws from one original wide frame at each instant. The cover stops before the joke. The quick overlapping response merits a listen.
4. **Giving credit to Azizah.** The everyday detail about his wife being a doctor starts the story. The work schedule explains why he credits her for raising the children. Her name receives the visual emphasis and the score recedes. The final thought about the father he wanted to be gives the clip a clear ending. English words such as “break” and “family” stay in the Malay phrasing. Check the verbs around the family discussion.
5. **Office and accountability.** The opening line stands on its own and was recovered in the source and final audio passes. The sequence keeps his rejection of hatred and corruption and his willingness to accept criticism. At 34.668 seconds the edit omits an example about meeting students at universities, then resumes the same answer on what he can improve. It ends on “kekurangan dan kelemahan”. The darker, square caption plates, slower cuts and original studio image keep the focus on his account. No campaign branding was added.

All five use the original voices and recorded reactions at original speed. Three are unbroken excerpts. The two shortened answers contain no reordering or imported response. The labels on 01, 03 and 04 are editorial context, separate from speech and omitted from the SRTs. The first frame has text in every film. There is no stock footage, recreated event, generated likeness, borrowed music, voice replacement, added watermark or end card.

## Sources and selection

The programme **SembangOhhYeahh | Khas bersama Anwar Ibrahim** came from the Anwar Ibrahim YouTube channel. The local interview is 1:16:26.448, 1920 × 1080 VP9, limited-range Rec.709 at 30000/1001 fps with 48 kHz Opus. The source copy retains the compressed tracks. The public metadata listed Malay captions and no chapters. The [probe](../analysis/livestream_probe.json) and [source metadata](../analysis/mxgRNtWgDvM.json) are retained.

The [Nate Herk Short](https://youtube.com/shorts/CV-k6rPJvJY) was inspected from 1080 × 1920 AV1 at 60 fps, 50.888 seconds. The [longer demonstration](https://www.youtube.com/watch?v=7jHXoPGnA4c) was sampled at 1280 × 720 AV1, 30 fps, 1,162.268 seconds. Both have 48 kHz Opus. Caption requests for the references were rate-limited. Their images, chapter information where provided, and the Short’s mixed audio still allowed style analysis. See the [observations and limits](../analysis/reference_style_report.md) and [reusable profile](../analysis/reference_style_profile.json). The useful features were dark phrase backings, timed emphasis and the relationship between proof and speech. Here the faces and gestures provide that evidence. The original camera timing generally serves the interview better than a new layout every second.

The complete [timed text](../analysis/full_transcript.txt) and 9,817 [caption tokens](../analysis/word_timestamps.json) come from the Malay automatic track. Word ends are estimated. They are search aids and retain recognition errors, including names. A separate [small-model pass](../analysis/whisper_small.json) processed the entire audio in five-minute CPU INT8 windows with voice activity detection. Selected passages received large-v3-turbo checks, narrow [spot checks](../analysis/speech_spots.json) and another pass over the [finished AAC](../analysis/encoded_speech_check.json). The edited [dialogue](../scripts/dialogue.txt) uses the resulting evidence, earlier context and normal Malay spelling. The final SRTs are phrase-timed captions with conversational wording and light removal of filler. They are unsuitable as certified transcripts.

### Nineteen candidates

The ranking uses the requested weights of 20% each for opening and clarity, 15% each for emotion and narrative, 10% each for authenticity and visual potential, and 5% each for ending and replay. These are editorial judgements. No audience or platform performance has been forecast. All five priority moments were retained. The [scoring detail](../analysis/candidate_rankings.json) contains the individual marks and surrounding automated text. Search windows below may be longer than the actual edits.

| Rank | Topic | Search start | Score / 100 | Film | Reason |
|---:|---|---|---:|---|---|''')
for idx,row in enumerate(json.load(open('analysis/candidate_rankings.json'))['rankings'],1):
    out.append(f"| {idx} | {row['topic']} | {stamp(row['window'][0])[:8]} | {row['score']:.1f} | {row['selected_as'] or '—'} | {row['decision']} |")
out.append('''
## Technical acceptance

[Per-file checks and hashes](quality_control.json) · [Normal-speed decoder logs](playback_check.json) · [Licensing ledger](asset_ledger.csv)

| Film | Decoded frames | Frames on review sheets | Subtitle cues | LUFS-I | Peak dBTP | AAC kb/s | Max. audio offset | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---|''')
for i,a in enumerate(q,1):
    v=a['video'];s=a['sound'];t=a['subtitles']
    out.append(f"| {i:02} | {v['decoded_frames']} | {len(v['sampled_frames'])} | {t['cues']} | {s['integrated_lufs']:.2f} | {s['true_peak_dbtp']:.2f} | {a['audio_bps']/1000:.1f} | {s['largest_lag_ms']:.3f} ms | Pass |")
out.append('''
- **Picture.** Each MP4 is 1080 × 1920, square pixels, 9:16, H.264 High, 8-bit yuv420p, Rec.709 SDR with limited range. libx264 used medium, CRF 17, GOP limit 60 and native 30000/1001 fps. The moov atom precedes the media. There was one lossy picture encode. Header-only remuxing supplied explicit AVC and MP4 colour fields. No intermediate proxy or interpolated frames are in the masters.
- **Framing.** OpenCV YuNet detections and luma changes informed 40 shot entries. Camera centres were chosen per angle, with smooth movement on sustained leans and restrained changes in zoom. Frame-by-frame YUV sampling keeps the source studio grade. Warmth in the family edits comes from the existing lights and type. A 9:16 extraction from a 1080-line landscape image inevitably enlarges a narrow part of the original. The tight profiles have less fine detail than a native vertical camera.
- **Visual inspection.** The decoder read 6,099 frames with no corrupt or black frames and no freeze over the threshold. A second FFmpeg read at approximately 1× found no black interval of 50 ms, freeze of 0.5 seconds or silence under −52 dB for 1.2 seconds. Review included the styled prototypes and 515 frames on final contact sheets, including openings, camera cuts, caption changes, emphasis, closing frames and laughter. The PNGs were compared pixel for pixel to separately decoded frame selections. The frame numbers on the review sheets are absent from the deliverables.
- **Text.** The 109 timed SRT cues match the composition text and time boundaries. Animated emphasis changes case and colour for the two number accents. The shortest cue is 0.667 seconds. Across 711 layer and position checks, the nearest visible edges left at least 88 px left, 188 px right, 1,087 px top and 388 px bottom. The smallest base phrase type is 69 px. Different platform interfaces may still cover part of an image. Profiles were repositioned and the host’s opening caption lowered after inspection.
- **Sound.** Source dialogue was high-passed at 64 Hz, lightly equalised and compressed at 1.65:1 with short edge fades. The synthesised score follows the dialogue envelope. Its measured RMS sits 22–24 dB below the dialogue over each film. A short tone marks the continuous light and a quiet pop marks the joke. Two-pass loudness processing targeted −14 LUFS with −1.8 dBTP headroom before 48 kHz stereo AAC encoding at a nominal 256 kb/s. The table gives actual variable rates and post-encode loudness.
- **Sync.** At 54 positions, the final mono downmix was compared by cross-correlation with the corresponding original one-second window. The largest offset was 8.438 ms against a 33.37 ms frame. One pause near 9.74 s in 01 has low correlation. Neighbouring speech aligns. Stream lengths agree within 0.57 ms. Waveform checks provide evidence of alignment but cannot judge every lip movement, mix choice or word.

## Tools, skills and recovery

Work ran locally on Debian 13 x86-64 with four logical CPUs, about 8 GiB memory, 4 GiB swap and no usable GPU. One final render ran at a time. Python 3.13.5 used an isolated environment, with Node 22.23.3 and headless Chromium for local caption composition. Installed tools include FFmpeg and ffprobe 7.1.6, yt-dlp 2026.12.12, faster-whisper 1.2.1, CTranslate2 4.9.3, PyAV 19.1.0, OpenCV 5.1.0.95, Pillow, NumPy, SciPy, and the [locked Python dependencies](../requirements.lock). The [Node lockfile](../package-lock.json) pins @hyperframes/core 0.10.46, GSAP 3.15.1 and puppeteer-core 24.43.1. HyperFrames resolved timings and supplied the browser runtime. GSAP controlled transitions. Transparent text states were composited locally with the original pixels.

The installed skill-creator guidance and validators were used for the project skills. The video-understanding guidance informed inspection. Media analysis stayed local. The official [HyperFrames](https://github.com/heygen-com/hyperframes) skill and caption, overlay, motion and vertical references informed the templates. The seven project skills below document the working scripts and review decisions. All seven passed the Codex skill structure check. They were created as reusable project guidance during production. No separate agents or paid services ran.
''')
for d in sorted(Path('.agents/skills').iterdir()):
    out.append(f"- [{d.name}](../{d}/SKILL.md)")
out.append('''
The first Whisper runs stopped early. Cached blocks and a local process independent of the shell allowed transcription to finish. Fractional-rate caption seeking was corrected before rendering. The colour header issue was fixed without a second picture encode and the final probes confirm all three Rec.709 fields. See [production status](../production_status.json) and [regeneration instructions](../README.md).

## Use and permissions

The supplied brief identifies the interview for this edit. No separate licence or evidence of permission to republish accompanied it. Confirm the rights holder’s terms before posting. Programme, channel, URL and source windows are recorded for each clip. The reference videos contributed no footage or sound. Montserrat, Inter and Lora use SIL OFL 1.1. The offline YuNet detector has an MIT notice. Copies accompany the files in [licences](../assets/licences). The five instrumental beds and two accents were synthesised locally without third-party samples. This package does not contain source or reference video copies. The private workspace retains them for regeneration.
''')
Path('reports/production_report.md').write_text('\n'.join(out)+'\n')
