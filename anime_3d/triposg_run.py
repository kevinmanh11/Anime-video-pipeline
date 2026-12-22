import os, shutil
os.environ['no_proxy']=''; os.environ['NO_PROXY']=''
from gradio_client import Client, handle_file
c=Client('VAST-AI/TripoSG', verbose=True, httpx_kwargs={'timeout':180})
res=c.predict(image=handle_file('assets/sw_front_small.jpg'), seed=42,
    num_inference_steps=25, guidance_scale=7.0, simplify=True, target_face_num=50000,
    api_name='/image_to_3d')
print('RESULT',res)
r=res if isinstance(res,str) else (res[0] if res else None)
if r and os.path.exists(str(r)):
    dst='out/triposg'+os.path.splitext(str(r))[1]
    shutil.copy(str(r),dst); print('copied',dst,os.path.getsize(dst))
