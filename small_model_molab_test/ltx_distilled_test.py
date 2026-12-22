import time, torch
from PIL import Image
from diffusers import LTXImageToVideoPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
from diffusers.utils import export_to_video


# diffusers 0.35.2 LTXImageToVideoPipeline always builds internal sigmas and
# passes them together with user timesteps, which retrieve_timesteps rejects.
# Drop the internal sigmas when custom timesteps are given.
import diffusers.pipelines.ltx.pipeline_ltx_image2video as _ltx_i2v
_orig_retrieve = _ltx_i2v.retrieve_timesteps
def _retrieve(scheduler, num_inference_steps=None, device=None, timesteps=None, sigmas=None, **kw):
    if timesteps is not None:
        sigmas = None
    return _orig_retrieve(scheduler, num_inference_steps, device, timesteps, sigmas, **kw)
_ltx_i2v.retrieve_timesteps = _retrieve

URL = "https://huggingface.co/Lightricks/LTX-Video/blob/main/ltxv-2b-0.9.8-distilled.safetensors"
PROMPT = ("Locked camera, exact same two anime characters and bamboo forest composition. "
          "The young armored swordsman on the left lunges forward and swings his katana down in one fast arc; "
          "the elderly woman on the right raises her wooden staff and blocks the blade, sparks at contact. "
          "Leaves flutter, red sash and blue robe move with the motion. Consistent faces, outfits and weapons, "
          "clean 2D anime style, no new characters, no camera movement.")
NEG = "camera movement, zoom, pan, morphing, deformed hands, extra fingers, extra characters, duplicate person, blurry, low quality, watermark, text"

def main():
    print("GPU:", torch.cuda.get_device_name(0), flush=True)
    t0 = time.time()
    transformer = LTXVideoTransformer3DModel.from_single_file(URL, torch_dtype=torch.bfloat16)
    vae = AutoencoderKLLTXVideo.from_single_file(URL, torch_dtype=torch.bfloat16)
    pipe = LTXImageToVideoPipeline.from_pretrained(
        "Lightricks/LTX-Video", transformer=transformer, vae=vae, torch_dtype=torch.bfloat16)
    pipe.to("cuda")
    pipe.vae.enable_tiling()
    print(f"LOAD_SECONDS={time.time()-t0:.1f}", flush=True)
    img = Image.open("keyframe_duel.png").convert("RGB").resize((832, 480))
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    frames = pipe(image=img, prompt=PROMPT, negative_prompt=NEG, width=832, height=480,
                  num_frames=121, timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03],
                  guidance_scale=1.0, guidance_rescale=0.7,
                  decode_timestep=0.05, decode_noise_scale=0.025,
                  generator=torch.Generator("cuda").manual_seed(42)).frames[0]
    dt = time.time() - t0
    export_to_video(frames, "v03_ltx2b_distilled_8step.mp4", fps=24)
    print(f"RESULT v03_ltx2b_distilled_8step seconds={dt:.1f} "
          f"peak_vram_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)

if __name__ == "__main__":
    main()
