# Intel vs AMD · Technical validation

The master passed a complete FFmpeg decode with errors treated as fatal. FFprobe found 5,400 video frames and 5,400 distinct presentation timestamps. All adjacent timestamps differ by exactly 1/60 second. Both streams start at zero and run for 90.000 seconds.

| Property | Result |
|---|---|
| Video | 1920 × 1080, progressive, 60 fps constant |
| Encoder | libx264 High, CRF 17, veryfast, 120-frame maximum GOP |
| Color | YUV 4:2:0, limited range, BT.709 primaries, transfer and matrix |
| Audio | AAC-LC stereo, 48 kHz, 256 kb/s target |
| Integrated loudness | -14.07 LUFS |
| True peak after AAC | -1.68 dBTP |
| Loudness range | 2.30 LU |
| MP4 size | 50,077,701 bytes |

## Image checks

All 5,400 decoded images were reduced to 96 × 54 for a luma variance check. No unexpectedly flat frames were found outside the authored fade and reflection windows. The contact sheet includes 20 frames, and the transition sheet samples five positions around each of eight cuts. The opening and closing graphite frames and the brief white reflections are intentional.

## Relative score checks

Percentages use the lower raw score as denominator. The gaming indices preserve TechSpot's published integer differences.

- Cinebench R23 Multi-Core   18.5%   Intel
- V-Ray   11.4%   Intel
- Monster   19.5%   Intel
- Junkshop   14.2%   Intel
- Classroom   5.3%   Intel
- Medium   13.0%   AMD
- Ultra   9.0%   AMD

## Master SHA-256

`76b3d072011bc6a223aeede7fa04ed385f8af1f212a6bdc46d8b333040d3cf3b`

## Delivery review

The draft, the final 20-frame sheet and all 40 transition samples were inspected. The browser copy passed a Chromium check for forward and reverse seeking across three chapters, continued playback and 23 loaded caption cues. The preview is a lightweight 960 × 540, 30 fps derivative. The master carries the full frame rate and resolution. The English captions are separate for upload and switchable in the browser player.
