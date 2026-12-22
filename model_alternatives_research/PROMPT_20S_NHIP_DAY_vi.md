# Prompt 20 giây nhịp dày — bà lão đấu lính (FastH3 i2v, 480p)

Chuẩn bị 2026-12-20 sau nhận xét của Steven về clip seed32 20 giây:
"Nhịp độ chậm quá". Nguyên nhân: prompt gốc viết cho 6 giây (4 nhịp)
bị kéo ra 20 giây nên model tự giãn nhịp và thêm đoạn đứng vòng quanh.

Bản này viết riêng cho 20 giây: **12 nhịp đánh nối nhau, mỗi nhịp
khoảng 1,6 giây, không có đoạn đứng chờ/vòng quanh**. Chưa render,
chờ Steven chốt.

## Thông số render dự kiến (giống seed32 để so công bằng)

- Mode: i2v từ ảnh khóa `duel_key1.png`
- 832×480, length 481 frame @24fps (~20 giây), 8 bước
- Seed đề xuất: 33
- Kỳ vọng thời gian: khoảng 100 giây render như seed32 (100,5 giây),
  upscale lanczos thêm khoảng 26 giây

## Prompt (dán nguyên văn vào --prompt)

```
integrated_multimodal_description: [Shot 1] A hand-drawn 2D anime duel at full speed in a sunlit bamboo forest clearing, fast relentless pacing, a new strike or dodge every 1.5 seconds, nobody ever stands still or circles idly. A young armored soldier with exactly one steel sword fights a small elderly woman with exactly one wooden staff. 0.0-1.6s: the soldier lunges in a running thrust; the old woman sidesteps and parries with her staff, sparks bursting. 1.6-3.2s: she spins the staff low at his ankles; he hops over it and slashes down, she rolls aside as the blade cuts dirt. 3.2-4.8s: close-up with speed lines, she jabs the staff into his chest plate, he staggers back two steps with real weight. 4.8-6.4s: he feints left, cuts right; she ducks under the blade, hair and robes whipping, and sweeps his front leg. 6.4-8.0s: he drops to one knee, blocks her overhead staff strike with his sword, wood cracking against steel. [Shot 2] 8.0-9.6s: low angle, he springs up into a rising slash; she leans back, blade missing her face by inches, bamboo leaves slicing in half. 9.6-11.2s: rapid exchange, three staff strikes against three sword blocks in quick succession, each impact throwing sparks and dust, feet constantly repositioning with grounded footwork. 11.2-12.8s: she hooks his sword arm with the staff and twists; he drops low, spins free and backhands a slash she barely parries. 12.8-14.4s: he kicks a cloud of dirt, lunges through it; she vaults over his shoulders using the staff, landing behind him. [Shot 3] 14.4-16.0s: he whirls around slashing; she catches the blade between staff and forearm guard, they strain face to face. 16.0-17.6s: she shoves him back, strikes his wrist, his sword flies and sticks into a bamboo trunk. 17.6-20.0s: unarmed, he charges with a shoulder tackle; she sidesteps, trips him with the staff, he crashes into the dirt and rolls to a stop, she plants the staff and holds the final winning pose, breathing hard, dust settling. Exactly one sword and one staff for the whole clip, consistent faces, costumes and weapon lengths, no extra limbs, no morphing, no text, no slow motion, no idle circling. overall_soundscape: steel ringing on wood in rapid rhythm, cloth whipping, feet scraping dirt, bamboo leaves rustling, grunts of effort. non_diegetic_music: fast tense taiko drums accelerating, single shamisen line, climax at the disarm.
```

## Phương án so sánh: 3 clip 6 giây nối nhau

Số đo thật tối 2026-12-19 ở 480p: clip 141 frame (5,875 giây)
render 25,4 giây. Ba clip như vậy = 17,6 giây phim, khoảng
76 giây render — nhanh hơn một clip 20 giây (100,5 giây) và nhịp
đã được chứng minh dày ở seed1-4 (8,4/10). Đánh đổi: 2 mối nối
cắt cảnh và tư thế đầu mỗi clip quay về ảnh khóa, phải che bằng
cắt cận cảnh/đổi góc. Clip 20 giây một mạch thắng ở liền mạch,
thua ở tốc độ render và rủi ro model không giữ nhịp 12 nhịp.

Khuyến nghị: render seed33 nhịp dày một lần để đo model có theo
timestamp 20 giây không; nếu vẫn giãn nhịp, chuyển hẳn sang
shot ~6 giây cho pipeline 10 phút/ngày.
