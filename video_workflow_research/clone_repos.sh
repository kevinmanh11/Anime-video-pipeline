#!/bin/bash
export GIT_LFS_SKIP_SMUDGE=1 GIT_TERMINAL_PROMPT=0
repos=(
"zenstory-ai/drama-skills"
"iret77/ai-film-production"
"alperktt/awesome-minimax-h3-skills"
"HKUDS/ViMax"
"guyaga/storyboard-studio"
"nikhilash6/character-consistency-skill"
"jlacroix82/ai-video-movie-production"
"wuwangzhang1216/DirectorSKILL"
"lixiaoxiao9888-create/manju-laoli-skill"
"shyman159/seedance-prompts-skill"
"wddxh/ShortVideoDirector"
"universal-ai-film/universal-ai-film-director"
"SallyRS/video-director"
"MiniMax-AI/MiniMax-H3"
"gordonlu/awesome-minimax-h3-skills"
"dav-niu474/Omni-Forge-AI-Agent-Studio"
"oiuv/ai-short-drama"
)
for r in "${repos[@]}"; do
  name=$(echo "$r" | tr '/' '__')
  if [ -d "$name/.git" ]; then echo "SKIP $r"; continue; fi
  echo "CLONE $r"
  timeout 180 git clone --depth 1 --quiet "https://github.com/$r.git" "$name" && echo "OK $r $(du -sh "$name" | cut -f1)" || echo "FAIL $r"
done
echo DONE
du -sh .; ls -1
