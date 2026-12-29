# The video

`shots.js` lists the shots, their text and their timing. Everything runs at 30 pictures a second and 120 beats a minute, so every cut falls on a beat.

```sh
python src/blender_build.py                              # blender/chair_9p5.blend
python promo/video/room.py black work/v_black 0 44
python promo/video/room.py red work/v_red 45 164
python promo/video/turn.py work/v_turn
node promo/video/make.cjs work work/out 0 960            # needs Playwright
bash promo/video/music.sh work/music.mp3 34000           # needs an ElevenLabs key
python promo/video/beat.py work/music.mp3                # shows where the first beat lies
bash promo/video/finish.sh work/out work/music.mp3 video.mp4 0.066
```

The last number cuts the start of the music so that its first beat meets the first picture. The music and the finished video are not in this repository.
