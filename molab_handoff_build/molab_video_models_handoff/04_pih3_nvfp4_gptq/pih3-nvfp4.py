import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _():
    import marimo as mo; upload = mo.ui.file(kind="area", multiple=True); upload
    return (mo,)


@app.cell
def _():
    exec("import subprocess\nfor f in upload.value:\n    open('/marimo/'+f.name,'wb').write(f.contents)\n    print('written',f.name,len(f.contents))\nprint(subprocess.run(['nvidia-smi','-L'],capture_output=True,text=True).stdout)")


@app.cell
def _():
    import subprocess as _subprocess, sys as _sys; _subprocess.run([_sys.executable, "setup_pih3_molab.py", "--start"], check=True, cwd="/marimo")


@app.cell
def _():
    exec("import os,subprocess,time,zipfile,urllib.request,shutil,glob\nPY='/marimo/pih3_workspace/.venv/bin/python'\nCN='/marimo/pih3_workspace/ComfyUI/custom_nodes'\nMD='/marimo/pih3_workspace/ComfyUI/models'\ndef run(cmd,cwd=None):\n    print('$',' '.join(cmd),flush=True)\n    subprocess.run(cmd,cwd=cwd,check=True)\nsp=CN+'/ComfyUI-MiniMax-H3-pi-H3-NVFP4'\nif not os.path.isdir(sp):\n    run(['git','clone','https://github.com/sergqwer/ComfyUI-MiniMax-H3-pi-H3-NVFP4',sp])\nif os.path.exists(sp+'/requirements.txt'):\n    run([PY,'-m','pip','install','-r',sp+'/requirements.txt'])\nsk=CN+'/ComfyUI-Spark-H3'\nif not os.path.isdir(sk):\n    zp='/marimo/spark_h3.zip'\n    if not os.path.exists(zp):\n        print('downloading Spark-H3 zip',flush=True)\n        urllib.request.urlretrieve('https://github.com/zechengtang/Spark-H3/releases/download/comfyui-v0.2.1/ComfyUI-Spark-H3-0.2.1-linux-x86_64-sm120-cu130.zip',zp)\n    print('spark zip bytes',os.path.getsize(zp),flush=True)\n    shutil.rmtree('/marimo/spark_tmp',ignore_errors=True)\n    zipfile.ZipFile(zp).extractall('/marimo/spark_tmp')\n    inst=glob.glob('/marimo/spark_tmp/**/install.py',recursive=True)\n    print('install.py candidates',inst,flush=True)\n    src=os.path.dirname(inst[0])\n    shutil.move(src,sk)\nrun([PY,'install.py'],cwd=sk)\nfrom huggingface_hub import hf_hub_download\nfiles=[('Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ','diffusion_models/minimax_h3_fl2va_pruned_pih3_4step_nvfp4_fc2int8_gptq_bf16cal.safetensors'),('Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ','loras/pi_h3_4step_dwd_head_gptq_int8.safetensors'),('Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ','text_encoders/qwen3vl_32b_minimax_h3_nvfp4_gptq.safetensors'),('Comfy-Org/MiniMax-H3','vae/minimax_h3_video_vae_fp16.safetensors')]\nfor repo,fn in files:\n    t0=time.time()\n    p=hf_hub_download(repo,fn,local_dir=MD)\n    print('downloaded',fn,os.path.getsize(p),round(time.time()-t0,1),'s',flush=True)\nprint('NVFP4_INSTALL_DONE',flush=True)")


@app.cell
def _():
    exec("import subprocess,sys,json,urllib.request\ngm='/marimo/pih3_workspace/ComfyUI/custom_nodes/ComfyUI-piFlow/modules/piflow_policies/gmflow.py'\nlines=open(gm).read().split(chr(10))\nif not any('hasattr(torch.jit' in l for l in lines):\n    idx=[i for i,l in enumerate(lines) if l.startswith('import torch')][0]\n    q=chr(34)\n    lines[idx+1:idx+1]=['if not hasattr(torch.jit, '+q+'script'+q+'):','    torch.jit.script = lambda f: f']\n    open(gm,'w').write(chr(10).join(lines))\n    print('patched gmflow torch.jit.script shim')\nelse:\n    print('gmflow shim already present')\nsubprocess.run([sys.executable,'setup_pih3_molab.py','--start','--restart-comfy'],check=True,cwd='/marimo')\ninfo=json.load(urllib.request.urlopen('http://127.0.0.1:8188/object_info',timeout=30))\nfor n in ['H3EngineOptions','H3FusedModulationSpark','MiniMaxH3SparkAttentionSM120','MiniMaxH3ImageToVideo','BlockSparseAttention']:\n    print(n,n in info)\nprint('total nodes',len(info))")


