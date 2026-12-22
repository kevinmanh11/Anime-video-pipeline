import os, shutil, json
os.environ['no_proxy']=''; os.environ['NO_PROXY']=''
from gradio_client import Client, handle_file
c=Client('tencent/Hunyuan3D-2.1', verbose=True, httpx_kwargs={'timeout':120})
res=c.predict(
    image=handle_file('assets/sw_front_small.jpg'),
    mv_image_front=handle_file('assets/sw_front_small.jpg'),
    mv_image_back=handle_file('assets/sw_back_small.jpg'),
    mv_image_left=handle_file('assets/sw_left_small.jpg'),
    mv_image_right=None,
    steps=30, guidance_scale=5.0, seed=1234, octree_resolution=256,
    check_box_rembg=True, num_chunks=8000, randomize_seed=False,
    api_name='/generation_all')
print('RESULT', res)
for i,r in enumerate(res[:2]):
    if r and os.path.exists(str(r)):
        dst=f'out/hunyuan_{i}'+os.path.splitext(str(r))[1]
        shutil.copy(str(r),dst); print('copied',dst)
