#!/usr/bin/env python3
"""Render self-hosted project illustrations. Requires Pillow; no network calls.

Use --fonts /directory/containing/DejaVuSans*.ttf to override the local font set.
GIF motion is intentionally confined to the illustration: text remains still.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "projects"
W, H, SCALE = 840, 480, 2
FRAMES, FRAME_MS = 50, 120
BG = "#101927"
PANEL = "#131f30"
WHITE = "#f3f6fb"
MUTED = "#adbdd1"
EDGE = "#293b52"
TAU = math.tau


def item(slug, repo, title, description, category, accent, tags, stack,
         art, status="Project", group="featured"):
    return dict(slug=slug, repo=repo, title=title.split("|"),
                description=description.split("|"), category=category,
                accent=accent, tags=tags, stack=stack, art=art,
                status=status, group=group)


PROJECTS = [
    item("home-brain", "home-brain", "Home Brain",
         "An AI council for a simulated|home, connected through Redis.",
         "MULTI-AGENT SYSTEMS", "#68ded3", ["8 agent roles", "3D prototype"],
         "Python · Redis · FastAPI · Three.js", "home", "Prototype"),
    item("llm-research", "llm-response-similarity", "LLM Response|Similarity",
         "Investigating behavioral alignment|and memorization in language models.",
         "LANGUAGE MODEL RESEARCH", "#b8a4ff", ["Purity · DMS · ParaScore"],
         "PyTorch · Transformers · BERTScore", "llm", "Research"),
    item("flightops", None, "FlightOps AI",
         "Flight delay recovery prediction|for airline operations decisions.",
         "AVIATION DECISION SUPPORT", "#80c9ff", ["Recovery minutes", "Human decision"],
         "LightGBM · PyTorch · FastAPI", "flight", "Private project"),
    item("cdc-chri", "cdc-chronic-health-risk", "CDC Chronic|Health Risk",
         "Mapping chronic disease burden|across U.S. census tracts.",
         "PUBLIC HEALTH RESEARCH", "#7de0ba", ["10 diseases", "PCA · CHRI"],
         "XGBoost · SHAP · Geo-analysis", "map", "Research"),
    item("jarvis", "jarvis-assistant", "Jarvis Assistant",
         "A macOS assistant with local speech,|model routing, and risk-tiered actions.",
         "PERSONAL AI SYSTEMS", "#b8a4ff", ["Local STT", "Model routing"],
         "Python · whisper.cpp · Ollama", "voice", "In development"),
    item("silent-signal", "silent-signal", "Silent Signal",
         "Recognizing emergency gestures|from body keypoints and motion.",
         "TEMPORAL COMPUTER VISION", "#ffb183", ["9 gestures", "Motion BiLSTM"],
         "PyTorch · MediaPipe · OpenCV", "gesture", "Research"),
    item("crack-detection", "structural-crack-detection", "Structural Crack|Detection",
         "Transfer learning for concrete|inspection and defect classification.",
         "INFRASTRUCTURE VISION", "#ffca7d", ["SDNET2018", "EfficientNet-B0"],
         "PyTorch · Transfer learning", "crack", group="vision"),
    item("cancer-detection", "histopathologic-cancer-detection", "Histopathologic|Cancer Detection",
         "Classifying metastatic cancer|in stained tissue image patches.",
         "MEDICAL IMAGE RESEARCH", "#f6a1cf", ["H&E tissue", "DenseNet121"],
         "PyTorch · CNNs · Model evaluation", "cells", "Research", "vision"),
    item("plant-disease", "plant-disease-detection", "Plant Disease|Detection",
         "Leaf classification connected|to a database and ETL pipeline.",
         "VISION + DATA ENGINEERING", "#9bdf8d", ["38 classes", "ResNet9"],
         "PyTorch · SQL Server · SSIS", "plant", group="vision"),
    item("intel-scenes", "intel-image-classification", "Intel Scene|Classification",
         "Recognizing natural and urban|scenes through transfer learning.",
         "SCENE UNDERSTANDING", "#80c9ff", ["6 categories", "ResNet50"],
         "PyTorch · torchvision", "scene", group="vision"),
    item("keypoints", "Keypoints_spidy_vision", "Keypoints|Spidy Vision",
         "On-device pose landmarks streamed|to a live browser dashboard.",
         "EDGE POSE ESTIMATION", "#68ded3", ["NVIDIA Jetson", "Pose landmarks"],
         "Python · OpenCV · Flask", "pose", group="vision"),
    item("web-anomaly", "spiderman-anomaly-detection", "W.E.B Anomaly|Detection",
         "Edge object detection with|rules, event logs, and alerts.",
         "EDGE VIDEO ANALYTICS", "#ff9b96", ["Jetson inference", "Rule engine"],
         "SSD-MobileNet-v2 · Flask · OpenCV", "camera", group="vision"),
    item("maryland-chri", "md-chronic-health-risk", "Maryland|Health Risk",
         "Comparing crude and age-adjusted|disease burden across counties.",
         "REGIONAL HEALTH ANALYTICS", "#7de0ba", ["24 counties", "Interactive map"],
         "CDC PLACES · PCA · AHRF", "compare", "Research", "data"),
    item("gaming-stocks", "gaming-stock-prediction", "Gaming Stock|Prediction",
         "A Spark pipeline for next-day|close-price regression.",
         "DISTRIBUTED MACHINE LEARNING", "#80c9ff", ["22 tickers", "Spark GBT"],
         "PySpark · MongoDB · Gradio", "chart", group="data"),
    item("ev-adoption", "ev-adoption-analysis", "EV Adoption|Analysis",
         "Exploring vehicle registrations|and public charging infrastructure.",
         "ENERGY DATA STORYTELLING", "#9bdf8d", ["DOE data", "2007–2024"],
         "Pandas · Matplotlib · Seaborn", "car", "Analysis", "data"),
    item("exoplanets", "exoplanet-discovery-analysis", "Exoplanet|Discovery",
         "A data story of new worlds,|discovery methods, and missions.",
         "ASTRONOMY DATA STORYTELLING", "#b8a4ff", ["NASA archive", "TAP API"],
         "Python · Pandas · Visualization", "orbit", "Analysis", "data"),
    item("payment-fraud", "payment-fraud-analytics", "Payment Fraud|Analytics",
         "Transaction scoring with boosted|trees and feature explanations.",
         "EXPLAINABLE MACHINE LEARNING", "#ffca7d", ["Temporal split", "SHAP"],
         "XGBoost · LightGBM · FastAPI", "payment", "Pipeline", "data"),
    item("satellite", "satellite-anomaly-detection", "Satellite|Anomaly Detection",
         "An autoencoder foundation for|NASA spacecraft telemetry analysis.",
         "TIME-SERIES MACHINE LEARNING", "#80c9ff", ["NASA SMAP / MSL", "LSTM AE"],
         "PyTorch · NumPy · MLflow", "satellite", "In development", "data"),
    item("health-rag", "health-rag-assistant", "CDC Health|RAG Assistant",
         "Retrieving public health reports|to support source-cited answers.",
         "RETRIEVAL-AUGMENTED GENERATION", "#68ded3", ["CDC MMWR", "Local LLM"],
         "ChromaDB · Ollama · FastAPI", "documents", "Pipeline", "data"),
    item("mlops", "mlops-model-serving", "MLOps|Model Serving",
         "Training, experiment tracking,|model registration, and API serving.",
         "MACHINE LEARNING SYSTEMS", "#b8a4ff", ["Model registry", "REST API"],
         "MLflow · FastAPI · Docker", "pipeline", "Pipeline", "data"),
]


def rgb(value):
    return tuple(bytes.fromhex(value.lstrip("#"))) if isinstance(value, str) else value


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))


class Canvas:
    def __init__(self, image):
        self.image = image
        self.d = ImageDraw.Draw(image)

    @staticmethod
    def points(points):
        return [(round(x * SCALE), round(y * SCALE)) for x, y in points]

    def line(self, points, color, width=2):
        self.d.line(self.points(points), fill=color, width=round(width * SCALE), joint="curve")

    def rect(self, bounds, fill=None, outline=None, radius=0, width=1):
        b = tuple(round(v * SCALE) for v in bounds)
        if radius:
            self.d.rounded_rectangle(b, radius=round(radius * SCALE), fill=fill,
                                    outline=outline, width=round(width * SCALE))
        else:
            self.d.rectangle(b, fill=fill, outline=outline, width=round(width * SCALE))

    def ellipse(self, bounds, fill=None, outline=None, width=1):
        self.d.ellipse(tuple(round(v * SCALE) for v in bounds), fill=fill,
                       outline=outline, width=round(width * SCALE))

    def dot(self, x, y, r, color):
        self.ellipse((x-r, y-r, x+r, y+r), color)

    def poly(self, points, fill=None, outline=None, width=1):
        self.d.polygon(self.points(points), fill=fill)
        if outline:
            self.line(points + [points[0]], outline, width)

    def text(self, pos, content, font, fill, anchor=None):
        self.d.text(tuple(round(v * SCALE) for v in pos), content,
                    font=font, fill=fill, anchor=anchor)


FONTS = {}


def font(size, bold=False, mono=False):
    key = size, bold, mono
    if key not in FONTS:
        artifact = Path("/usr/share/fonts/truetype/artifacts")
        if FONT_DIR:
            path = FONT_DIR / ("DejaVuSansMono.ttf" if mono else
                               "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
        else:
            path = artifact / ("dm-mono/DMMono_400Regular.ttf" if mono else
                               "dm-sans/DMSans_700Bold.ttf" if bold else
                               "dm-sans/DMSans_400Regular.ttf")
            if not path.exists():
                path = Path("/usr/share/fonts/truetype/dejavu") / (
                    "DejaVuSansMono.ttf" if mono else "DejaVuSans-Bold.ttf" if bold
                    else "DejaVuSans.ttf")
        FONTS[key] = ImageFont.truetype(str(path), size * SCALE)
    return FONTS[key]


def base_card(p, index):
    im = Image.new("RGB", (W * SCALE, H * SCALE), BG)
    c = Canvas(im)
    c.rect((1, 1, W-2, H-2), BG, EDGE, radius=24, width=2)
    a = p["accent"]
    c.rect((32, 30, 37, 54), a, radius=2)
    c.text((49, 29), f"{index:02d} / {p['category']}", font(18, mono=True), a)
    status = p["status"]
    f = font(20)
    sw = c.d.textlength(status, font=f) / SCALE
    c.rect((W-48-sw-22, 25, W-32, 62), mix(BG,a,.09), mix(BG,a,.28), radius=18)
    c.text((W-48-sw-12, 30), status, f, MUTED)
    title_font = font(40, bold=True)
    for j, line in enumerate(p["title"]):
        assert c.d.textlength(line, font=title_font)/SCALE < 474, (p["slug"], line)
        c.text((36, 96+47*j), line, title_font, WHITE)
    for j, line in enumerate(p["description"]):
        assert c.d.textlength(line, font=font(25))/SCALE < 484, (p["slug"], line)
        c.text((36, 218+32*j), line, font(25), MUTED)
    x = 36
    for tag in p["tags"]:
        tw = c.d.textlength(tag, font=font(21)) / SCALE
        c.rect((x, 310, x+tw+24, 351), mix(BG,a,.10), mix(BG,a,.25), radius=11)
        c.text((x+12, 316), tag, font(21), mix(WHITE,a,.45))
        x += tw+35
    assert x < 532, p["slug"]
    c.rect((554, 98, 806, 354), PANEL, mix(BG,a,.23), radius=20)
    for gx in range(573, 800, 28):
        for gy in range(118, 346, 28):
            c.dot(gx, gy, .7, mix(PANEL, a, .12))
    c.line([(36, 385), (804, 385)], EDGE, 1)
    c.dot(43, 423, 5, a)
    c.text((59, 408), p["stack"], font(21), MUTED)
    link = "Overview" if p["repo"] is None else "Explore"
    c.text((799, 408), link + "  ↗", font(22, bold=True), a, anchor="ra")
    return im


def artwork(c, kind, t, a):
    """A compact illustration, not a measurement, screenshot, or live status."""
    dim = mix(PANEL, a, .25)
    soft = mix(PANEL, a, .65)
    dark = mix(PANEL, a, .10)
    pulse = (1-math.cos(TAU*t))/2
    if kind == "home":
        def iso(x,y,z=0): return (680+(x-y)*36, 195+(x+y)*21-z)
        for x in range(3):
            for y in range(2):
                tile = [iso(x,y), iso(x+1,y), iso(x+1,y+1), iso(x,y+1)]
                c.poly(tile, mix(PANEL,a,.10+.08*((x+y)%2)), soft, 2)
                px,py = iso(x+.5,y+.5)
                c.dot(px,py,3+(1+math.sin(TAU*(t+(x+y)/6)))*2,a)
        c.line([iso(0,2),iso(0,0),iso(3,0),iso(3,2),iso(0,2)], a, 3)
        for x,y in [(0,0),(3,0),(3,2),(0,2)]:
            c.line([iso(x,y),iso(x,y,48)],soft,2)
        c.line([iso(0,0,48),iso(3,0,48),iso(3,2,48)],dim,2)
        theta=TAU*t
        c.dot(680+93*math.cos(theta),244+47*math.sin(theta),5,a)
    elif kind == "flight":
        pts=[(581+197*k/80, 280-94*math.sin(math.pi*k/110)) for k in range(81)]
        for k in range(0,79,4): c.line(pts[k:k+2],dim,2)
        for x,y in [pts[0],pts[-1]]:
            c.ellipse((x-8,y-8,x+8,y+8),dark,a,2)
        u=(1-math.cos(TAU*t))/2
        x=581+197*u; y=280-94*math.sin(math.pi*u*80/110)
        c.poly([(x+17,y-7),(x+8,y+3),(x+14,y+18),(x+8,y+21),
                (x,y+7),(x-15,y+10),(x-18,y+5),(x-4,y-1),
                (x-5,y-17),(x,y-20),(x+4,y-5)],a)
        c.line([(590,312),(770,312)],dim,2)
    elif kind == "llm":
        for j in range(3):
            x=595+81*j; y=179+(j%2)*65
            c.rect((x-27,y-21,x+27,y+20),dark,soft,10,2)
            for d in range(3): c.dot(x-11+d*11,y,2,a)
            if j<2: c.line([(x+30,y),(x+53,244 if j==0 else 179)],dim,2)
        for j in range(9):
            theta=j*2.4
            x=676+math.cos(theta)*(19+2*j)
            y=301+math.sin(theta)*(9+j/2)
            c.dot(x,y,3+1.5*math.sin(TAU*t+j),a if j%2 else soft)
    elif kind in ("map","compare"):
        for j in range(5):
            for i in range(6):
                x=584+i*32+(j%2)*4; y=139+j*35
                strength=.17+.38*((i*3+j*2)%7)/6
                c.rect((x,y,x+27,y+29),mix(PANEL,a,strength),dim,4)
        sx=584+187*(.5-.5*math.cos(TAU*t))
        c.line([(sx,130),(sx,319)],soft,2)
        if kind=="compare":
            c.rect((sx-9,218,sx+9,246),a,radius=7)
            c.line([(sx-2,226),(sx-2,238)],PANEL,2)
            c.line([(sx+3,226),(sx+3,238)],PANEL,2)
        else:
            c.ellipse((659-10*pulse,211-10*pulse,689+10*pulse,241+10*pulse),None,dim,2)
            c.dot(674,226,5,a)
    elif kind == "voice":
        c.ellipse((634,181,726,273),dark,dim,2)
        for i in range(13):
            h=8+32*(.5+.5*math.sin(TAU*t+i*.65))*(1-abs(i-6)/9)
            c.rect((594+i*13,227-h,600+i*13,227+h),a,radius=3)
        for x,y in [(603,148),(757,148),(603,305),(757,305)]:
            c.dot(x,y,6,soft)
            c.line([(x,y),(680,227)],dim,1)
    elif kind in ("gesture","pose"):
        dx=math.sin(TAU*t)*14
        pts=[(680,158),(680,198),(643,200),(618,228),(606+dx,185),
             (717,200),(740,224),(752-dx,175),(658,260),(704,260),
             (646,304),(718,304)]
        c.ellipse((665,137,695,167),dark,soft,2)
        links=[(1,2),(2,3),(3,4),(1,5),(5,6),(6,7),(1,8),(1,9),(8,9),(8,10),(9,11)]
        for i,j in links:c.line([pts[i],pts[j]],soft,3)
        for x,y in pts[1:]:c.dot(x,y,5,a)
        c.ellipse((592,173,620+dx,204),None,dim,1)
        if kind=="pose":
            corners(c,589,126,770,326,a)
    elif kind == "crack":
        c.rect((584,137,776,318),mix(PANEL,WHITE,.045),dim,12)
        for i in range(4):
            c.line([(591,166+i*38),(770,166+i*38)],EDGE,1)
        for i in range(3):c.line([(621+i*51,143),(621+i*51,310)],EDGE,1)
        pts=[(678,146),(658,177),(687,194),(667,219),(683,241),(657,270),(665,308)]
        c.line(pts,a,3)
        sy=151+152*(.5-.5*math.cos(TAU*t))
        c.line([(591,sy),(771,sy)],soft,2)
        corners(c,642,158,701,298,dim)
    elif kind == "cells":
        c.ellipse((579,126,783,330),dark,dim,2)
        for j in range(4):
            for i in range(4):
                x=617+i*39+math.sin(i+j)*9
                y=167+j*39+math.cos(i+j)*7
                r=11+((i*3+j)%4)
                c.ellipse((x-r,y-r,x+r,y+r),mix(PANEL,a,.20),soft,1)
                c.dot(x+2,y-1,3,a)
        sy=157+142*(.5-.5*math.cos(TAU*t))
        c.line([(602,sy),(759,sy)],a,2)
        corners(c,580,128,782,329,soft)
    elif kind == "plant":
        c.line([(679,307),(679,196)],soft,3)
        c.poly([(680,248),(638,235),(612,195),(614,166),(648,178),(674,207)],dark,soft,2)
        c.poly([(680,236),(682,191),(716,158),(751,147),(750,183),(723,222)],mix(PANEL,a,.23),a,2)
        c.line([(620,179),(678,244),(738,163)],soft,2)
        for i in range(3):c.line([(696+i*14,217-i*16),(723+i*7,218-i*18)],dim,2)
        sy=155+142*pulse
        c.line([(596,sy),(768,sy)],dim,2)
        c.dot(679,307,5,a)
    elif kind == "scene":
        c.rect((583,137,777,284),dark,dim,13)
        c.dot(734,171,15,soft)
        c.poly([(588,277),(636,190),(675,247),(704,210),(774,278)],mix(PANEL,a,.28),soft,2)
        c.poly([(621,218),(636,190),(651,218),(641,215),(634,223)],a)
        active=int(t*6)%6
        for i in range(6):c.rect((587+i*32,306,610+i*32,321),a if i==active else dim,radius=5)
    elif kind == "camera":
        c.rect((579,137,783,318),dark,dim,14)
        for x,y,w,h in [(603+9*math.sin(TAU*t),184,49,94),(700,171,47,55)]:
            corners(c,x,y,x+w,y+h,a)
            c.dot(x+8,y+8,3,soft)
        sy=154+147*pulse
        c.line([(590,sy),(772,sy)],soft,1)
        c.rect((654,312,708,326),PANEL,soft,5)
    elif kind == "chart":
        pts=[(585+i*3.5,286-1.1*i-14*math.sin(i*.42)-9*math.cos(i*.87)) for i in range(54)]
        for y in [169,219,269,312]:c.line([(582,y),(780,y)],EDGE,1)
        c.line(pts,soft,3)
        k=int((.5-.5*math.cos(TAU*t))*53)
        x,y=pts[k]
        c.line([(x,155),(x,313)],dim,1)
        c.dot(x,y,11,dark);c.dot(x,y,5,a)
        c.line([(586,312),(779,312)],dim,2)
    elif kind == "car":
        c.line([(580,294),(783,294)],dim,2)
        c.poly([(597,273),(602,234),(628,228),(649,199),(711,199),
                (739,229),(760,240),(767,274)],dark,soft,3)
        c.line([(632,229),(720,229),(701,208),(654,208),(639,229)],soft,2)
        for x in [632,733]:
            c.ellipse((x-18,256,x+18,292),PANEL,a,3)
            for j in range(3):
                q=TAU*(t+j/3)
                c.line([(x,274),(x+11*math.cos(q),274+11*math.sin(q))],soft,2)
        c.poly([(679,240),(666,258),(680,258),(670,276),(695,249),(681,249)],a)
        for i in range(3):c.dot(625+i*53,321,3+2*math.sin(TAU*t-i),soft)
    elif kind == "orbit":
        c.ellipse((578,171,784,291),None,dim,2)
        c.ellipse((606,137,756,323),None,dim,1)
        c.dot(682,231,27,mix(PANEL,a,.18));c.dot(682,231,18,a)
        theta=TAU*t
        c.dot(682+102*math.cos(theta),231+59*math.sin(theta),10,WHITE)
        c.dot(682+75*math.cos(-theta+.5),231+92*math.sin(-theta+.5),5,soft)
        for x,y in [(591,144),(758,128),(783,312),(605,317)]:c.dot(x,y,2,soft)
    elif kind == "payment":
        c.rect((590,161,770,282),dark,soft,15,2)
        c.rect((591,183,769,208),dim)
        c.rect((608,225,642,249),dark,a,5,2)
        for i in range(3):c.line([(659+i*27,239),(675+i*27,239)],soft,3)
        c.ellipse((706,263,763,320),PANEL,a,2)
        c.line([(720,290),(732,302),(751,281)],a,4)
        for i in range(3):c.dot(614+i*29,312,3+2*math.sin(TAU*t-i),soft)
    elif kind == "satellite":
        oy=4*math.sin(TAU*t)
        c.rect((647,184+oy,711,246+oy),dark,a,7,2)
        c.rect((584,179+oy,631,252+oy),dark,soft,2,2)
        c.rect((727,179+oy,774,252+oy),dark,soft,2,2)
        for i in range(1,3):
            for left in [584,727]:
                c.line([(left+i*16,180+oy),(left+i*16,251+oy)],dim,1)
                c.line([(left,179+oy+i*24),(left+47,179+oy+i*24)],dim,1)
        c.line([(631,215+oy),(647,215+oy)],a,3)
        c.line([(711,215+oy),(727,215+oy)],a,3)
        c.line([(681,184+oy),(699,154+oy)],soft,3)
        c.dot(699,154+oy,4,a)
        pts=[(586+i*3.5,306-10*math.sin(i*.5-TAU*t)-12*math.exp(-((i-34)/4)**2)) for i in range(54)]
        c.line(pts,soft,2)
    elif kind == "documents":
        for j in range(3):
            x=587+j*13;y=160-j*10
            c.rect((x,y,x+77,y+108),PANEL,dim,8,2)
        for i in range(4):c.line([(627,163+i*17),(667,163+i*17)],soft,2)
        c.ellipse((691,178,742,229),dark,a,3)
        c.line([(735,222),(754,242)],a,4)
        c.rect((692,269,767,314),dark,soft,11,2)
        c.poly([(702,311),(704,325),(718,312)],dark,soft,2)
        for i in range(3):c.dot(711+i*18,289,3,a)
        u=(.5-.5*math.cos(TAU*t))
        c.dot(663+40*u,250+20*u,4,a)
    elif kind == "pipeline":
        for x,y in [(607,173),(748,230),(612,304)]:
            c.rect((x-25,y-22,x+25,y+22),dark,soft,9,2)
        path=[(635,173),(706,173),(748,201),(748,260),(711,304),(642,304)]
        c.line(path,dim,2)
        position=t*(len(path)-1)
        k=min(int(position),len(path)-2);u=position-k
        x=path[k][0]*(1-u)+path[k+1][0]*u
        y=path[k][1]*(1-u)+path[k+1][1]*u
        c.dot(x,y,5,a)
        c.line([(598,173),(615,173)],a,3)
        c.line([(605,165),(605,181)],a,3)
        c.line([(737,232),(747,240),(759,220)],a,3)
        c.line([(600,298),(619,298),(619,311),(600,311)],a,2)


def corners(c, x1,y1,x2,y2,color):
    r=12
    for x,y,dx,dy in [(x1,y1,1,1),(x2,y1,-1,1),(x1,y2,1,-1),(x2,y2,-1,-1)]:
        c.line([(x,y+dy*r),(x,y),(x+dx*r,y)],color,2)


def render(p, index):
    base = base_card(p,index)
    frames=[]
    for n in range(FRAMES):
        im=base.copy();artwork(Canvas(im),p["art"],n/FRAMES,p["accent"])
        frames.append(im.resize((W,H), Image.Resampling.LANCZOS))
    # One palette for the entire loop prevents text/colour flicker.
    sample=Image.new("RGB",(W*4,H*3))
    for i in range(12):sample.paste(frames[i*4],((i%4)*W,(i//4)*H))
    palette=sample.quantize(colors=128,method=Image.Quantize.MEDIANCUT)
    paletted=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
    gif=OUT/f"{p['slug']}.gif"
    paletted[0].save(gif,save_all=True,append_images=paletted[1:],duration=FRAME_MS,
                    loop=0,optimize=True,disposal=1)
    frames[0].save(OUT/f"{p['slug']}.png",optimize=True)
    with Image.open(gif) as encoded:
        p["encoded_frames"] = encoded.n_frames
        p["duration_ms"] = sum(encoded.seek(n) or encoded.info["duration"]
                               for n in range(encoded.n_frames))
    assert p["duration_ms"] == FRAMES*FRAME_MS
    p["gif_bytes"]=gif.stat().st_size
    p["gif_sha256"]=hashlib.sha256(gif.read_bytes()).hexdigest()
    print(f"{p['slug']}: {gif.stat().st_size//1024} KiB",flush=True)


def gallery(projects):
    lines=['<p align="center">']
    for p in projects:
        url="https://github.com/VenuBandi/"+p["repo"] if p["repo"] else "#currently-building"
        title=" ".join(p["title"])
        alt=title+" — "+" ".join(p["description"])
        slug=p["slug"]
        lines.extend([
            f'  <a href="{url}">',
            '    <picture>',
            f'      <source media="(prefers-reduced-motion: reduce)" srcset="./assets/projects/{slug}.png">',
            f'      <img src="./assets/projects/{slug}.gif" width="400" alt="{alt}">',
            '    </picture>',
            '  </a>',
        ])
    lines.append('</p>')
    return "\n".join(lines)


def update_readme():
    old=(ROOT/"README.md").read_text()
    start=old.index("## Featured Projects")
    end=old.index("\n---\n",start)
    section="""## Featured Projects