@app.cell
def _():
    _code = r'''
    import argparse, ast, glob, json, os, re, shutil, sys, time
    import urllib.request, urllib.error
    BASE = "http://127.0.0.1:8188"
    DIFF = "minimax_h3_fl2va_pruned_pih3_4step_nvfp4_fc2int8_gptq_bf16cal.safetensors"
    HEAD = "pi_h3_4step_dwd_head_gptq_int8.safetensors"
    ENC = "qwen3vl_32b_minimax_h3_nvfp4_gptq.safetensors"
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--length", type=int, default=243)
    ap.add_argument("--seed", type=int, default=31)
    ap.add_argument("--image-file-name", default="duel_key1.png")
    args = ap.parse_args()
    def get(path):
        with urllib.request.urlopen(BASE + path, timeout=30) as r:
            return json.load(r)
    def post(path, payload):
        req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            print("HTTP", e.code, flush=True)
            try:
                j = json.loads(body)
                print("error", j.get("error"), flush=True)
                for nid, ne in (j.get("node_errors") or {}).items():
                    print("NODE_ERROR", nid, ne.get("class_type"), [(x.get("type"), x.get("details")) for x in ne.get("errors", [])], flush=True)
            except Exception:
                print(body[:8000], flush=True)
            raise
    def upload_image(path, name=None):
        import uuid
        boundary = uuid.uuid4().hex
        data = open(path, "rb").read()
        body = ("--" + boundary + "\r\nContent-Disposition: form-data; name=\"image\"; filename=\"" + (name or os.path.basename(path)) + "\"\r\nContent-Type: image/png\r\n\r\n").encode() + data + ("\r\n--" + boundary + "--\r\n").encode()
        req = urllib.request.Request(BASE + "/upload/image", data=body, headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["name"]
    src = open("/marimo/setup_pih3_molab.py").read()
    PROMPT = None
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "DEFAULT_PROMPT" for t in node.targets):
            PROMPT = ast.literal_eval(node.value)
    print("prompt found:", PROMPT is not None, flush=True)
    assert PROMPT
    info = get("/object_info")
    norm = {}
    for k in info:
        norm.setdefault(re.sub(r"[^a-z0-9]", "", k.lower()), k)
    def cls(t):
        return t if t in info else norm.get(re.sub(r"[^a-z0-9]", "", t.lower()), t)
    wf_path = glob.glob("/marimo/pih3_workspace/ComfyUI/custom_nodes/ComfyUI-MiniMax-H3-pi-H3-NVFP4/example_workflows/*.json")[0]
    wf = json.load(open(wf_path))
    subs = {s["id"]: s for s in wf.get("definitions", {}).get("subgraphs", [])}
    print("subgraphs:", [(s.get("name"), len(s.get("nodes", []))) for s in subs.values()], flush=True)
    top_links = {l[0]: l for l in wf.get("links", [])}
    top_nodes = {str(n["id"]): n for n in wf.get("nodes", [])}
    def widget_map(node):
        vals = list(node.get("widgets_values") or [])
        out, i = {}, 0
        for inp in node.get("inputs", []):
            if "widget" in inp:
                out[inp["name"]] = vals[i] if i < len(vals) else None
                i += 1
        return out
    def inst_input_value(inst, idx):
        inp = inst["inputs"][idx]
        if inp.get("link") is not None:
            l = top_links[inp["link"]]
            return resolve_output(str(l[1]), l[2])
        return widget_map(inst).get(inp["name"])
    def resolve_output(nid, slot):
        node = top_nodes.get(str(nid))
        if node is None or node["type"] not in subs:
            return [str(nid), slot]
        sg = subs[node["type"]]
        for l in sg.get("links", []):
            if l["target_id"] == -20 and l["target_slot"] == slot:
                if l["origin_id"] == -10:
                    return inst_input_value(node, l["origin_slot"])
                return [str(nid) + "_" + str(l["origin_id"]), l["origin_slot"]]
        raise RuntimeError("subgraph output not found " + str(nid) + " " + str(slot))
    def convert(node, link_resolver):
        inputs, wmap = {}, widget_map(node)
        for inp in node.get("inputs", []):
            if inp.get("link") is not None:
                inputs[inp["name"]] = link_resolver(inp["link"])
            elif "widget" in inp:
                inputs[inp["name"]] = wmap.get(inp["name"])
        ct = cls(node["type"])
        vals = list(node.get("widgets_values") or [])
        left = vals[sum(1 for i in node.get("inputs", []) if "widget" in i):]
        req = list(((info.get(ct, {}).get("input", {}) or {}).get("required", {}) or {}).keys())
        for name in req:
            if name not in inputs and left:
                inputs[name] = left.pop(0)
        return {"class_type": ct, "inputs": inputs}
    graph = {}
    for n in wf.get("nodes", []):
        if n["type"] in ("Note", "MarkdownNote") or n["type"] in subs:
            continue
        graph[str(n["id"])] = convert(n, lambda lid: resolve_output(str(top_links[lid][1]), top_links[lid][2]))
    for n in wf.get("nodes", []):
        if n["type"] not in subs:
            continue
        sg = subs[n["type"]]
        ilinks = {l["id"]: l for l in sg.get("links", [])}
        def make_resolver(inst, ilinks):
            def resolve(link_id):
                l = ilinks[link_id]
                if l["origin_id"] == -10:
                    return inst_input_value(inst, l["origin_slot"])
                return [str(inst["id"]) + "_" + str(l["origin_id"]), l["origin_slot"]]
            return resolve
        for inode in sg.get("nodes", []):
            if inode["type"] in ("Note", "MarkdownNote"):
                continue
            graph[str(n["id"]) + "_" + str(inode["id"])] = convert(inode, make_resolver(n, ilinks))
    img_name = upload_image("/marimo/duel_key1.png", args.image_file_name)
    print("uploaded", img_name, flush=True)
    for nid in list(graph):
        if graph[nid]["class_type"] == "LoraLoaderModelOnly":
            model_in = graph[nid]["inputs"].get("model")
            print("bypass lora placeholder", nid, "->", model_in, flush=True)
            for other in graph.values():
                for k, v in list(other["inputs"].items()):
                    if isinstance(v, list) and len(v) == 2 and str(v[0]) == nid:
                        other["inputs"][k] = model_in
            del graph[nid]
    for nid, node in graph.items():
        ct, ins = node["class_type"], node["inputs"]
        if ct == "UNETLoader":
            ins["unet_name"] = DIFF
        elif ct == "CLIPLoader":
            ins["clip_name"] = ENC
        elif ct == "VAELoader":
            ins["vae_name"] = "minimax_h3_audio_vae_fp32.safetensors" if "audio" in str(ins.get("vae_name", "")) else "minimax_h3_video_vae_fp16.safetensors"
        elif ct == "LoadImage":
            ins["image"] = img_name
        elif ct == "MiniMaxH3ImageToVideo":
            ins["prompt"] = PROMPT; ins["width"] = 1344; ins["height"] = 768; ins["length"] = args.length
        elif ct == "RandomNoise":
            ins["noise_seed"] = args.seed
        elif ct == "SaveVideo":
            ins["filename_prefix"] = args.label
        if "adapter_name" in ins:
            ins["adapter_name"] = HEAD
    for nid in sorted(graph, key=lambda x: (len(x), x)):
        print("FINAL", nid, graph[nid]["class_type"], json.dumps(graph[nid]["inputs"], default=str)[:400], flush=True)
    json.dump(graph, open("/marimo/pih3_workspace/" + args.label + "_graph_api.json", "w"), indent=1)
    t0 = time.time()
    res = post("/prompt", {"prompt": graph, "client_id": "nvfp4"})
    pid = res["prompt_id"]
    print("submitted", pid, time.strftime("%H:%M:%S", time.gmtime()), "UTC", flush=True)
    while True:
        hist = get("/history/" + pid)
        if pid in hist:
            h = hist[pid]; status = h.get("status", {})
            print("status", status, flush=True)
            if status.get("status_str") == "error":
                print(json.dumps(h, indent=1)[:8000], flush=True); sys.exit(1)
            files = []
            for o in h.get("outputs", {}).values():
                for key in ("videos", "gifs", "images"):
                    files += o.get(key, [])
            print("outputs", files, flush=True)
            for f in files:
                srcp = os.path.join("/marimo/pih3_workspace/ComfyUI/output", f.get("subfolder", ""), f["filename"])
                if srcp.endswith(".mp4") and os.path.exists(srcp):
                    os.makedirs("/marimo/pih3_workspace/output", exist_ok=True)
                    dst = "/marimo/pih3_workspace/output/" + args.label + ".mp4"
                    shutil.copy(srcp, dst)
                    print("copied", dst, os.path.getsize(dst), flush=True)
                    break
            break
        if time.time() - t0 > 3600:
            print("TIMEOUT", flush=True); sys.exit(2)
        time.sleep(2)
    print("RENDER_DONE label=" + args.label + " seconds=" + str(round(time.time() - t0, 1)), flush=True)
    '''
    open("/marimo/nvfp4_render.py", "w").write(_code)
    import subprocess as _s
    print(_s.run(["/marimo/pih3_workspace/.venv/bin/python", "-m", "py_compile", "/marimo/nvfp4_render.py"], capture_output=True, text=True).stderr)
    print("written nvfp4_render", len(_code))


