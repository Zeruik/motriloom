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

# The lesson and empty headers are separate so teachers never need to remove
# invented measurements or a synthetic origin marker from a working table.
PAIR_INPUTS = ('accel_z_m_s2','gyro_y_deg_s','current_A','torque_Nm')
PAIR_TARGET = 'hip_angle_deg'
PAIR_FEATURE = 'visual_slope_deg'
PAIR_KEYS = ('subject','session','experiment','capture_ms')
PAIR_GUIDE = """融训 · 双表核对 / Two-table clock lesson

SYNTHETIC_ONLY 文件夹只有虚构的离线观测。不要把练习行合入工作表。
Only fictional observations in SYNTHETIC_ONLY. Never mix them with other records.

1. 选择「导入双表」。先选 01-primary.csv，再选 02-visual.csv。
   Import two tables, primary first and visual second. Use an authorized local copy.
2. 两表都选 subject、session、experiment、capture_ms、ms 和 available_ms。
   Both streams use the same millisecond clock within each subject/session/experiment.
   每个实验段以共同起点为 0。重置时两表同时更换实验段代号。先校正异源时钟。
   Reset both streams to zero together under a new segment ID. Align clocks before import.
   同一对象的所有会话共用一个去标识代号。同一会话若重置，请更换 experiment。
   Keep a stable anonymous subject code across sessions. Do not enter names.
3. 选「预测下次观测」。目标 hip_angle_deg，窗口 4，步长 1，预测下一保留行。
   Forecast next hip_angle_deg. Window 4, stride 1. Inputs only / 只选以下输入
   主表 Primary   accel_z_m_s2, gyro_y_deg_s, current_A, torque_Nm
   视觉 Visual    visual_slope_deg
   单位分别为 m/s²、°/s、A、N·m、°。仅为观测值，不产生控制指令。
   Units are descriptive. No automatic conversion. Offline observations only.
4. 点「核对设置」。5 条序列只对应 3 个独立对象。空值不补，窗口计数先看分组。
   Check settings. Five sequences represent three subjects. Never fill missing labels.
   100 ms 采集，120 ms 接收，160 ms 特征完成。140 ms 不得使用，180 ms 可用。
   Capture 100 ms, receipt 120 ms, ready 160 ms. Exclude at 140 ms, allow at 180 ms.
   200 ms 帧可用时间未知，不能采用。较早的 100 ms 帧可沿用至 340 ms，360 ms 已过期。
   The 200 ms frame has no ready time. The 100 ms frame expires after 340 ms at max age 240 ms.
5. Blank 目录是空白模板。时钟列和分组列不能作输入。不要在表中写入姓名或学校资料。
   Blank contains headers only. Keep clocks and group identifiers out of model inputs.
   available_ms 填实际可供预测使用的时刻。没有证据时留空，已映射的空值不能使用。
   Enter the actual feature-ready time. A mapped blank is unavailable.
   整列未知时取消该可见列映射，只能做离线采集配对。接收后还有处理时不得用接收时间替代。
   Without ready times, clear that mapping for offline capture-only pairing. Receipt alone
   is insufficient if decoding or processing follows. Record the clock and resets separately.
   请先完成 Clock-notes.txt。程序不读取这份说明，也不能验证提供方或真实实时性能。
   Complete Clock-notes.txt separately. It is not parsed or proof of real-time performance.
"""


def write_pair_lesson(folder):
    """Create a fresh offline lesson. Never replace the caller's files."""
    folder.mkdir()
    blank, example = folder/'Blank', folder/ORIGIN
    blank.mkdir()
    example.mkdir()
    headers = [PAIR_KEYS+('available_ms',)+PAIR_INPUTS+(PAIR_TARGET,),
               PAIR_KEYS+('received_ms','available_ms',PAIR_FEATURE)]
    groups = [('A','s1','e1'),('A','s1','e2'),('A','s2','e1'),
              ('B','s1','e1'),('C','s1','e1')]
    paths = []
    for index, name in enumerate(('01-primary.csv','02-visual.csv')):
        with (blank/name).open('x',encoding='utf-8-sig',newline='') as f:
            csv.writer(f).writerow(headers[index])
        path = example/name
        paths.append(path)
        with path.open('x',encoding='utf-8-sig',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(headers[index]+('source',))
            for g, key in enumerate(groups):
                if not index:
                    for i, t in enumerate(range(40,361,20)):
                        writer.writerow((*key,t,t,round(9.7+.02*g+.01*(i%5),2),
                                         2*g+i%7,round(.2+g*.1+.01*i,2),
                                         round(.3+g*.05+.02*(i%3),2),10+g+i%8,ORIGIN))
                else:
                    writer.writerow((*key,100,120,160,5+g,ORIGIN))
                    writer.writerow((*key,200,220,'',35+g,ORIGIN))
    (folder/'Read-me.txt').write_text(PAIR_GUIDE,encoding='utf-8-sig')
    (blank/'Clock-notes.txt').write_text(
        '共同时间基准与单位 / Common clock and units\n'
        '两表起点、复位和分段约定 / Origins, resets and segment IDs\n'
        '同步校正和剩余不确定度 / Clock correction and uncertainty\n'
        '采集、接收和特征可用时间的记录依据 / Capture, receipt and readiness evidence\n'
        '目标含义、输入单位及缺失说明 / Target, units and missing values\n',
        encoding='utf-8-sig')
    return paths