AI systems, applied research, and data engineering. Each card opens the project repository; FlightOps links to its overview because its source is private. The animations are project illustrations.

[LLM applications](https://venubandi.github.io/llm-response-similarity/tools/applications_dashboard.html) · [Diagnostic lab](https://venubandi.github.io/llm-response-similarity/tools/llm_diagnostic_lab.html) · [National health map](https://venubandi.github.io/cdc-chronic-health-risk/interactive_map/) · [Maryland map](https://venubandi.github.io/md-chronic-health-risk/map/)

"""
    section+=gallery([p for p in PROJECTS if p["group"]=="featured"])
    section+="\n\n### Computer Vision & Edge AI\n\n"
    section+=gallery([p for p in PROJECTS if p["group"]=="vision"])
    section+="\n\n### Data Science & ML Pipelines\n\n"
    section+=gallery([p for p in PROJECTS if p["group"]=="data"])
    section+="""

<details>
<summary>Earlier gesture research and project lineage</summary>

- [Real-Time Gesture Recognition V1](https://github.com/VenuBandi/real-time-gesture-recognition-system): the original hand-keypoint LSTM prototype.
- [Silent Signal — original college version](https://github.com/VenuBandi/silent-signal-gesture-recognition): archived predecessor of the maintained Silent Signal project above.

</details>

<sub>Cards have still-image alternatives for reduced-motion preferences. [Illustration sources and regeneration](assets/projects/README.md).</sub>
"""
    updated=old[:start]+section+old[end:]
    # Correct the old delay-vs-recovery headline and make the private link explicit.
    if "[![Typing SVG]" in updated:
        first_start=updated.index("[![Typing SVG]")
        first_end=updated.index("\n",first_start)
        updated=updated[:first_start]+"**Applied AI · Multi-agent systems · Machine learning research**"+updated[first_end:]
    updated=updated.replace("MS Data Science · UMBC", "MPS Data Science · UMBC")
    updated=updated.replace("### ✈️ [FlightOps AI](https://github.com/VenuBandi/flightops-ai)",
                            "### FlightOps AI · Private development")
    updated=updated.replace("https://venubandi.github.io/cdc-chronic-health-risk/)",
                            "https://venubandi.github.io/cdc-chronic-health-risk/interactive_map/)")
    (ROOT/"README.md").write_text(updated)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    for i,p in enumerate(PROJECTS,1):render(p,i)
    (OUT/"manifest.json").write_text(json.dumps({"width":W,"height":H,
        "frames":FRAMES,"duration_ms":FRAMES*FRAME_MS,"illustrations":PROJECTS},indent=2)+"\n")
    update_readme()
    print(f"Total GIF payload: {sum(p['gif_bytes'] for p in PROJECTS)/1024/1024:.2f} MiB")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonts",type=Path)
    FONT_DIR=parser.parse_args().fonts
    main()
