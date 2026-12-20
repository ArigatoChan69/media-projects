# Sources and measurement notes

## Hardware

* [Intel Core Ultra 5 225F specifications](https://www.intel.com/content/www/us/en/products/sku/241069/intel-core-ultra-5-processor-225f-20m-cache-up-to-4-90-ghz/specifications.html) give Arrow Lake, six Performance-cores, four Efficient-cores, ten threads, 4.9 GHz maximum turbo, 20 MB Intel Smart Cache, 65 W Processor Base Power, 121 W Maximum Turbo Power and FCLGA1851.
* [AMD Ryzen 5 7500F specifications](https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-5-7500F.html) give Zen 4, six cores, twelve threads, up to 5 GHz boost, 32 MB L3, 65 W default TDP and AM5. Both builds need discrete graphics for display.
* [ComputerBase's 225F and 235 review](https://www.computerbase.de/artikel/prozessoren/intel-core-ultra-5-225f-235-test.92075/) provides additional platform context. Its scores are excluded from the two featured test sets.

Clock limits describe peaks. The power terms are vendor specifications with distinct definitions. The film makes no claim about measured consumption, thermals or actual cooler performance. None of these sources supplies a comparable longitudinal failure study of these parts. The reliability conclusion is limited to the available evidence.

## Rendering

The [iHAVECPU comparison](https://www.youtube.com/watch?v=uNiMBPwBVio) contains a result summary in the video description. The production checked each Cinebench, V-Ray and Blender entry there. The tests were not rerun. The description lists an ASRock H810M-X for Intel and A620AM-H2 for AMD, along with an RTX 5060 Ti 16 GB and 32 GB DDR5-5600. The source gives scores without a complete version, repetition and uncertainty record for every workload. The film uses generic score units where appropriate. No elapsed render time is inferred.

The two main tracks use a common 0–18,000 plotting range. Each row is a new workload, so only compare within a row. All three Blender rows use a 0–110 range and retain six decimal places for arithmetic. Display values round to two decimal places. The house and its rendering passes were created for this film. Its performance was never scored.

## Games

[TechSpot's review and 12-game average](https://www.techspot.com/review/3070-intel-core-ultra-5-225f/#12_Game_Average) report the Ryzen lead at medium and ultra using the geometric mean. The test configuration lists an Asus ROG Astral RTX 5090 OC. Intel ran on a Z890 Hero with DDR5-8200 CL40, AMD on an X670E Master with DDR5-6000 CL30, both with 32 GB. The written summary supplies rounded advantages of 13% and 9%. The index reconstructs those margins with Intel at 100 for each preset. Both charts span 0–120. Cross-preset frame rates cannot be recovered from these indices. Game selection, GPU, graphics settings, memory and resolution affect outcomes.

In both sections the lead equals 100 × (higher score / lower score − 1). All input rows, units, sources and ordering are in [the dataset](data/Benchmark_Data.json).

## Original production and licenses

All motion art, CPU illustrations, car, environment, model geometry, score and sound effects were built for the project. Package engravings and codes are artistic representations. Brand names belong to their respective owners. No third-party footage or soundtrack is included.

* Voice uses local [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) Apache-2.0 weights via [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0), blending am_michael and am_fenrir. The editable WAV takes are included. Model weights are excluded from the source archive.
* Inter Display and DejaVu Sans Mono are copied from the local Debian font packages. See assets/inter-license and assets/dejavu-license.
* Reference manuals include [Blender Python 4.3](https://docs.blender.org/api/4.3/bpy.types.Camera.html), [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html#loudnorm) and FFmpeg 7.1.6 local filter help.
