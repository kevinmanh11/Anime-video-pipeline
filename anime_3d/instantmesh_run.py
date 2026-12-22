import os, shutil
os.environ['no_proxy']=''; os.environ['NO_PROXY']=''
from gradio_client import Client, handle_file
c=Client('TencentARC/InstantMesh', verbose=True, httpx_kwargs={'timeout':300})
print('preprocess', c.predict(input_image=handle_file('assets/sw_front_small.jpg'),
    do_remove_background=True, api_name='/preprocess'))
print('mvs', c.predict(input_image=handle_file('assets/sw_front_small.jpg'),
    sample_steps=40, sample_seed=42, api_name='/generate_mvs'))
res=c.predict(api_name='/make3d')
print('RESULT',res)
for r in res:
    if r and os.path.exists(str(r)):
        dst='out/instantmesh'+os.path.splitext(str(r))[1]
        shutil.copy(str(r),dst); print('copied',dst,os.path.getsize(dst))
