# __init__.py  — TJ_NODE v2.0.1 리팩토링 완료 버전

# ── 코어 API 라우트 등록 ──────────────────────────────────────────────────
from .core import tj_api, extensions_cache, local_llm_idle

# ── Wireless ──────────────────────────────────────────────────────────────
from .nodes.wireless import TJ_SetNode, TJ_GetNode, TJ_MultiGetNode, TJ_Send, TJ_SendPoint

# ── Etc ───────────────────────────────────────────────────────────────────
from .nodes.etc import (
    TJ_MultiRouter,
    TJ_SmartConverter,
    TJShortcutLauncher,
    TimeSegmentListNode,
    TJ_MultiSwitch,
)

# ── Image ─────────────────────────────────────────────────────────────────
from .nodes.image import (
    TJ_MultiImageLoader,
    DynamicImageBatch,
    TJ_SaveImage_Primary,
    TJ_SaveImage_Subsequent,
    TJ_SaveWithOriginalNames,
    DynamicImageBatchEclipse,
    TJ_SaveImage_EclipseSubsequent,
    TJ_BatchToMultiOutput,
    TJ_SaveAndPreviewImage,
    TJ_ImagesCompareSheetQueueLoop,
    TJ_BatchToMinimaxH3,
    TJ_NODE_RTXDeblur,
    TJ_NODE_RTXDenoise,
    TJ_NODE_RTXVSR,
    TJ_NODE_Krea2UnetLoaderGGUF,
    TJ_NODE_Krea2ClipLoaderGGUF,
    TJ_SkinRetouch,
    TJ_MaskColorFill,
    TJ_TextEncodeQwenImage21,
    TJ_ImageFolderLoader,
)

# ── Utility ───────────────────────────────────────────────────────────────
from .nodes.utility import (
    TJ_PromptText,
    TJ_TextConcatenate,
    TJ_SmartShow,
    TJ_ShowAny,
    TJ_MultiModelSelecter,
    TJ_ModelSetLoader,
    TJ_SaveTextFile,
    TJ_QueueLoop,
    TJ_PromptQueue,
    TJ_FreeTextEncoderVRAM,
    TJ_IndexLoRALoader,
    TJ_IndexLoRALoaderCounter,
    TJ_LEDDisplay,
    TJ_UniversalCalculator,
    TJ_VideoGridComparer,
    TJ_Resolution,
    TJ_CameraPanel,
    TJ_PromptDBSave,
    TJ_PromptDBLoader,
    TJ_PromptDBBridge,
)
from .nodes.utility.go_stop_tj import TJ_GoStop

# ── Reference asset library ───────────────────────────────────────────────
from .nodes.reflib import TJ_RefAssetRegister, TJ_RefProjectSave, TJ_RefAssetBrowser, TJ_H3Reference, TJ_H3ImageToVideo

# ── Video ─────────────────────────────────────────────────────────────────
from .nodes.video import (
    TJ_SaveAndPreviewVideo,
    TJ_LTX2Sampler,
    WanSCAILExtendSampler,
    TJ_SCAIL2ColoredMask,
    TJ_H3_AudioLock,
    TJ_H3_LatentContinuation,
    TJ_H3_SaveLatentCheckpoint,
    TJ_H3_LoadLatentCheckpoint,
    TJ_H3_Sequencer,
    TJ_H3_Output,
    TJ_H3_OneTakeSampler,
    TJ_LTX25ClipLoaderGGUF,
    TJ_VideoResize,
    TJ_MotionSmooth,
    TJ_FilmGrain,
)

# ── LLM ───────────────────────────────────────────────────────────────────
from .nodes.llm import (
    TJ_PromptEnhancer,
    TJ_ImageToPrompt,
    TJ_PromptShowLocker,
    TJ_PromptStudio,
    TJ_SceneMaker,
    TJ_SceneMakerResultPipe,
    TJ_OllamaLLMLoader,
    TJ_LLMContentQualityController,
    TJ_TQDScoreEstimate,
    TJ_CustomLLM,
    TJ_LLMChat,
)

