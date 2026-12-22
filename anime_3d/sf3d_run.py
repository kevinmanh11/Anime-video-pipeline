import os, shutil
os.environ['no_proxy']=''; os.environ['NO_PROXY']=''
from gradio_client import Client, handle_file
c=Client('stabilityai/stable-fast-3d', verbose=True, httpx_kwargs={'timeout':180})
res=c.predict(input_image=handle_file('assets/sw_front_small.jpg'), foreground_ratio=0.9,
    remesh_option='None', vertex_count=-1, texture_size=1024, api_name='/run_button')
print('RESULT',res)
for r in res:
    if r and os.path.exists(str(r)):
        dst='out/sf3d'+os.path.splitext(str(r))[1]
        shutil.copy(str(r),dst); print('copied',dst,os.path.getsize(dst))
