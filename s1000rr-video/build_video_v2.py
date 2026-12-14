import os
import subprocess
import math
from PIL import Image, ImageDraw, ImageFont

FFMPEG = "/usr/local/lib/python3.11/dist-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"
BASE = "/home/user/Rs-ai/s1000rr-video"
IMG_DIR = "/home/user/Rs-ai/image-search"
BUILD = os.path.join(BASE, "build_v2")
AUDIO = os.path.join(BASE, "audio_v2")
OUT = os.path.join(BASE, "BMW_S1000RR_Review_Sinhala_YouTube.mp4")

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

os.makedirs(BUILD, exist_ok=True)

def run(cmd):
    print("+", " ".join(cmd[:7]), "...")
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:])
        raise SystemExit(r.returncode)
    return r.stdout

def make_title_card(path, title, subtitle="", footer="", tagline=""):
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (10, 10, 12))
    draw = ImageDraw.Draw(img)
    # diagonal lines
    for x in range(-400, W+400, 100):
        draw.line([(x, 0), (x+500, H)], fill=(28, 28, 32), width=2)
    # red accents
    draw.rectangle([0, 430, W, 435], fill=(200, 30, 30))
    draw.rectangle([0, 690, W, 695], fill=(200, 30, 30))
    # corner marks
    draw.rectangle([70, 70, 150, 76], fill=(200,30,30))
    draw.rectangle([70, 76, 76, 150], fill=(200,30,30))
    draw.rectangle([W-150, H-76, W-70, H-70], fill=(200,30,30))
    draw.rectangle([W-76, H-150, W-70, H-70], fill=(200,30,30))

    font_title = ImageFont.truetype(FONT_BOLD, 126)
    font_sub = ImageFont.truetype(FONT_REG, 54)
    font_footer = ImageFont.truetype(FONT_REG, 38)
    font_tag = ImageFont.truetype(FONT_BOLD, 34)

    bbox = draw.textbbox((0,0), title, font=font_title)
    tw = bbox[2]-bbox[0]
    tx = (W - tw)//2
    ty = 470
    draw.text((tx+4, ty+4), title, font=font_title, fill=(0,0,0))
    draw.text((tx, ty), title, font=font_title, fill=(255,255,255))

    if subtitle:
        bbox = draw.textbbox((0,0), subtitle, font=font_sub)
        sw = bbox[2]-bbox[0]
        sx = (W - sw)//2
        sy = 610
        draw.text((sx+2, sy+2), subtitle, font=font_sub, fill=(0,0,0))
        draw.text((sx, sy), subtitle, font=font_sub, fill=(225,225,225))

    if tagline:
        bbox = draw.textbbox((0,0), tagline, font=font_tag)
        sw = bbox[2]-bbox[0]
        sx = (W - sw)//2
        sy = 350
        # pill background
        pad_x, pad_y = 30, 14
        draw.rectangle([sx-pad_x, sy-pad_y, sx+sw+pad_x, sy+(bbox[3]-bbox[1])+pad_y], fill=(200,30,30))
        draw.text((sx, sy), tagline, font=font_tag, fill=(255,255,255))

    if footer:
        bbox = draw.textbbox((0,0), footer, font=font_footer)
        fw = bbox[2]-bbox[0]
        fx = (W - fw)//2
        fy = 930
        draw.text((fx, fy), footer, font=font_footer, fill=(170,170,170))

    img.save(path, quality=95)
    print("made", path)