@app.cell
def _():
    import subprocess as _sp2; _sp2.run(["/marimo/pih3_workspace/.venv/bin/python", "-u", "nvfp4_render.py", "--label", "pih3_4step_i2v_1344x768_seed31_nvfp4_10s_warm", "--length", "243", "--seed", "31", "--image-file-name", "duel_key1_10s_warm.png"], cwd="/marimo")


@app.cell
def _(mo):
    exec("import zipfile,os,re\nlabels=['pih3_4step_i2v_1344x768_seed31_nvfp4_10s_fresh','pih3_4step_i2v_1344x768_seed31_nvfp4_10s_warm']\nzp='/marimo/'+labels[1]+'.zip'\nwith zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:\n    z.write('/marimo/pih3_workspace/output/'+labels[1]+'.mp4',labels[1]+'.mp4')\n    z.write('/marimo/pih3_workspace/'+labels[1]+'_graph_api.json',labels[1]+'_graph_api.json')\nprint('warm zip',zp,os.path.getsize(zp))\nallz='/marimo/pih3_nvfp4_10s_clips.zip'\nwith zipfile.ZipFile(allz,'w',zipfile.ZIP_DEFLATED) as z:\n    for l in labels:\n        z.write('/marimo/pih3_workspace/output/'+l+'.mp4',l+'.mp4')\n        z.write('/marimo/pih3_workspace/'+l+'_graph_api.json',l+'_graph_api.json')\n        print(l,os.path.getsize('/marimo/pih3_workspace/output/'+l+'.mp4'))\nprint('all zip',allz,os.path.getsize(allz))\nlines=open('/marimo/pih3_workspace/comfyui.log',errors='replace').readlines()\nkw=re.compile(r'Spark-H3|Prompt executed|s/it',re.I)\nprint(chr(10).join([l.rstrip() for l in lines[-120:] if kw.search(l)][-20:]))")
    mo.vstack([mo.download(open('/marimo/pih3_4step_i2v_1344x768_seed31_nvfp4_10s_warm.zip','rb').read(), filename='pih3_4step_i2v_1344x768_seed31_nvfp4_10s_warm.zip', label='pih3_4step_i2v_1344x768_seed31_nvfp4_10s_warm.zip'), mo.download(open('/marimo/pih3_nvfp4_10s_clips.zip','rb').read(), filename='pih3_nvfp4_10s_clips.zip', label='pih3_nvfp4_10s_clips.zip')])


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
