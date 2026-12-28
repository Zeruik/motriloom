"""Generate a deterministic, fictional observation exercise. No device interface."""
from __future__ import annotations
import csv
import json
import math
import random
from pathlib import Path

ORIGIN = "SYNTHETIC_ONLY"
TERRAIN = ("level","slope","steps")
SENSORS = ["accel_z_m_s2","gyro_y_deg_s","hip_left_deg","hip_right_deg","current_A","torque_Nm"]
VISION = ["visual_slope","visual_edges","visual_confidence"]


def illustration(land, index):
    from PIL import Image, ImageDraw
    w,h = 224,128
    image = Image.new("RGB",(w,h),(184,222,238))
    draw = ImageDraw.Draw(image)
    draw.ellipse((155,12,183,40),fill=(253,243,190))
    draw.polygon([(0,65),(38,21),(75,55),(105,31),(188,82),(224,40),(224,110),(0,100)],fill=(104,158,178))
    draw.polygon([(0,81),(55,47),(140,94),(213,51),(224,84),(224,128),(0,128)],fill=(54,106,124))
    for x in range(w):
        y = (92,116-x//3,116-(x//28)*9)[land]
        draw.line((x,y,x,128),fill=(30,67,89))
        draw.line((x,y,x,y+4),fill=(56,207,163))
    draw.text((8,6),"SYNTHETIC",fill=(16,43,69))
    draw.ellipse((8+index%36,112,12+index%36,116),fill=(238,250,251))
    return image


def generate(folder: Path, subjects=12, steps=144, *, media=True):
    from contextlib import nullcontext
    if media:
        import av
    folder.mkdir(parents=True,exist_ok=True)
    rng = random.Random(297)
    with (folder/"observations.csv").open("w",newline="",encoding="utf-8") as out, \
            (folder/"vision.jsonl").open("w",encoding="utf-8",newline="\n") as visual, \
            (av.open(str(folder/"scene.avi"), "w", format="avi") if media else nullcontext()) as movie:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["subject","session","timestamp_ms",*SENSORS,"terrain","source"])
        if media:
            video = movie.add_stream("mjpeg", rate=5)
            video.width, video.height, video.pix_fmt = 224,128,"yuvj420p"
            video.thread_count = 1
        frame_index = 0
        for s in range(subjects):
            sid, session = f"sim-{s+1:02}",f"take-{s+1:02}"
            bias = rng.uniform(-1., 1.)
            for i in range(steps):
                t = i * 50
                land = (s+i//(steps//3))%3
                phase = i*.235+s*.61
                wave = math.sin(phase)
                noise = lambda std:rng.gauss(0,std)
                left = 11+land*4+(9+2*land)*wave+bias+noise(.45)
                right = 10+land*4-(10+land)*wave-bias+noise(.5)
                readings = [9.8 + (.6+.6*land)*math.cos(phase*2)+noise(.21),
                            (24+8*land)*math.cos(phase)+noise(2),
                            left,right,1+land*.17+abs(wave)*.52+noise(.14),
                            2+math.cos(phase)*.65+land*.29+noise(.25)]
                vals = [round(n,5) for n in readings]
                if (i+s*7)%67 == 17:
                    vals[0] = ""
                if (i+s)%97 == 53:
                    vals[4] = ""
                label = "" if i==66 and s%3==0 else TERRAIN[land]
                writer.writerow([sid,session,t,*vals,label,ORIGIN])
                if i%4 or i in (72,76):
                    continue
                if media:
                    image = illustration(land,i)
                    if frame_index == 0:
                        image.save(folder/"scene.png")
                    for packet in video.encode(av.VideoFrame.from_image(image)):
                        movie.mux(packet)
                feat = dict(subject=sid,session=session,timestamp_ms=t,source=ORIGIN,
                            visual_slope=round((.1,.52,.35)[land]+noise(.15),5),
                            visual_edges=round((.25,.39,.77)[land]+noise(.11),5),
                            visual_confidence=round(rng.uniform(.66,.97),5),
                            media_file="scene.avi",frame_index=frame_index)
                if not media:
                    del feat["media_file"],feat["frame_index"]
                visual.write(json.dumps(feat, separators=(",",":"))+"\n")
                frame_index += 1
        if media:
            for packet in video.encode():
                movie.mux(packet)
    return sorted(folder.iterdir())
