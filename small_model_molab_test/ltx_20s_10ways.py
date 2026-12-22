import gc, io, json, time, torch
from PIL import Image
from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from diffusers.utils import export_to_video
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
tr = LTXVideoTransformer3DModel.from_single_file(URL, torch_dtype=torch.float16)
vae = AutoencoderKLLTXVideo.from_single_file(URL, torch_dtype=torch.float16)
pipe = LTXConditionPipeline.from_pretrained("Lightricks/LTX-Video", transformer=tr, vae=vae, torch_dtype=torch.bfloat16)
pipe.to("cuda"); pipe.vae.enable_tiling()
K = ["keyframe_duel.png","keyframe_end_nosparks.png","keyframe_end_fast10s.png","keyframe_land.png","keyframe_final.png"]
BASE = "Locked camera, exact same two anime characters and bamboo forest. %s No sparks, no glow, no light effects. Consistent faces, outfits and weapons, clean 2D anime style, no new characters, no camera movement."
P = [BASE%"The swordsman lunges and swings his katana down fast; the elderly woman raises her staff and blocks cleanly, leaves flutter.",
     BASE%"The elderly woman spins and sweeps her staff in a powerful counter; the swordsman leaps backward through the air to dodge, sash whipping.",
     BASE%"The swordsman lands in a low crouch, katana pulled back; the elderly woman steps back holding her staff in guard, leaves settling.",
     BASE%"Both slow down and stop, lowering their weapons into calm respectful stances facing each other, leaves drifting."]
def render(name, conds, prompt, w, h, nf, fps, seed, strength=1.0):
    cs=[]
    for idx, fi in conds:
        im = Image.open(K[idx]).convert("RGB").resize((w,h))
        cs.append(LTXVideoCondition(image=im, frame_index=fi, strength=strength))
    with torch.no_grad():
        emb, mask, _, _ = pipe.encode_prompt(prompt=prompt, device="cuda", num_videos_per_prompt=1,
            do_classifier_free_guidance=False, max_sequence_length=128)
    t0=time.time(); torch.cuda.reset_peak_memory_stats()
    frames = pipe(conditions=cs, width=w, height=h, num_frames=nf, frame_rate=fps,
        num_inference_steps=8, guidance_scale=1.0, guidance_rescale=0.7,
        decode_timestep=0.05, decode_noise_scale=0.025, image_cond_noise_scale=0.0,
        prompt_embeds=emb.to(torch.float16), prompt_attention_mask=mask,
        generator=torch.Generator("cuda").manual_seed(seed)).frames[0]
    export_to_video(frames, name, fps=fps)
    r={"file":name,"seconds":round(time.time()-t0,1),"peak_gb":round(torch.cuda.max_memory_allocated()/1e9,1),
       "w":w,"h":h,"frames":nf,"fps":fps,"seed":seed}
    print("RESULT", json.dumps(r), flush=True)
    del frames; gc.collect(); torch.cuda.empty_cache()
    return r
results=[]
def chain(tag,w,h,nf,fps,seed,strength=1.0):
    for i in range(4):
        results.append(render(f"{tag}_seg{i+1}.mp4",[(i,0),(i+1,nf-1)],P[i],w,h,nf,fps,seed,strength))
chain("w01_chain4_1152_s45",1152,640,121,24,45)
chain("w02_chain4_1152_s46",1152,640,121,24,46)
results.append(render("w03_chain2_a.mp4",[(0,0),(2,240)],P[0]+" "+P[1],1152,640,241,24,45))
results.append(render("w03_chain2_b.mp4",[(2,0),(4,240)],P[2]+" "+P[3],1152,640,241,24,45))
results.append(render("w04_single481.mp4",[(0,0),(4,480)]," ".join(P),1152,640,481,24,45))
results.append(render("w05_single361_18fps.mp4",[(0,0),(4,360)]," ".join(P),1152,640,361,18,45))
chain("w06_chain4_960_s45",960,544,121,24,45)
chain("w07_chain4_832_s45",832,480,121,24,45)
chain("w08_chain4_str08",1152,640,121,24,45,0.8)
results.append(render("w09_midlock_a.mp4",[(0,0),(1,120),(2,240)],P[0]+" "+P[1],1152,640,241,24,45))
results.append(render("w09_midlock_b.mp4",[(2,0),(3,120),(4,240)],P[2]+" "+P[3],1152,640,241,24,45))
chain("w10_chain4_18fps",1152,640,91,18,45)
json.dump(results, open("w_results.json","w"), indent=1)
print("ALL_DONE", len(results))