# ── LoRA ──────────────────────────────────────────────────────────────────
from .nodes.lora import (
    Krea2LoRAAnalyzer,
    Klein4BLoRAAnalyzer,
    Klein9BLoRAAnalyzer,
    ZImageLoRAAnalyzer,
)

# ── Sampling ──────────────────────────────────────────────────────────────
from .nodes.sampling import TJ_EnhancedKSampler

# ── Generator ─────────────────────────────────────────────────────────────
from .nodes.generator import TJ_ZImageTurbo, TJ_Flux2Klein, TJ_ZITControlNet


# ──────────────────────────────── Node Mappings ───────────────────────────
NODE_CLASS_MAPPINGS = {
    # Wireless
    "TJ_SetNode":       TJ_SetNode,
    "TJ_GetNode":       TJ_GetNode,
    "TJ_MultiGetNode":  TJ_MultiGetNode,
    "TJ_Send":          TJ_Send,
    "TJ_SendPoint":     TJ_SendPoint,

    # Etc
    "TJ_MultiRouter":       TJ_MultiRouter,
    "TJ_SmartConverter":    TJ_SmartConverter,
    "TJShortcutLauncher":   TJShortcutLauncher,
    "TimeSegmentListNode":  TimeSegmentListNode,
    "TJ_MultiSwitch":       TJ_MultiSwitch,

    # Image
    "TJ_MultiImageLoader":              TJ_MultiImageLoader,
    "DynamicImageBatch":                DynamicImageBatch,
    "TJ_SaveImage_Primary":             TJ_SaveImage_Primary,
    "TJ_SaveImage_Subsequent":          TJ_SaveImage_Subsequent,
    "TJ_SaveWithOriginalNames":         TJ_SaveWithOriginalNames,
    "DynamicImageBatchEclipse":         DynamicImageBatchEclipse,
    "TJ_SaveImage_EclipseSubsequent":   TJ_SaveImage_EclipseSubsequent,
    "TJ_BatchToMultiOutput":            TJ_BatchToMultiOutput,
    "TJ_SaveAndPreviewImage":           TJ_SaveAndPreviewImage,
    "TJ_ImagesCompareSheetQueueLoop":    TJ_ImagesCompareSheetQueueLoop,
    "TJ_BatchToMinimaxH3":              TJ_BatchToMinimaxH3,
    "TJ_NODE_RTXDeblur":                TJ_NODE_RTXDeblur,
    "TJ_NODE_RTXDenoise":               TJ_NODE_RTXDenoise,
    "TJ_NODE_RTXVSR":                   TJ_NODE_RTXVSR,
    "TJ_NODE_Krea2UnetLoaderGGUF":      TJ_NODE_Krea2UnetLoaderGGUF,
    "TJ_NODE_Krea2ClipLoaderGGUF":      TJ_NODE_Krea2ClipLoaderGGUF,
    "TJ_SkinRetouch":                   TJ_SkinRetouch,
    "TJ_MaskColorFill":                 TJ_MaskColorFill,
    "TJ_TextEncodeQwenImage21":         TJ_TextEncodeQwenImage21,

    # Utility
    "TJ_PromptText":        TJ_PromptText,
    "TJ_TextConcatenate":   TJ_TextConcatenate,
    "TJ_SmartShow":         TJ_SmartShow,
    "TJ_ShowAny":           TJ_ShowAny,
    "TJ_MultiModelSelecter": TJ_MultiModelSelecter,
    "TJ_ModelSetLoader":    TJ_ModelSetLoader,
    "TJ_SaveTextFile":     TJ_SaveTextFile,
    "TJ_QueueLoop":       TJ_QueueLoop,
    "TJ_PromptQueue":     TJ_PromptQueue,
    "TJ_FreeTextEncoderVRAM": TJ_FreeTextEncoderVRAM,
    "TJ_IndexLoRALoader": TJ_IndexLoRALoader,
    "TJ_IndexLoRALoaderCounter": TJ_IndexLoRALoaderCounter,
    "TJ_GoStop":         TJ_GoStop,
    "TJ_LEDDisplay":     TJ_LEDDisplay,
    "TJ_UniversalCalculator": TJ_UniversalCalculator,
    "TJ_VideoGridComparer": TJ_VideoGridComparer,
    "TJ_Resolution":       TJ_Resolution,
    "TJ_CameraPanel":      TJ_CameraPanel,
    "TJ_PromptDBSave": TJ_PromptDBSave,
    "TJ_PromptDBLoader": TJ_PromptDBLoader,
    "TJ_PromptDBBridge": TJ_PromptDBBridge,

    # Reference asset library
    "TJ_RefAssetRegister": TJ_RefAssetRegister,
    "TJ_RefProjectSave":   TJ_RefProjectSave,
    "TJ_RefAssetBrowser":  TJ_RefAssetBrowser,
    "TJ_H3Reference":      TJ_H3Reference,
    "TJ_H3ImageToVideo":   TJ_H3ImageToVideo,

    # Video
    "TJ_SaveAndPreviewVideo":   TJ_SaveAndPreviewVideo,
    "TJ_LTX2Sampler":           TJ_LTX2Sampler,
    "WanSCAILExtendSampler":     WanSCAILExtendSampler,
    "TJ_SCAIL2ColoredMask":      TJ_SCAIL2ColoredMask,
    "TJ_H3_AudioLock":          TJ_H3_AudioLock,
    "TJ_H3_LatentContinuation":    TJ_H3_LatentContinuation,
    "TJ_H3_SaveLatentCheckpoint":  TJ_H3_SaveLatentCheckpoint,
    "TJ_H3_LoadLatentCheckpoint":  TJ_H3_LoadLatentCheckpoint,
    "TJ_H3_Sequencer":          TJ_H3_Sequencer,
    "TJ_H3_Output":             TJ_H3_Output,
    "TJ_H3_OneTakeSampler":     TJ_H3_OneTakeSampler,
    "TJ_LTX25ClipLoaderGGUF":   TJ_LTX25ClipLoaderGGUF,
    "TJ_VideoResize":           TJ_VideoResize,
    "TJ_MotionSmooth":          TJ_MotionSmooth,
    "TJ_FilmGrain":             TJ_FilmGrain,
    "TJ_ImageFolderLoader":     TJ_ImageFolderLoader,

    # LLM
    "TJ_PromptEnhancer":    TJ_PromptEnhancer,
    "TJ_ImageToPrompt":     TJ_ImageToPrompt,
    "TJ_PromptShowLocker":  TJ_PromptShowLocker,
    "TJ_PromptStudio":      TJ_PromptStudio,
    "TJ_SceneMaker":        TJ_SceneMaker,
    "TJ_SceneMakerResultPipe": TJ_SceneMakerResultPipe,
    "TJ_OllamaLLMLoader":   TJ_OllamaLLMLoader,
    "TJ_LLMContentQualityController": TJ_LLMContentQualityController,
    "TJ_TQDScoreEstimate":  TJ_TQDScoreEstimate,
    "TJ_CustomLLM":         TJ_CustomLLM,
    "TJ_LLMChat":           TJ_LLMChat,

    # LoRA
    "Krea2LoRAAnalyzer":  Krea2LoRAAnalyzer,
    "Klein4BLoRAAnalyzer": Klein4BLoRAAnalyzer,
    "Klein9BLoRAAnalyzer": Klein9BLoRAAnalyzer,
    "ZImageLoRAAnalyzer":  ZImageLoRAAnalyzer,

    # Sampling
    "TJ_EnhancedKSampler": TJ_EnhancedKSampler,

    # Generator
    "TJ_ZImageTurbo":   TJ_ZImageTurbo,
    "TJ_Flux2Klein":   TJ_Flux2Klein,
    "TJ_ZITControlNet": TJ_ZITControlNet,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    # Wireless
    "TJ_SetNode":       "Set Node (TJ)",
    "TJ_GetNode":       "Get Node (TJ)",
    "TJ_MultiGetNode":  "Multi Get Node (TJ)",
    "TJ_Send":          "Send (TJ)",
    "TJ_SendPoint":     "Send Point (TJ)",

    # Etc
    "TJ_MultiRouter":       "Multi Router(TJ)",
    "TJ_SmartConverter":    "Smart Converter (TJ)",
    "TJShortcutLauncher":   "Shortcut Launcher (TJ)",
    "TimeSegmentListNode":  "Time Segment List (TJ)",
    "TJ_MultiSwitch":       "Multi Switch (TJ)",

    # Image
    "TJ_MultiImageLoader":              "Multi Image Loader (TJ)",
    "DynamicImageBatch":                "Dynamic Image Batch(TJ)",
    "TJ_SaveImage_Primary":             "Save Image(Primary-TJ)",
    "TJ_SaveImage_Subsequent":          "Save Image(Suffix-TJ)",
    "TJ_SaveWithOriginalNames":         "Save With Original Names (TJ)",
    "DynamicImageBatchEclipse":         "Dynamic Image Batch(Eclipse-TJ)",
    "TJ_SaveImage_EclipseSubsequent":   "Save Image(Eclipse Suffix-TJ)",
    "TJ_BatchToMultiOutput":            "Batch to Multi Image Output(TJ)",
    "TJ_SaveAndPreviewImage":           "Save & Preview Image (TJ)",
    "TJ_ImagesCompareSheetQueueLoop":    "Images Compare Sheet - Queue Loop (TJ)",
    "TJ_BatchToMinimaxH3":              "Batch to MinimaxH3 (TJ)",
    "TJ_NODE_RTXDeblur":                "RTX Deblur (TJ)",
    "TJ_NODE_RTXDenoise":               "RTX Denoise (TJ)",
    "TJ_NODE_RTXVSR":                   "RTX VSR (TJ)",
    "TJ_NODE_Krea2UnetLoaderGGUF":      "KREA2 UNET GGUF LOADER (TJ)",
    "TJ_NODE_Krea2ClipLoaderGGUF":      "KREA2 CLIP GGUF LOADER (TJ)",
    "TJ_SkinRetouch":                   "Skin Retouch (TJ)",
    "TJ_MaskColorFill":                 "Mask Color Fill (TJ)",
    "TJ_TextEncodeQwenImage21":         "Text Encode Qwen Image 2.1 (TJ)",

    # Utility
    "TJ_PromptText":        "Prompt Text (TJ)",
    "TJ_TextConcatenate":   "Text Concatenate (TJ)",
    "TJ_SmartShow":         "Smart show (TJ)",
    "TJ_ShowAny":           "Show Any (TJ)",
    "TJ_MultiModelSelecter": "Multi Model Selecter (TJ)",
    "TJ_ModelSetLoader":    "Model Set Loader (TJ)",
    "TJ_SaveTextFile":     "Save Text File (TJ)",
    "TJ_QueueLoop":       "Queue Loop (TJ)",
    "TJ_PromptQueue":     "MiniMax H3 Prompt Queue (TJ)",
    "TJ_FreeTextEncoderVRAM": "Free Text Encoder VRAM (TJ)",
    "TJ_IndexLoRALoader": "Index LoRA Loader (TJ)",
    "TJ_IndexLoRALoaderCounter": "Index LoRA Loader Counter (TJ)",
    "TJ_GoStop":         "Go & Stop (TJ)",
    "TJ_LEDDisplay":     "LED Display (TJ)",
    "TJ_UniversalCalculator": "Universal Calculator (TJ)",
    "TJ_VideoGridComparer": "Video Grid Comparer (TJ)",
    "TJ_Resolution":       "Resolution (TJ)",
    "TJ_CameraPanel":      "Camera Control (TJ)",
    "TJ_PromptDBSave": "PromptDBSave(TJ)",
    "TJ_PromptDBLoader": "PromptDBLoader(TJ)",
    "TJ_PromptDBBridge": "PromptDBBridge(TJ)",

    # Reference asset library
    "TJ_RefAssetRegister": "Reference Asset Register (TJ)",
    "TJ_RefProjectSave":   "Reference Project Save (TJ)",
    "TJ_RefAssetBrowser":  "Reference Asset Browser (TJ)",
    "TJ_H3Reference":      "MiniMax H3 Reference to Video (TJ)",
    "TJ_H3ImageToVideo":   "MiniMax H3 Image to Video (TJ)",

    # Video
    "TJ_SaveAndPreviewVideo":   "Save & Preview Video (TJ)",
    "TJ_LTX2Sampler":           "LTX2. TJ Sampler",
    "WanSCAILExtendSampler":     "Wan SCAIL Extend Sampler (TJ)",
    "TJ_SCAIL2ColoredMask":      "Create SCAIL-2 Colored Mask (TJ)",
    "TJ_H3_AudioLock":          "MiniMax H3 Audio Lock (TJ)",
    "TJ_H3_LatentContinuation":    "MiniMax H3 Latent Continuation (TJ)",
    "TJ_H3_SaveLatentCheckpoint":  "MiniMax H3 Save Latent Checkpoint (TJ)",
    "TJ_H3_LoadLatentCheckpoint":  "MiniMax H3 Load Latent Checkpoint (TJ)",
    "TJ_H3_Sequencer":          "MiniMax H3 Sequencer (TJ)",
    "TJ_H3_Output":             "MiniMax H3 Output (TJ)",
    "TJ_H3_OneTakeSampler":     "MiniMax H3 One-Take Sampler (TJ)",
    "TJ_LTX25ClipLoaderGGUF":   "LTX25 CLIP GGUF LOADER (TJ)",
    "TJ_VideoResize":           "Video Resize (TJ)",
    "TJ_MotionSmooth":          "Motion Smooth (TJ)",
    "TJ_FilmGrain":             "Film Grain (TJ)",
    "TJ_ImageFolderLoader":     "Image Folder Loader (TJ)",

    # LLM
    "TJ_PromptEnhancer":    "Prompt Enhancer (TJ)",
    "TJ_ImageToPrompt":     "Image to Prompt (TJ)",
    "TJ_PromptShowLocker":  "Prompt Show & Locker (TJ)",
    "TJ_PromptStudio":      "Prompt Studio (TJ)",
    "TJ_SceneMaker":        "Scene Maker (TJ)",
    "TJ_SceneMakerResultPipe": "Scene Maker Result - pipe(TJ)",
    "TJ_OllamaLLMLoader":   "Ollama LLM Loader (TJ)",
    "TJ_LLMContentQualityController": "LLM Content Quality Controller (TJ)",
    "TJ_TQDScoreEstimate":  "TQD Score Estimate (TJ)",
    "TJ_CustomLLM":         "LLM (TJ)",
    "TJ_LLMChat":           "LLM Chat (TJ)",

    # LoRA
    "Krea2LoRAAnalyzer":  "Krea2 LoRA Analyzer (TJ)",
    "Klein4BLoRAAnalyzer": "Klein 4B LoRA Analyzer (TJ)",
    "Klein9BLoRAAnalyzer": "Klein 9B LoRA Analyzer (TJ)",
    "ZImageLoRAAnalyzer":  "Z-Image LoRA Analyzer (TJ)",

    # Sampling
    "TJ_EnhancedKSampler": "Enhanced KSampler (TJ)",

    # Generator
    "TJ_ZImageTurbo":   "Z-Image Turbo (TJ)",
    "TJ_Flux2Klein":   "Flux2 Klein 4B/9B (TJ)",
    "TJ_ZITControlNet": "ZIT ControlNet (TJ)",
}

WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
