# /// script
# requires-python = ">=3.11"
# dependencies = ["marimo","diffusers==0.35.2","transformers==4.57.3","accelerate","imageio","imageio-ffmpeg","sentencepiece","pillow"]
# ///
import marimo
__generated_with = "0.19.0"
app = marimo.App(width="full")

@app.cell
def _():
    import marimo as mo
    return (mo,)

@app.cell
def _():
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
    status = f"MODEL READY {torch.cuda.get_device_name(0)}"
    last_result = {}  # survives input changes so the clip stays visible while tweaking seed/prompt
    return pipe, torch, gc, status, last_result

@app.cell
def _(mo, status):
    first_up = mo.ui.file(kind="button", label="Ảnh đầu")
    last_up = mo.ui.file(kind="button", label="Ảnh cuối")
    prompt = mo.ui.text_area(value="Locked camera, exact same two anime characters and bamboo forest composition. The young armored swordsman on the left lunges forward and swings his katana down in one fast arc; the elderly woman on the right raises her wooden staff and blocks the blade cleanly, no sparks, no glow, no light effects. Leaves flutter, red sash and blue robe move with the motion. Consistent faces, outfits and weapons, clean 2D anime style, no new characters, no camera movement.", label="Prompt (mặc định = prompt v22 seed 45 đã đo)", full_width=True)
    seed = mo.ui.number(value=45, label="Seed")
    # paired presets only: free width/height combos would stretch the keyframes
    # marimo dropdown with dict options: value must be a label (key), size.value returns the mapped "1152x640"
    size = mo.ui.dropdown(options={"1152×640 (đã đo)": "1152x640", "960×544": "960x544", "832×480": "832x480"}, value="1152×640 (đã đo)", label="Kích thước")
    # LTX needs num_frames = 8k+1; free numbers like 120 break/truncate
    frames_n = mo.ui.dropdown(options=[81, 121, 161, 241], value=121, label="Frames")
    fps = mo.ui.dropdown(options=[12, 18, 24], value=24, label="FPS")
    render_btn = mo.ui.run_button(label="Render", kind="success")
    left = mo.vstack([mo.md(f"**LTX Studio**  \n{status}"), first_up, last_up, prompt,
                      mo.hstack([seed, fps]), size, frames_n, render_btn])
    return first_up, last_up, prompt, seed, size, frames_n, fps, render_btn, left

@app.cell
def _(mo, pipe, torch, gc, last_result, first_up, last_up, prompt, seed, size, frames_n, fps, render_btn, left):
    result = last_result.get("ui") or mo.md("Upload ảnh đầu + ảnh cuối, bấm **Render**.")
    if render_btn.value:
        import io, os, time
        from PIL import Image
        from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
        from diffusers.utils import export_to_video
        w, h = (int(x) for x in size.value.split("x")); nf = int(frames_n.value)
        # Upload widgets can desync (value stays empty); fall back to the pair-1
        # keyframes in the workspace, but label it loudly so a pair-2 render
        # never silently reuses pair-1 images.
        def _load(up, fallback):
            if up.value:
                return Image.open(io.BytesIO(up.value[0].contents)).convert("RGB").resize((w, h)), "ảnh upload"
            if os.path.exists(fallback):
                return Image.open(fallback).convert("RGB").resize((w, h)), f"⚠️ ảnh mặc định workspace ({fallback})"
            return None, None
        first, first_src = _load(first_up, "keyframe_duel.png")
        last, last_src = _load(last_up, "keyframe_end_nosparks.png")
        if first is None or last is None:
            result = mo.md("⚠️ Thiếu ảnh: upload đủ **ảnh đầu** và **ảnh cuối** rồi bấm Render lại.")
        else:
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
            stamp = time.strftime('%H%M%S')  # no overwrite/browser-cache of previous take
            out = f'ltx_{w}x{h}_seed{int(seed.value)}_{stamp}.mp4'
            export_to_video(frames, out, fps=int(fps.value))
            secs = time.time() - t0; peak = torch.cuda.max_memory_allocated() / 1e9
            del frames; gc.collect(); torch.cuda.empty_cache()
            result = mo.vstack([mo.md(f"**{out}** — {int(fps.value)}fps, seed {int(seed.value)}, {w}×{h}, render {secs:.1f} giây, peak {peak:.1f}GB  \nẢnh đầu: {first_src} · Ảnh cuối: {last_src}"),
                               mo.video(out)])
            last_result["ui"] = result
    # gap is in rem (1rem = 16px): 1.25rem = 20px margin Steven asked for
    mo.hstack([left, result], widths=[1, 3], gap=1.25)
    return

if __name__ == "__main__":
    app.run()