def make_end_card(path):
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (10, 10, 12))
    draw = ImageDraw.Draw(img)
    for x in range(-400, W+400, 100):
        draw.line([(x, 0), (x+500, H)], fill=(28, 28, 32), width=2)
    draw.rectangle([0, 380, W, 385], fill=(200, 30, 30))
    draw.rectangle([0, 720, W, 725], fill=(200, 30, 30))
    draw.rectangle([70, 70, 150, 76], fill=(200,30,30))
    draw.rectangle([70, 76, 76, 150], fill=(200,30,30))
    draw.rectangle([W-150, H-76, W-70, H-70], fill=(200,30,30))
    draw.rectangle([W-76, H-150, W-70, H-70], fill=(200,30,30))

    font_title = ImageFont.truetype(FONT_BOLD, 110)
    font_sub = ImageFont.truetype(FONT_REG, 52)
    font_small = ImageFont.truetype(FONT_REG, 40)
    font_cta = ImageFont.truetype(FONT_BOLD, 44)

    lines = [
        ("RIDE SAFE", font_title, (255,255,255), 430),
        ("Like  •  Comment  •  Subscribe", font_cta, (220,40,40), 580),
        ("BMW S 1000 RR | Superbike Review", font_small, (180,180,180), 660),
    ]
    for text, font, color, y in lines:
        bbox = draw.textbbox((0,0), text, font=font)
        tw = bbox[2]-bbox[0]
        draw.text(((W-tw)//2+2, y+2), text, font=font, fill=(0,0,0))
        draw.text(((W-tw)//2, y), text, font=font, fill=color)

    footer = "Specs vary by model year & market — check official BMW sources"
    bbox = draw.textbbox((0,0), footer, font=ImageFont.truetype(FONT_REG, 28))
    fw = bbox[2]-bbox[0]
    draw.text(((W-fw)//2, 960), footer, font=ImageFont.truetype(FONT_REG, 28), fill=(130,130,130))

    img.save(path, quality=95)
    print("made", path)

def make_segment(image_path, duration, out_path, label=None, zoom_dir="in", fade_in=0.4, fade_out=0.4):
    total_frames = int(math.ceil(duration * 30))
    if zoom_dir == "in":
        z_expr = "min(zoom+0.0008,1.18)"
    elif zoom_dir == "out":
        z_expr = "if(eq(on,1),1.18,max(1.0,zoom-0.0008))"
    else: # slow pan right via x
        z_expr = "1.12"

    vf_parts = [
        "scale=2880:1620:force_original_aspect_ratio=increase",
        "crop=2880:1620",
        f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30"
    ]

    if label:
        safe = label.replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")
        vf_parts.append("drawbox=x=0:y=ih-140:w=iw:h=140:color=black@0.45:t=fill")
        vf_parts.append(
            f"drawtext=fontfile={FONT_BOLD}:text='{safe}':fontcolor=white:fontsize=50:x=80:y=h-95:shadowcolor=black@0.8:shadowx=2:shadowy=2"
        )
        vf_parts.append("drawbox=x=80:y=ih-40:w=140:h=5:color=0xC81E1E@1:t=fill")
        # small brand tag top-right
        vf_parts.append("drawbox=x=w-320:y=40:w=280:h=54:color=black@0.35:t=fill")
        vf_parts.append(
            f"drawtext=fontfile={FONT_BOLD}:text='BMW S 1000 RR':fontcolor=white:fontsize=28:x=w-300:y=54:shadowcolor=black@0.6:shadowx=1:shadowy=1"
        )

    if fade_in > 0:
        vf_parts.append(f"fade=t=in:st=0:d={fade_in}")
    if fade_out > 0:
        st = max(0, duration - fade_out)
        vf_parts.append(f"fade=t=out:st={st:.3f}:d={fade_out}")

    vf_parts.append("format=yuv420p")
    vf = ",".join(vf_parts)

    cmd = [
        FFMPEG, "-y",
        "-loop", "1", "-i", image_path,
        "-vf", vf,
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-an",
        out_path
    ]
    run(cmd)
    return out_path

def mux_audio(video_path, audio_path, out_path, duration):
    cmd = [
        FFMPEG, "-y",
        "-i", video_path,
        "-i", audio_path,
        "-t", f"{duration:.3f}",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-af", f"afade=t=in:st=0:d=0.2,afade=t=out:st={max(0,duration-0.3):.3f}:d=0.3",
        "-movflags", "+faststart",
        out_path
    ]
    run(cmd)
    return out_path

def concat_segments(segment_paths, out_path):
    list_path = os.path.join(BUILD, "concat.txt")
    with open(list_path, "w") as f:
        for p in segment_paths:
            f.write(f"file '{p}'\n")
    cmd = [
        FFMPEG, "-y",
        "-f", "concat", "-safe", "0", "-i", list_path,
        "-c", "copy",
        "-movflags", "+faststart",
        out_path
    ]
    run(cmd)
    return out_path

# ---- Assets ----
title_card = os.path.join(BUILD, "title_card.jpg")
end_card = os.path.join(BUILD, "end_card.jpg")
make_title_card(title_card, "BMW S 1000 RR", "Superbike Review  |  Sinhala", "999cc  •  205 HP  •  303 km/h  •  ShiftCam", tagline="FULL REVIEW")
make_end_card(end_card)

# Source images (best picks)
img_pit = os.path.join(IMG_DIR, "bmw-s-1000-rr-2025-white-red-studio-side-3.jpg")      # 3840x2160
img_studio_rw = os.path.join(IMG_DIR, "bmw-s-1000-rr-2025-white-red-studio-side-1.jpg") # 2560x1600
img_side4 = os.path.join(IMG_DIR, "bmw-s-1000-rr-2025-white-red-studio-side-4.jpg")    # 1024x688
img_side2 = os.path.join(IMG_DIR, "bmw-s-1000-rr-2025-white-red-studio-side-2.webp")   # 1200x768
img_action_track = os.path.join(IMG_DIR, "bmw-s-1000-rr-track-action-racing-corner-3.jpg") # 1920x1080
img_action_track2 = os.path.join(IMG_DIR, "bmw-s-1000-rr-track-action-racing-corner-2.webp") # 1000x650
img_hero = os.path.join(IMG_DIR, "bmw-s1000rr-2023-black-detail-headlight--2.jpg")      # 1920x1080
img_studio_big = os.path.join(IMG_DIR, "bmw-s-1000-rr-superbike-studio-photo-2.jpg")    # 2657x1771
img_action = os.path.join(IMG_DIR, "bmw-s-1000-rr-motorcycle-riding-action-f-2.jpg")    # 1693x1270
img_side = os.path.join(IMG_DIR, "bmw-s1000rr-2023-black-detail-headlight--3.jpg")      # 954x1200
img_front = os.path.join(IMG_DIR, "bmw-s1000rr-2023-black-detail-headlight--4.jpg")     # 1080x723

# ---- Sections ----
sections = [
    ("01_hook", os.path.join(AUDIO, "01_hook.mp3"), 21.96, [
        (title_card, 3.5, None, "in"),
        (img_action_track, 18.46, "The Ultimate Superbike?", "in"),
    ]),
    ("02_design", os.path.join(AUDIO, "02_design.mp3"), 26.88, [
        (img_pit, 13.5, "Aggressive RR Design", "in"),
        (img_studio_big, 13.38, "M Winglets & Race Aero", "out"),
    ]),
    ("03_engine", os.path.join(AUDIO, "03_engine.mp3"), 36.64, [
        (img_action, 12.2, "999cc Inline-Four | BMW ShiftCam", "in"),
        (img_studio_rw, 12.2, "205 HP @ 13,000 rpm | 113 Nm", "out"),
        (img_hero, 12.24, "0-100 km/h ~3.3s | 303 km/h", "in"),
    ]),
    ("04_electronics", os.path.join(AUDIO, "04_electronics.mp3"), 32.88, [
        (img_front, 11.0, "Race Pro Modes + Rider Aids", "in"),
        (img_pit, 11.0, "DTC • ABS Pro • Slide Control • Wheelie Control", "out"),
        (img_action_track2, 10.88, "Quickshifter • Launch Control • 6.5-inch TFT", "in"),
    ]),
    ("05_chassis", os.path.join(AUDIO, "05_chassis.mp3"), 26.04, [
        (img_side, 13.0, "Fully Adjustable Suspension", "in"),
        (img_side4, 13.04, "Cast Aluminium Frame | Track Focus", "out"),
    ]),
    ("06_ride", os.path.join(AUDIO, "06_ride.mp3"), 22.08, [
        (img_action, 11.0, "Real-World Ownership Reality", "in"),
        (img_studio_big, 11.08, "Service • Insurance • History", "out"),
    ]),
    ("07_proscons", os.path.join(AUDIO, "07_proscons.mp3"), 20.68, [
        (img_action_track, 10.34, "Pros: Power • Electronics • Brakes", "out"),
        (img_studio_rw, 10.34, "Cons: Firm Ride • Cost • Aggressive Ergonomics", "in"),
    ]),
    ("08_outro", os.path.join(AUDIO, "08_outro.mp3"), 22.84, [
        (img_hero, 11.0, "BMW S 1000 RR | Track-Bred Legend", "in"),
        (end_card, 11.84, None, "in"),
    ]),
]

final_segments = []
for name, audio, dur, parts in sections:
    part_videos = []
    for i, (img, seg_dur, label, zoom_dir) in enumerate(parts):
        part_path = os.path.join(BUILD, f"{name}_part{i}.mp4")
        fade_in = 0.5 if i == 0 else 0.3
        fade_out = 0.5 if i == len(parts)-1 else 0.3
        make_segment(img, seg_dur, part_path, label=label, zoom_dir=zoom_dir, fade_in=fade_in, fade_out=fade_out)
        part_videos.append(part_path)

    if len(part_videos) == 1:
        seg_video = part_videos[0]
    else:
        seg_video = os.path.join(BUILD, f"{name}_video.mp4")
        concat_segments(part_videos, seg_video)

    seg_final = os.path.join(BUILD, f"{name}_final.mp4")
    mux_audio(seg_video, audio, seg_final, dur)
    final_segments.append(seg_final)
    print(f"=== section {name} done ===")

concat_segments(final_segments, OUT)
print("DONE:", OUT)
