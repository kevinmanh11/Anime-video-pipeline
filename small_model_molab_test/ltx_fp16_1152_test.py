import time, gc, torch
from PIL import Image
from diffusers import LTXImageToVideoPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
from diffusers.utils import export_to_video

URL = "https://huggingface.co/Lightricks/LTX-Video/blob/main/ltxv-2b-0.9.8-distilled.safetensors"
PROMPT = ("Locked camera, exact same two anime characters and bamboo forest composition. "
          "The young armored swordsman on the left lunges forward and swings his katana down in one fast arc; "
          "the elderly woman on the right raises her wooden staff and blocks the blade, sparks at contact. "
          "Leaves flutter, red sash and blue robe move with the motion. Consistent faces, outfits and weapons, "
          "clean 2D anime style, no new characters, no camera movement.")

def main():
    print("GPU:", torch.cuda.get_device_name(0), flush=True)
    t0 = time.time()
    transformer = LTXVideoTransformer3DModel.from_single_file(URL, torch_dtype=torch.float16)
    vae = AutoencoderKLLTXVideo.from_single_file(URL, torch_dtype=torch.float16)
    pipe = LTXImageToVideoPipeline.from_pretrained(
        "Lightricks/LTX-Video", transformer=transformer, vae=vae, torch_dtype=torch.bfloat16)
    pipe.to("cuda")
    pipe.vae.enable_tiling()
    print(f"LOAD_SECONDS={time.time()-t0:.1f} peak_after_load_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)
    # Pre-encode prompt with BF16 T5, then unload the encoder (largest component)
    with torch.no_grad():
        prompt_embeds, prompt_mask, _, _ = pipe.encode_prompt(
            prompt=PROMPT, device="cuda", num_videos_per_prompt=1,
            do_classifier_free_guidance=False, max_sequence_length=128)
    prompt_embeds = prompt_embeds.to(torch.float16)
    pipe.text_encoder = None
    pipe.tokenizer = None
    gc.collect(); torch.cuda.empty_cache()
    print(f"AFTER_ENCODER_UNLOAD allocated_gb={torch.cuda.memory_allocated()/1e9:.1f}", flush=True)
    img = Image.open("keyframe_duel.png").convert("RGB").resize((1152, 640))
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    frames = pipe(image=img, prompt_embeds=prompt_embeds, prompt_attention_mask=prompt_mask,
                  width=1152, height=640, num_frames=121, num_inference_steps=8,
                  guidance_scale=1.0, guidance_rescale=0.7,
                  decode_timestep=0.05, decode_noise_scale=0.025,
                  generator=torch.Generator("cuda").manual_seed(42)).frames[0]
    dt = time.time() - t0
    export_to_video(frames, "v07_ltx2b_distilled_fp16_1152x640.mp4", fps=24)
    print(f"RESULT v07_ltx2b_distilled_fp16_1152x640 seconds={dt:.1f} "
          f"peak_vram_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)

if __name__ == "__main__":
    main()
