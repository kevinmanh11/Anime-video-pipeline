import time, gc, torch
from PIL import Image
from diffusers import LTXConditionPipeline, LTXLatentUpsamplePipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from diffusers.utils import export_to_video
import diffusers.pipelines.ltx.pipeline_ltx_condition as cond_mod

_orig_retrieve = cond_mod.retrieve_timesteps
def _patched_retrieve(scheduler, num_inference_steps=None, device=None, timesteps=None, sigmas=None, **kwargs):
    if kwargs.get("mu") is None and getattr(scheduler.config, "use_dynamic_shifting", False):
        from diffusers.pipelines.ltx.pipeline_ltx import calculate_shift
        kwargs["mu"] = calculate_shift(8160, scheduler.config.base_image_seq_len,
                                       scheduler.config.max_image_seq_len,
                                       scheduler.config.base_shift, scheduler.config.max_shift)
        print("MU_PATCH mu=", kwargs["mu"], flush=True)
    return _orig_retrieve(scheduler, num_inference_steps, device, timesteps, sigmas, **kwargs)
cond_mod.retrieve_timesteps = _patched_retrieve

URL = "https://huggingface.co/Lightricks/LTX-Video/blob/main/ltxv-2b-0.9.8-distilled.safetensors"
PROMPT = ("Locked camera, exact same two anime characters and bamboo forest composition. "
          "The young armored swordsman on the left lunges forward and swings his katana down in one fast arc; "
          "the elderly woman on the right raises her wooden staff and blocks the blade, sparks at contact. "
          "Leaves flutter, red sash and blue robe move with the motion. Consistent faces, outfits and weapons, "
          "clean 2D anime style, no new characters, no camera movement.")

def conditions(w, h):
    first = Image.open("keyframe_duel.png").convert("RGB").resize((w, h))
    last = Image.open("keyframe_end.png").convert("RGB").resize((w, h))
    return [LTXVideoCondition(image=first, frame_index=0, strength=1.0),
            LTXVideoCondition(image=last, frame_index=120, strength=1.0)]

def main():
    print("GPU:", torch.cuda.get_device_name(0), flush=True)
    t0 = time.time()
    transformer = LTXVideoTransformer3DModel.from_single_file(URL, torch_dtype=torch.float16)
    vae = AutoencoderKLLTXVideo.from_single_file(URL, torch_dtype=torch.float16)
    pipe = LTXConditionPipeline.from_pretrained(
        "Lightricks/LTX-Video", transformer=transformer, vae=vae, torch_dtype=torch.bfloat16)
    pipe.to("cuda")
    pipe.vae.enable_tiling()
    print(f"LOAD_SECONDS={time.time()-t0:.1f} peak_after_load_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)
    with torch.no_grad():
        prompt_embeds, prompt_mask, _, _ = pipe.encode_prompt(
            prompt=PROMPT, device="cuda", num_videos_per_prompt=1,
            do_classifier_free_guidance=False, max_sequence_length=128)
    prompt_embeds = prompt_embeds.to(torch.float16)
    pipe.text_encoder = None
    pipe.tokenizer = None
    gc.collect(); torch.cuda.empty_cache()
    print(f"AFTER_ENCODER_UNLOAD allocated_gb={torch.cuda.memory_allocated()/1e9:.1f}", flush=True)
    common = dict(prompt_embeds=prompt_embeds, prompt_attention_mask=prompt_mask,
                  num_frames=121, frame_rate=24, guidance_scale=1.0, guidance_rescale=0.7,
                  decode_timestep=0.05, decode_noise_scale=0.025, image_cond_noise_scale=0.0)

    # v13: single pass 1152x640
    torch.cuda.reset_peak_memory_stats(); t0 = time.time()
    frames = pipe(conditions=conditions(1152, 640), width=1152, height=640,
                  num_inference_steps=8,
                  generator=torch.Generator("cuda").manual_seed(42), **common).frames[0]
    export_to_video(frames, "v13_ltx2b_distilled_fp16_1152_flf.mp4", fps=24)
    print(f"RESULT v13 seconds={time.time()-t0:.1f} peak_vram_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)
    del frames; gc.collect(); torch.cuda.empty_cache()

    # v14: official multi-scale, expected 1152x640, downscale 2/3 -> 768x416, latent upsample 2x -> 1536x832, refine, resize back
    t0 = time.time()
    pipe_upsample = LTXLatentUpsamplePipeline.from_pretrained(
        "Lightricks/ltxv-spatial-upscaler-0.9.7", vae=pipe.vae, torch_dtype=torch.float16)
    pipe_upsample.to("cuda")
    print(f"UPSAMPLER_LOAD_SECONDS={time.time()-t0:.1f}", flush=True)
    torch.cuda.reset_peak_memory_stats(); t0 = time.time()
    latents = pipe(conditions=conditions(768, 416), width=768, height=416,
                   timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03],
                   generator=torch.Generator("cuda").manual_seed(42),
                   output_type="latent", **common).frames
    t_pass1 = time.time() - t0
    upscaled_latents = pipe_upsample(latents=latents, adain_factor=1.0, output_type="latent").frames
    del latents; gc.collect(); torch.cuda.empty_cache()
    video = pipe(conditions=conditions(1536, 832), width=1536, height=832,
                 denoise_strength=0.999, timesteps=[1000, 909, 725, 421, 0],
                 latents=upscaled_latents,
                 generator=torch.Generator("cuda").manual_seed(42),
                 output_type="pil", **common).frames[0]
    video = [f.resize((1152, 640)) for f in video]
    export_to_video(video, "v14_ltx2b_distilled_fp16_multiscale_1152.mp4", fps=24)
    print(f"RESULT v14 seconds={time.time()-t0:.1f} pass1_seconds={t_pass1:.1f} "
          f"peak_vram_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)

if __name__ == "__main__":
    main()
