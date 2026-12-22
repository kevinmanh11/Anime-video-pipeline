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

SINGLE = ("Static locked camera in the same bamboo forest. The young swordsman on the left, wearing dark armor "
          "and the only red sash in the scene, steps forward and swings his single katana downward once. "
          "The elderly woman on the right, in a plain blue robe with no sash, lifts her single wooden staff with "
          "both hands and blocks the blade. The katana stops against the staff with a small burst of sparks, "
          "and both fighters hold that final pose while leaves drift down. Exactly one katana and one staff, "
          "clean 2D anime style.")

NEGATIVE = ("camera movement, zoom, pan, morphing, deformed hands, extra fingers, extra characters, "
            "duplicate person, second sword, duplicate weapon, changing outfit, blurry, watermark, text")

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
        prompt_embeds, prompt_mask, neg_embeds, neg_mask = pipe.encode_prompt(
            prompt=PROMPT, negative_prompt=NEGATIVE, device="cuda", num_videos_per_prompt=1,
            do_classifier_free_guidance=True, max_sequence_length=128)
        single_embeds, single_mask, _, _ = pipe.encode_prompt(
            prompt=SINGLE, device="cuda", num_videos_per_prompt=1,
            do_classifier_free_guidance=False, max_sequence_length=128)
    prompt_embeds = prompt_embeds.to(torch.float16)
    neg_embeds = neg_embeds.to(torch.float16)
    single_embeds = single_embeds.to(torch.float16)
    pipe.text_encoder = None
    pipe.tokenizer = None
    gc.collect(); torch.cuda.empty_cache()
    print(f"AFTER_ENCODER_UNLOAD allocated_gb={torch.cuda.memory_allocated()/1e9:.1f}", flush=True)
    img = Image.open("keyframe_duel.png").convert("RGB").resize((960, 544))
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    frames = pipe(image=img, prompt_embeds=prompt_embeds, prompt_attention_mask=prompt_mask, negative_prompt_embeds=neg_embeds, negative_prompt_attention_mask=neg_mask,
                  width=960, height=544, num_frames=121, num_inference_steps=8,
                  guidance_scale=3.0, guidance_rescale=0.7,
                  decode_timestep=0.05, decode_noise_scale=0.025,
                  generator=torch.Generator("cuda").manual_seed(42)).frames[0]
    dt = time.time() - t0
    export_to_video(frames, "v08_ltx2b_distilled_fp16_960_guidance3.mp4", fps=24)
    print(f"RESULT v08_ltx2b_distilled_fp16_960_guidance3 seconds={dt:.1f} "
          f"peak_vram_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    frames = pipe(image=img, prompt_embeds=single_embeds, prompt_attention_mask=single_mask,
                  width=960, height=544, num_frames=121, num_inference_steps=8,
                  guidance_scale=1.0, guidance_rescale=0.7,
                  decode_timestep=0.05, decode_noise_scale=0.025,
                  generator=torch.Generator("cuda").manual_seed(42)).frames[0]
    dt = time.time() - t0
    export_to_video(frames, "v09_ltx2b_distilled_fp16_960_singleaction.mp4", fps=24)
    print(f"RESULT v09_ltx2b_distilled_fp16_960_singleaction seconds={dt:.1f} "
          f"peak_vram_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)

if __name__ == "__main__":
    main()
