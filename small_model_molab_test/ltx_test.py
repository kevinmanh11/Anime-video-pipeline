import time, torch
from PIL import Image
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video

PROMPT = ("Locked camera, exact same two anime characters and bamboo forest composition. "
          "The young armored swordsman on the left lunges forward and swings his katana down in one fast arc; "
          "the elderly woman on the right raises her wooden staff and blocks the blade, sparks at contact. "
          "Leaves flutter, red sash and blue robe move with the motion. Consistent faces, outfits and weapons, "
          "clean 2D anime style, no new characters, no camera movement.")
NEG = "camera movement, zoom, pan, morphing, deformed hands, extra fingers, extra characters, duplicate person, blurry, low quality, watermark, text"

def main():
    print("GPU:", torch.cuda.get_device_name(0), flush=True)
    t0 = time.time()
    pipe = LTXImageToVideoPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=torch.bfloat16)
    pipe.to("cuda")
    pipe.vae.enable_tiling()
    print(f"LOAD_SECONDS={time.time()-t0:.1f}", flush=True)
    img = Image.open("keyframe_duel.png").convert("RGB").resize((832, 480))
    for name, steps, guidance in [("v01_ltx2b_8step", 8, 1.0), ("v02_ltx2b_30step", 30, 3.0)]:
        torch.cuda.reset_peak_memory_stats()
        t0 = time.time()
        frames = pipe(image=img, prompt=PROMPT, negative_prompt=NEG, width=832, height=480,
                      num_frames=121, num_inference_steps=steps, guidance_scale=guidance,
                      generator=torch.Generator("cuda").manual_seed(42)).frames[0]
        dt = time.time() - t0
        export_to_video(frames, f"{name}.mp4", fps=24)
        print(f"RESULT {name} steps={steps} guidance={guidance} seconds={dt:.1f} "
              f"peak_vram_gb={torch.cuda.max_memory_allocated()/1e9:.1f}", flush=True)

if __name__ == "__main__":
    main()
