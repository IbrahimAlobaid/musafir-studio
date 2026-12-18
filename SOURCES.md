# Source map

[The catalog](skills/musafir-studio/catalog.json) records immutable revisions and SHA-256 digests. The installer fetches these repositories directly from their owners. Their source files, demos and media are excluded from this distribution.

| Library | Verified entry | Upstream terms |
| --- | --- | --- |
| [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar/tree/439b98af08b04400f8fd8a8dd19cd773c0c96532) | [plugin/skills/lemo-opuscar/SKILL.md](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/plugin/skills/lemo-opuscar/SKILL.md) | [License](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/LICENSE) |
| [pixelfx](https://github.com/patch-gg/pixelfx/tree/5294518ce7c72e48b6100a744596e0acf57f2826) | [skills/pixelfx/SKILL.md](https://github.com/patch-gg/pixelfx/blob/5294518ce7c72e48b6100a744596e0acf57f2826/skills/pixelfx/SKILL.md) | [License](https://github.com/patch-gg/pixelfx/blob/5294518ce7c72e48b6100a744596e0acf57f2826/LICENSE) |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft/tree/16e66b021d9d33096c06a45afcfe5615e581dc72) | [SKILL.md](https://github.com/Vincentwei1021/video-shotcraft/blob/16e66b021d9d33096c06a45afcfe5615e581dc72/SKILL.md) | [License](https://github.com/Vincentwei1021/video-shotcraft/blob/16e66b021d9d33096c06a45afcfe5615e581dc72/LICENSE) |
| [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender/tree/4cae3ff6fd797c89a04a954a27f837d7dbcebc78) | [README.md](https://github.com/ahujasid/mcp-for-blender/blob/4cae3ff6fd797c89a04a954a27f837d7dbcebc78/README.md) | [License](https://github.com/ahujasid/mcp-for-blender/blob/4cae3ff6fd797c89a04a954a27f837d7dbcebc78/LICENSE) |

Review repository-specific notices before reusing assets or redistributing code. In particular, Lemo Opuscar publishes per-file terms in [REUSE.toml](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/REUSE.toml), PixelFX provides a [notice file](https://github.com/patch-gg/pixelfx/blob/5294518ce7c72e48b6100a744596e0acf57f2826/NOTICE.md), and Video ShotCraft provides [shot attribution](https://github.com/Vincentwei1021/video-shotcraft/blob/16e66b021d9d33096c06a45afcfe5615e581dc72/references/shots/ATTRIBUTION.md).

Optional applications and packages have their own terms. See [Remotion](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md), [Blender](https://www.blender.org/), [Manim Community](https://github.com/ManimCommunity/manim), [FFmpeg](https://ffmpeg.org/), [librosa](https://github.com/librosa/librosa) and [React Three Rapier](https://github.com/pmndrs/react-three-rapier).

The skill guides are self-contained project instructions. Any credit required for a finished video depends on the actual tools, media and fonts used in that project.

## Speech editing resources

The [resource manifest](skills/musafir-studio/payload/speech-driven-editing/resources.py) contains the exact download URLs and SHA-256 checksums. The repository contains the editing code and guides. Weights and demo stills are retrieved separately when requested.

| Use | Source |
| --- | --- |
| Speech recognition | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) and [Systran faster-whisper-small](https://huggingface.co/Systran/faster-whisper-small/tree/536b0662742c02347bc0e980a01041f333bce120) |
| Palm tracking and face detection | [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python) and [OpenCV](https://github.com/opencv/opencv) |
| Foreground extraction | [Robust Video Matting](https://github.com/PeterL1n/RobustVideoMatting) MobileNetV3 fp32 [model release](https://github.com/PeterL1n/RobustVideoMatting/releases/tag/v1.0.0) and [ONNX Runtime](https://github.com/microsoft/onnxruntime) |
| Demo brand icons | [Lobe Icons static PNG 2.13.0](https://www.npmjs.com/package/@lobehub/icons-static-png/v/2.13.0), OpenAI and Claude marks |
| Demo Moon | [NASA Goddard Scientific Visualization Studio, Moon Phase and Libration, 2025](https://svs.gsfc.nasa.gov/5415/), visualization by Ernie Wright |
| Demo galaxy | [NASA/JPL-Caltech, The Infrared Face of the Andromeda Galaxy, PIA26276](https://images.nasa.gov/details/PIA26276) |

Before distributing a film or a runtime package, review the relevant model, library, font and asset licenses. Check the [RVM license](https://github.com/PeterL1n/RobustVideoMatting/blob/master/LICENSE), [NASA media guidance](https://www.nasa.gov/nasa-brand-center/images-and-media/) and the applicable trademark guidelines. Use authorized artwork and give credit for the assets actually used.
