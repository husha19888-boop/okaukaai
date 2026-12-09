#!/bin/bash
# Diktor/jurnalist uslubidagi ovoz ishlovi: master.sh kirish.wav chiqish.wav
ffmpeg -v error -y -i "$1" -af "\
highpass=f=75,\
equalizer=f=180:t=q:w=1.0:g=2.5,\
equalizer=f=400:t=q:w=1.2:g=-2,\
equalizer=f=3500:t=q:w=1.0:g=3,\
equalizer=f=7000:t=q:w=2:g=-2.5,\
deesser=i=0.4:m=0.5:f=0.5,\
acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,\
alimiter=limit=0.89,\
loudnorm=I=-16:TP=-1.5:LRA=7" -ar 44100 -ac 1 "$2"
