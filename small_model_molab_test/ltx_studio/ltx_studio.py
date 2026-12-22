# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "marimo",
#     "diffusers==0.35.2",
#     "transformers==4.57.3",
#     "accelerate",
#     "imageio",
#     "imageio-ffmpeg",
#     "sentencepiece",
#     "pillow",
# ]
# ///
import marimo
__generated_with = "0.19.0"
app = marimo.App(width="full")

@app.cell
def _():
    import marimo as mo
    return (mo,)

@app.cell
def _(mo):
    mo.md("# LTX Studio — khóa đầu-cuối, một nút render")
    return

@app.cell
def _(mo):
    first_up = mo.ui.file(kind="area", label="Ảnh đầu")
    last_up = mo.ui.file(kind="area", label="Ảnh cuối")
    prompt = mo.ui.text_area(value="Locked camera, exact same characters and background. One clear action. Consistent faces, outfits and weapons, clean 2D anime style, no new characters, no camera movement, no sparks, no glow.", label="Prompt", full_width=True)
    seed = mo.ui.number(value=42, label="Seed")
    width = mo.ui.dropdown(options=[832, 960, 1152], value=1152, label="Width")
    height = mo.ui.dropdown(options=[480, 544, 640], value=640, label="Height")
    frames_n = mo.ui.number(value=121, label="Frames")
    fps = mo.ui.number(value=24, label="FPS")
    render_btn = mo.ui.run_button(label="Render")
    mo.vstack([mo.hstack([first_up, last_up]), prompt,
               mo.hstack([seed, width, height, frames_n, fps]), render_btn])
    return first_up, last_up, prompt, seed, width, height, frames_n, fps, render_btn

@app.cell
def _():
    # Model nạp một lần, giữ resident: render sau chỉ mất giây GPU.
    import gc, torch
    from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
    import diffusers.pipelines.ltx.pipeline_ltx_condition as cond_mod
    _orig = cond_mod.retrieve_timesteps
    def _patched(scheduler, num_inference_steps=None, device=None, timesteps=None, sigmas=None, **kw):
        if kw.get("mu") is None and getattr(scheduler.config, "use_dynamic_shifting", False):
            from diffusers.pipelines.ltx.pipeline_ltx import calculate_shift
            kw["mu"] = calculate_shift(8160, scheduler.config.base_image_seq_len,
                scheduler.config.max_image_seq_len, scheduler.config.base_shift, scheduler.config.max_shift)
        return _orig(scheduler, num_inference_steps, device, timesteps, sigmas, **kw)
    cond_mod.retrieve_timesteps = _patched
    URL = "https://huggingface.co/Lightricks/LTX-Video/blob/main/ltxv-2b-0.9.8-distilled.safetensors"
    transformer = LTXVideoTransformer3DModel.from_single_file(URL, torch_dtype=torch.float16)
    vae = AutoencoderKLLTXVideo.from_single_file(URL, torch_dtype=torch.float16)
    pipe = LTXConditionPipeline.from_pretrained("Lightricks/LTX-Video",
        transformer=transformer, vae=vae, torch_dtype=torch.bfloat16)
    pipe.to("cuda"); pipe.vae.enable_tiling()
    print("MODEL READY", torch.cuda.get_device_name(0))
    return pipe, torch, gc

@app.cell
def _(mo, pipe, torch, gc, first_up, last_up, prompt, seed, width, height, frames_n, fps, render_btn):
    mo.stop(not render_btn.value, mo.md("Upload ảnh đầu + ảnh cuối, bấm **Render**."))
    mo.stop(not first_up.value or not last_up.value, mo.md("Thiếu ảnh đầu hoặc ảnh cuối."))
    import io, time
    from PIL import Image
    from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
    from diffusers.utils import export_to_video
    w, h, nf = int(width.value), int(height.value), int(frames_n.value)
    first = Image.open(io.BytesIO(first_up.value[0].contents)).convert("RGB").resize((w, h))
    last = Image.open(io.BytesIO(last_up.value[0].contents)).convert("RGB").resize((w, h))
    with torch.no_grad():
        emb, mask, _, _ = pipe.encode_prompt(prompt=prompt.value, device="cuda",
            num_videos_per_prompt=1, do_classifier_free_guidance=False, max_sequence_length=128)
    t0 = time.time(); torch.cuda.reset_peak_memory_stats()
    frames = pipe(conditions=[LTXVideoCondition(image=first, frame_index=0, strength=1.0),
                              LTXVideoCondition(image=last, frame_index=nf - 1, strength=1.0)],
        width=w, height=h, num_frames=nf, frame_rate=int(fps.value),
        num_inference_steps=8, guidance_scale=1.0, guidance_rescale=0.7,
        decode_timestep=0.05, decode_noise_scale=0.025, image_cond_noise_scale=0.0,
        prompt_embeds=emb.to(torch.float16), prompt_attention_mask=mask,
        generator=torch.Generator("cuda").manual_seed(int(seed.value))).frames[0]
    out = f"ltx_{w}x{h}_seed{int(seed.value)}.mp4"
    export_to_video(frames, out, fps=int(fps.value))
    secs = time.time() - t0
    peak = torch.cuda.max_memory_allocated() / 1e9
    del frames; gc.collect(); torch.cuda.empty_cache()
    mo.vstack([mo.md(f"**{out}** — {int(fps.value)}fps, seed {int(seed.value)}, {w}×{h}, render {secs:.1f} giây, peak {peak:.1f}GB"),
               mo.video(out)])
    return

if __name__ == "__main__":
    app.run()
