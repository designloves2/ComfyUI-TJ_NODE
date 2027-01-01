// TJ_NODE Floating Launcher Registry - TEST
// Easy edit file.
// Add / remove / move nodes here only.

export const TJ_LAUNCHER_CATEGORIES = [
  "Wireless",
  "Utility",
  "Image",
  "Reference",
  "Preview",
  "Video",
  "LLM",
  "LoRA",
  "Sampling",
  "Generator"
];

export const TJ_QUICK_NODES = [
  "Set Node (TJ)",
  "Get Node (TJ)",
  "Multi Get Node (TJ)"
];

export const TJ_LAUNCHER_NODES = [
  // Wireless
  { category: "Wireless", title: "Set Node (TJ)", type: "Set Node (TJ)" },
  { category: "Wireless", title: "Get Node (TJ)", type: "Get Node (TJ)" },
  { category: "Wireless", title: "Multi Router(TJ)", type: "Multi Router(TJ)" },
  { category: "Wireless", title: "Multi Get Node (TJ)", type: "Multi Get Node (TJ)" },
  { category: "Wireless", title: "Send (TJ)", type: "Send (TJ)" },
  { category: "Wireless", title: "Send Point (TJ)", type: "Send Point (TJ)" },
  { category: "Wireless", title: "Multi Switch (TJ)", type: "Multi Switch (TJ)" },

  // Utility
  { category: "Utility", title: "Queue Loop (TJ)", type: "Queue Loop (TJ)" },
  { category: "Utility", title: "Prompt Text (TJ)", type: "Prompt Text (TJ)" },
  { category: "Utility", title: "Smart Converter (TJ)", type: "Smart Converter (TJ)" },
  { category: "Utility", title: "Text Concatenate (TJ)", type: "Text Concatenate (TJ)" },
  { category: "Utility", title: "Shortcut Launcher (TJ)", type: "Shortcut Launcher (TJ)" },
  { category: "Utility", title: "Multi Model Selecter (TJ)", type: "Multi Model Selecter (TJ)" },
  { category: "Utility", title: "Model Set Loader (TJ)", type: "Model Set Loader (TJ)" },
  { category: "Utility", title: "Time Segment List (TJ)", type: "Time Segment List (TJ)" },
  { category: "Utility", title: "Go & Stop (TJ)", type: "Go & Stop (TJ)" },
  { category: "Utility", title: "Save Text File (TJ)", type: "Save Text File (TJ)" },
  { category: "Utility", title: "Index LoRA Loader (TJ)", type: "Index LoRA Loader (TJ)" },
  { category: "Utility", title: "Index LoRA Loader Counter (TJ)", type: "Index LoRA Loader Counter (TJ)" },
  { category: "Utility", title: "LED Display (TJ)", type: "LED Display (TJ)" },
  { category: "Utility", title: "Universal Calculator (TJ)", type: "Universal Calculator (TJ)" },
  { category: "Utility", title: "Video Grid Comparer (TJ)", type: "Video Grid Comparer (TJ)" },
  { category: "Utility", title: "Resolution (TJ)", type: "Resolution (TJ)" },
  { category: "Utility", title: "Camera Control (TJ)", type: "TJ_CameraPanel" },
  { category: "Utility", title: "PromptDBSave(TJ)", type: "PromptDBSave(TJ)" },
  { category: "Utility", title: "PromptDBLoader(TJ)", type: "PromptDBLoader(TJ)" },
  { category: "Utility", title: "PromptDBBridge(TJ)", type: "PromptDBBridge(TJ)" },
  { category: "Utility", title: "MiniMax H3 Prompt Queue (TJ)", type: "TJ_PromptQueue" },
  { category: "Utility", title: "Free Text Encoder VRAM (TJ)", type: "TJ_FreeTextEncoderVRAM" },

  // Image
  { category: "Image", title: "Multi Image Loader (TJ)", type: "Multi Image Loader (TJ)" },
  { category: "Image", title: "Image Folder Loader (TJ)", type: "TJ_ImageFolderLoader" },
  { category: "Image", title: "Save Image(Primary-TJ)", type: "Save Image(Primary-TJ)" },
  { category: "Image", title: "Save With Original Names (TJ)", type: "Save With Original Names (TJ)" },
  { category: "Image", title: "RTX Deblur (TJ)", type: "TJ_RTXDeblur" },
  { category: "Image", title: "Batch to Multi Image Output(TJ)", type: "Batch to Multi Image Output(TJ)" },
  { category: "Image", title: "Batch to MinimaxH3 (TJ)", type: "Batch to MinimaxH3 (TJ)" },
  { category: "Image", title: "Save & Preview Image (TJ)", type: "Save & Preview Image (TJ)" },
  { category: "Image", title: "Save Image(Suffix-TJ)", type: "Save Image(Suffix-TJ)" },
  { category: "Image", title: "Save Image(Eclipse Suffix-TJ)", type: "Save Image(Eclipse Suffix-TJ)" },
  { category: "Image", title: "Dynamic Image Batch(TJ)", type: "Dynamic Image Batch(TJ)" },
  { category: "Image", title: "Dynamic Image Batch(Eclipse-TJ)", type: "Dynamic Image Batch(Eclipse-TJ)" },
  { category: "Image", title: "Images Compare Sheet - Queue Loop (TJ)", type: "Images Compare Sheet - Queue Loop (TJ)" },
  // RTX Deblur 는 STUDIO_ONE 팩에도 표시 이름이 완전히 같은("RTX Deblur (TJ)")
  // 별도 노드가 있어서, title 이 아니라 이 팩의 실제 등록 키(TJ_NODE_RTXDeblur)를
  // type 에 써서 항상 이 팩 노드로 확정 배치되게 한다.
  { category: "Image", title: "RTX Deblur (TJ)", type: "TJ_NODE_RTXDeblur" },
  { category: "Image", title: "RTX Denoise (TJ)", type: "RTX Denoise (TJ)" },
  { category: "Image", title: "RTX VSR (TJ)", type: "RTX VSR (TJ)" },
  { category: "Image", title: "Skin Retouch (TJ)", type: "TJ_SkinRetouch" },
  { category: "Image", title: "Mask Color Fill (TJ)", type: "TJ_MaskColorFill" },
  { category: "Image", title: "Text Encode Qwen Image 2.1 (TJ)", type: "TJ_TextEncodeQwenImage21" },

  // Reference
  { category: "Reference", title: "MiniMax H3 Reference to Video (TJ)", type: "TJ_H3Reference" },
  { category: "Reference", title: "MiniMax H3 Image to Video (TJ)", type: "TJ_H3ImageToVideo" },
  { category: "Reference", title: "Reference Asset Register (TJ)", type: "TJ_RefAssetRegister" },
  { category: "Reference", title: "Reference Project Save (TJ)", type: "TJ_RefProjectSave" },
  { category: "Reference", title: "Reference Asset Browser (TJ)", type: "TJ_RefAssetBrowser" },

  // Preview
  { category: "Preview", title: "Show Any (TJ)", type: "Show Any (TJ)" },
  { category: "Preview", title: "Smart show (TJ)", type: "Smart show (TJ)" },
  { category: "Preview", title: "TJ Studio ONE — Text Output", type: "TJStudioOneTextOutput" },

  // Video
  { category: "Video", title: "LTX2. TJ Sampler", type: "LTX2. TJ Sampler" },
  { category: "Video", title: "Save & Preview Video (TJ)", type: "Save & Preview Video (TJ)" },
  { category: "Video", title: "Wan SCAIL Extend Sampler (TJ)", type: "Wan SCAIL Extend Sampler (TJ)" },
  { category: "Video", title: "Motion Smooth (TJ)", type: "TJ_MotionSmooth" },
  { category: "Video", title: "Film Grain (TJ)", type: "TJ_FilmGrain" },
  { category: "Video", title: "Create SCAIL-2 Colored Mask (TJ)", type: "TJ_SCAIL2ColoredMask" },
  { category: "Video", title: "LTX25 CLIP GGUF LOADER (TJ)", type: "LTX25 CLIP GGUF LOADER (TJ)" },
  { category: "Video", title: "Video Resize (TJ)", type: "Video Resize (TJ)" },
  { category: "Video", title: "MiniMax H3 Audio Lock (TJ)", type: "TJ_H3_AudioLock" },
  { category: "Video", title: "MiniMax H3 Latent Continuation (TJ)", type: "TJ_H3_LatentContinuation" },
  { category: "Video", title: "MiniMax H3 Save Latent Checkpoint (TJ)", type: "TJ_H3_SaveLatentCheckpoint" },
  { category: "Video", title: "MiniMax H3 Load Latent Checkpoint (TJ)", type: "TJ_H3_LoadLatentCheckpoint" },
  { category: "Video", title: "MiniMax H3 Sequencer (TJ)", type: "TJ_H3_Sequencer" },
  { category: "Video", title: "MiniMax H3 Output (TJ)", type: "TJ_H3_Output" },
  { category: "Video", title: "MiniMax H3 One-Take Sampler (TJ)", type: "TJ_H3_OneTakeSampler" },
  { category: "Video", title: "LTX Director (TJ 2.5)", type: "LTXDirectorTJ25" },
  { category: "Video", title: "LTX Director Guide (TJ 2.5)", type: "LTXDirectorGuideTJ25" },
  { category: "Video", title: "LTX Director Crop Guides (TJ 2.5)", type: "LTXDirectorCropGuidesTJ25" },
  { category: "Video", title: "Clean Latent Slice (TJ 2.5)", type: "CleanLatentSliceTJ25" },
  { category: "Video", title: "LTX Chunk Writer (TJ 2.5)", type: "LTXChunkWriterTJ25" },
  { category: "Video", title: "LTX Chunk Assembler (TJ 2.5)", type: "LTXChunkAssemblerTJ25" },
  { category: "Image", title: "KREA2 UNET GGUF LOADER (TJ)", type: "TJ_NODE_Krea2UnetLoaderGGUF" },
  { category: "Image", title: "KREA2 CLIP GGUF LOADER (TJ)", type: "TJ_NODE_Krea2ClipLoaderGGUF" },

  // LLM
  { category: "LLM", title: "Scene Maker (TJ)", type: "Scene Maker (TJ)" },
  { category: "LLM", title: "Scene Maker Result - pipe(TJ)", type: "Scene Maker Result - pipe(TJ)" },
  { category: "LLM", title: "Prompt Studio (TJ)", type: "Prompt Studio (TJ)" },
  { category: "LLM", title: "Image to Prompt (TJ)", type: "Image to Prompt (TJ)" },
  { category: "LLM", title: "Prompt Enhancer (TJ)", type: "Prompt Enhancer (TJ)" },
  { category: "LLM", title: "Ollama LLM Loader (TJ)", type: "Ollama LLM Loader (TJ)" },
  { category: "LLM", title: "Prompt Show & Locker (TJ)", type: "Prompt Show & Locker (TJ)" },
  { category: "LLM", title: "LLM Content Quality Controller (TJ)", type: "LLM Content Quality Controller (TJ)" },
  { category: "LLM", title: "TQD Score Estimate (TJ)", type: "TQD Score Estimate (TJ)" },
  { category: "LLM", title: "LLM (TJ)", type: "TJ_CustomLLM" },
  { category: "LLM", title: "LLM Chat (TJ)", type: "TJ_LLMChat" },

  // LoRA
  { category: "LoRA", title: "Krea2 LoRA Analyzer (TJ)", type: "Krea2 LoRA Analyzer (TJ)" },
  { category: "LoRA", title: "Klein 4B LoRA Analyzer (TJ)", type: "Klein 4B LoRA Analyzer (TJ)" },
  { category: "LoRA", title: "Klein 9B LoRA Analyzer (TJ)", type: "Klein 9B LoRA Analyzer (TJ)" },
  { category: "LoRA", title: "Z-Image LoRA Analyzer (TJ)", type: "Z-Image LoRA Analyzer (TJ)" },

  // Sampling
  { category: "Sampling", title: "Enhanced KSampler (TJ)", type: "Enhanced KSampler (TJ)" },

  // Generator
  { category: "Generator", title: "Flux2 Klein 4B/9B (TJ)", type: "Flux2 Klein 4B/9B (TJ)" },
  { category: "Generator", title: "Z-Image Turbo (TJ)", type: "Z-Image Turbo (TJ)" },
  { category: "Generator", title: "ZIT ControlNet (TJ)", type: "ZIT ControlNet (TJ)" },

  // ONE STUDIO (ComfyUI-TJ_NODE_STUDIO_ONE 팩의 올인원 생성 패널들 — 그 팩이
  // 설치돼 있어야 실제로 배치 가능하고, 없으면 목록에 "missing"으로 회색 표시된다)
  { category: "Generator", title: "Flux.2 Klein ONE STUDIO (TJ)", type: "Flux.2 Klein ONE STUDIO (TJ)" },
  { category: "Generator", title: "Z-Image ONE STUDIO (TJ)", type: "Z-Image ONE STUDIO (TJ)" },
  { category: "Generator", title: "Krea 2 ONE STUDIO (TJ)", type: "Krea 2 ONE STUDIO (TJ)" },
  { category: "Generator", title: "Qwen Image Edit 2511 ONE STUDIO (TJ)", type: "Qwen Image Edit 2511 ONE STUDIO (TJ)" },
  { category: "Generator", title: "SDXL ONE STUDIO (TJ)", type: "SDXL ONE STUDIO (TJ)" },
  { category: "Generator", title: "MiniMax H3 ONE STUDIO (TJ)", type: "MiniMax H3 ONE STUDIO (TJ)" },
  { category: "Generator", title: "MusicMaker ONE STUDIO (TJ)", type: "MusicMaker ONE STUDIO (TJ)" },
  { category: "Generator", title: "Anima ONE STUDIO (TJ)", type: "Anima ONE STUDIO (TJ)" },
  { category: "Generator", title: "QWEN IMAGE 2.1 ONE STUDIO (TJ)", type: "QwenImage21OneTJNode" },
  { category: "Generator", title: "ITDA ONE STUDIO (TJ)", type: "ItdaStudioOneTJNode" },
  { category: "Generator", title: "LTX 2.5 ONE STUDIO (TJ)", type: "LTX25OneTJNode" },
  { category: "Generator", title: "Moss Image ONE STUDIO (TJ)", type: "MossImageOneTJNode" },
  { category: "Generator", title: "Vertex Image ONE STUDIO (TJ)", type: "VertexImageOneTJNode" }
];
