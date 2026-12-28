import subprocess, time
anims=[('idle','IDLE',1),('walk','WALK x3',3),('run','RUN x3',3),('jump','JUMP',1),('shoot','SHOOT',1),('crouch_shoot','CROUCH SHOOT',1),('hurt','HURT',1),('death','DEATH',1)]
parts=[]; t0=time.time()
for name,label,rep in anims:
    out=f'clips/part_{name}.mp4'
    vf=(f"color=c=0xf2ead8:s=720x1280:r=30[bg];[0:v]scale=680:-1[fg];"
        f"[bg][fg]overlay=(W-w)/2:300:shortest=1,"
        f"drawtext=text='{label}':fontsize=44:fontcolor=0x333333:x=(w-text_w)/2:y=120,"
        f"drawtext=text='Chibi Archer - Spine 35 bones':fontsize=28:fontcolor=0x666666:x=(w-text_w)/2:y=190,"
        f"fps=60,format=yuv420p")
    subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-stream_loop',str(rep-1),
      '-i',f'frames/{name}/archer_{name}_%04d.png','-filter_complex',vf,
      '-c:v','libx264','-crf','20','-preset','ultrafast',out],check=True)
    parts.append(out); print(name,'ok',flush=True)
open('concat.txt','w').write('\n'.join(f"file '{p}'" for p in parts))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','concat.txt','-c','copy','clips/v01_archer_8_dong_tac.mp4'],check=True)
print('build_s',round(time.time()-t0,1))
