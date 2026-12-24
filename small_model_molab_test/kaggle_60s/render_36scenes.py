# Kaggle T4: LTX 2B distilled FP16, 36 scenes x121f, speed 3x in post = 60s
# Run: python render_36scenes.py  (locks in ./locks, resume-safe, skips existing mp4)
import gc, json, os, time, torch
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
print("GPU", torch.cuda.get_device_name(0), flush=True)
URL = "https://huggingface.co/Lightricks/LTX-Video/blob/main/ltxv-2b-0.9.8-distilled.safetensors"
tr = LTXVideoTransformer3DModel.from_single_file(URL, torch_dtype=torch.float16)
vae = AutoencoderKLLTXVideo.from_single_file(URL, torch_dtype=torch.float16)
pipe = LTXConditionPipeline.from_pretrained("Lightricks/LTX-Video", transformer=tr, vae=vae, torch_dtype=torch.bfloat16)
pipe.vae.enable_tiling()
# Encode ALL prompts first (encoder alone on GPU), unload, then transformer+VAE to GPU
PROMPTS=[]
for _sc in range(36):
    PROMPTS.append("Locked camera, exact same two anime characters and bamboo forest. "+["swordsman lunges swings katana down, woman blocks with staff","woman sweeps staff sideways, swordsman leans back dodging","swordsman lands low crouch, woman steps back guard","both lower weapons calm","woman thrusts staff forward, swordsman twists dodging","swordsman spins low sweeping katana, woman jumps over blade","woman lands strikes staff down, swordsman blocks overhead","swordsman dashes past, woman turns raising staff","woman swings staff wide, swordsman ducks under","swordsman leaps high katana overhead, woman braces staff","weapons lock at center, both push","both step apart lowering weapons, swordsman bows"][_sc%12]+". No sparks, no glow, no light effects, no explosion, no dust cloud, no text. Consistent faces, outfits and weapons, clean 2D anime style, no new characters, no camera movement.")
pipe.text_encoder.to("cuda"); EMB={}
with torch.no_grad():
    for _p in dict.fromkeys(PROMPTS):
        _e,_m,_,_=pipe.encode_prompt(prompt=_p,device="cuda",num_videos_per_prompt=1,do_classifier_free_guidance=False,max_sequence_length=128)
        EMB[_p]=(_e.to("cpu"),_m.to("cpu"))
pipe.text_encoder.to("cpu"); gc.collect(); torch.cuda.empty_cache()
print("all prompts encoded, encoder unloaded, allocated GB",round(torch.cuda.memory_allocated()/1e9,2),flush=True)
pipe.text_encoder=None  # execution device then follows transformer
pipe.transformer.to("cuda"); pipe.vae.to("cuda")
# Pre-encode all prompts then unload T5 to fit T4 16GB (peak 9.8GB measured molab)
LOCKS = ["keyframe_duel.png","keyframe_end_nosparks.png","keyframe_end_fast10s.png","keyframe_land.png","keyframe_final.png"]+[f"keyframe_k{i}.png" for i in range(5,13)]
ACT = ["swordsman lunges swings katana down, woman blocks with staff","woman sweeps staff sideways, swordsman leans back dodging","swordsman lands low crouch, woman steps back guard","both lower weapons calm","woman thrusts staff forward, swordsman twists dodging","swordsman spins low sweeping katana, woman jumps over blade","woman lands strikes staff down, swordsman blocks overhead","swordsman dashes past, woman turns raising staff","woman swings staff wide, swordsman ducks under","swordsman leaps high katana overhead, woman braces staff","weapons lock at center, both push","both step apart lowering weapons, swordsman bows"]
os.makedirs("out", exist_ok=True); results=[]
for scene in range(36):
    out=f"out/scene{scene+1:02d}.mp4"
    if os.path.exists(out): print("SKIP",out,flush=True); continue
    a,b=LOCKS[scene%12],LOCKS[scene%12+1]; seed=45+scene//12*10+(scene%12)
    prompt=("Locked camera, exact same two anime characters and bamboo forest. "+ACT[scene%12]+
      ". No sparks, no glow, no light effects, no explosion, no dust cloud, no text. "
      "Consistent faces, outfits and weapons, clean 2D anime style, no new characters, no camera movement.")
    conds=[LTXVideoCondition(image=Image.open(f"locks/{a}").convert("RGB").resize((1152,640)),frame_index=0,strength=1.0),
           LTXVideoCondition(image=Image.open(f"locks/{b}").convert("RGB").resize((1152,640)),frame_index=120,strength=1.0)]
    emb,mask=[x.to("cuda") for x in EMB[prompt]]
    t0=time.time(); torch.cuda.reset_peak_memory_stats()
    frames=pipe(conditions=conds,width=1152,height=640,num_frames=121,frame_rate=24,num_inference_steps=8,
      guidance_scale=1.0,guidance_rescale=0.7,decode_timestep=0.05,decode_noise_scale=0.025,image_cond_noise_scale=0.0,
      prompt_embeds=emb.to(torch.float16),prompt_attention_mask=mask,
      generator=torch.Generator("cuda").manual_seed(seed)).frames[0]
    export_to_video(frames,out,fps=24)
    r={"scene":scene+1,"seed":seed,"seconds":round(time.time()-t0,1),"peak_gb":round(torch.cuda.max_memory_allocated()/1e9,1)}
    results.append(r); print("RESULT",json.dumps(r),flush=True)
    json.dump(results,open("out/results.json","w"),indent=1)
    del frames; gc.collect(); torch.cuda.empty_cache()
print("ALL_DONE")
