# RVC ovoz klon (Muxlisa Asomiddin -> foydalanuvchi tembri)

Ovoz yozuvi va o'qitilgan model bu omborga YUKLANMAYDI (shaxsiy ma'lumot).

1. git clone --depth 1 https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI rvc
2. git apply preprocess-tail-fix.patch  (3.7 s dan qisqa bo'laklar tashlab ketilmasin)
3. hf download lj1995/VoiceConversionWebUI --include "hubert_base/*" rmvpe.pt pretrained_v2/f0G40k.pth pretrained_v2/f0D40k.pth mute.zip
4. PYTHONPATH=. python -m train.preprocess ds 40000 4 logs/men False 3.7
   python -m train.dataset.extract_f0 cpu logs/men 4 rmvpe
   python -m train.dataset.extract_hubert_feature cpu 1 0 logs/men v2 False
5. filelist.txt + configs/v1/40k.json -> logs/men; python -m train.train -e men -sr 40k -f0 1 -bs 4 -g "" -te 200 -se 25 -pg ... -pd ... -l 1 -c 0 -sw 1 -v v2
6. python -m train.train_index men v2 assets/indices 2
7. Inferens: python -m infer.cli --model men --input asomiddin.wav --output out.wav --pitch 5 --index-rate 0.75 --protect 0.33
