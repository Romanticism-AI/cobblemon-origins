"""Legacy visual references only. Verify actual exported IDs and before pixels."""
from argparse import ArgumentParser
from hashlib import file_digest,sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from PIL import Image,ImageDraw,ImageFont
from issued_material_sprite_batch import audit,png

ARCHIVE="052e38f4d8f70d00c3bd741a66bd48443c0a01f5656cd6820d3b7fe21a5e4c89"
NS="origins_archived_final_ranked_review"
IDENTITIES={
 111:('Cresta de Machop', 'Machop', 'drop', 'plate', '-'),
 112:('Fibra estriada de Machoke', 'Machoke', 'drop', 'fur', '-'),
 113:('Cresta de Machamp', 'Machamp', 'drop', 'plate', '-'),
 141:('Static Tail', 'Pikachu', 'drop', 'tail', 'Electric_Rat_Tail'),
 142:('Capacitor Tail', 'Raichu', 'drop', 'tail', 'Electric_Rat_Tail'),
 321:('Polar Down', 'Piplup', 'drop', 'feather', '-'),
 322:('Admiral Plume', 'Prinplup', 'drop', 'feather', '-'),
 323:('Trident Vane', 'Empoleon', 'drop', 'feather', '-'),
 351:('Garra curva', 'Sneasel', 'drop', 'claw', '-'),
 352:('Pluma de la corona de Weavile', 'Weavile', 'drop', 'feather', '-'),
 601:('Kindle Down', 'Fletchling', 'drop', 'feather', '-'),
 602:('Flare Vane', 'Fletchinder', 'drop', 'feather', '-'),
 603:('Sun Pinion', 'Talonflame', 'drop', 'feather', '-'),
 611:('Forked Quill', 'Taillow', 'drop', 'feather', '-'),
 612:('Horizon Feather', 'Swellow', 'drop', 'feather', '-'),
}
ENGLISH={
 111:'Machop Crest',
 112:'Machoke Striated Fiber',
 113:'Machamp Crest',
 141:'Static Tail',
 142:'Capacitor Tail',
 321:'Polar Down',
 322:'Admiral Plume',
 323:'Trident Vane',
 351:'Sneasel Curved Claw',
 352:'Weavile Crown Feather',
 601:'Kindle Down',
 602:'Flare Vane',
 603:'Sun Pinion',
 611:'Forked Quill',
 612:'Horizon Feather',
}
GROUPS={"Combat-Static":(111,112,113,141,142), "Polar":(321,322,323,351,352),
        "Ember-Horizon":(601,602,603,611,612)}
# Independent hand-authored operations for the 16px and 32px grids.
DATA={
 111:(('#38363c', '#635a62', '#8e8285', '#b4a39c', '#d5c0ae'), 'P0:2,11 4,8 5,5 7,6 9,3 11,5 13,3 14,6 12,10 9,12 5,14;P1:3,11 5,8 6,6 8,7 9,4 11,6 13,4 13,6 11,10 8,11 5,13;P2:5,10 7,8 9,7 10,6 11,7 13,5 12,7 10,9 7,11;L3:5,11 8,9 10,8 12,6;L4:7,10 9,8;L1:7,7 8,8 7,10;L3:10,7 11,8', 'P0:3,24 6,19 9,13 11,9 14,12 19,6 22,10 26,5 29,8 30,12 26,18 22,22 15,26 10,29 5,28;P1:5,24 8,20 11,14 12,12 15,14 19,8 22,12 26,8 28,10 28,12 24,17 21,21 15,24 10,27 6,26;P2:8,23 12,19 15,17 19,12 21,14 24,12 27,10 26,13 22,17 18,20 13,23 9,25;L3:9,24 13,22 17,19 21,17 25,13;L4:13,22 16,20 19,18;L1:14,13 15,16 14,20;L1:21,13 21,16 18,19;L3:11,21 14,19 17,18'),
 112:(('#503c3f', '#7b5658', '#a47673', '#c99b8c', '#e1bdab'), 'P0:1,11 5,7 8,6 10,4 13,3 14,6 11,9 10,11 6,12 3,14;P1:2,11 5,8 8,7 11,5 13,4 13,6 10,9 9,10 6,11 3,13;P2:4,11 6,8 9,7 12,5 13,5 11,7 9,9 6,10;L3:3,12 7,9 10,8 12,6;L4:6,10 8,8 10,7;L1:6,11 10,9;L3:6,9 9,8 12,6', 'P0:2,23 7,16 13,13 18,12 23,7 28,6 30,10 28,14 24,17 21,23 16,24 10,26 5,29;P1:4,23 8,18 14,15 19,14 24,9 27,8 28,10 26,14 22,16 19,22 15,22 9,25 5,27;P2:6,23 10,19 16,17 20,15 25,10 27,10 25,13 21,16 18,20 13,21 9,24;L3:5,25 10,22 15,20 20,17 25,12;L4:10,21 14,19 18,17 23,13;L1:10,23 14,21 19,19 24,15;L3:8,22 13,19 18,17 23,13;L1:14,23 17,22 20,20'),
 113:(('#3e3439', '#65575d', '#917f7c', '#b39b8f', '#d5bba6'), 'P0:1,11 4,8 5,4 7,5 9,2 11,4 13,3 14,6 13,9 11,11 9,14 6,13 3,14;P1:2,11 5,9 6,5 7,6 9,4 11,5 13,4 13,6 12,9 10,11 9,13 6,12 3,13;P2:4,11 7,8 8,6 9,5 11,7 13,5 12,7 10,9 8,11 6,11;L3:4,12 7,11 10,9 12,7;L4:8,10 9,9;L1:7,8 8,10 7,12;L1:10,7 10,9;D3:11,8', 'P0:2,23 7,17 9,9 12,7 15,10 19,3 22,5 24,9 28,6 30,11 28,17 25,21 21,24 18,29 12,28 9,26 5,29;P1:4,23 9,18 11,10 12,9 15,12 19,6 21,7 23,11 28,8 28,12 26,17 24,19 20,23 17,27 13,26 9,24 6,27;P2:7,23 11,20 13,14 16,15 19,9 21,11 23,14 26,11 27,12 24,16 20,20 17,24 13,24 9,23;L3:8,24 13,23 17,21 21,18 25,14;L4:14,23 17,22 20,19;L1:14,15 15,18 14,22;L1:20,12 21,15 20,18;L2:10,24 15,23 18,20'),
 141:(('#524330', '#91713f', '#bd9852', '#e5bb5e', '#ffe28a'), 'P0:1,13 4,9 7,10 7,7 9,6 7,3 10,1 14,4 13,7 11,8 11,11 8,12 7,14 4,13 2,14;P1:2,13 4,10 8,11 8,8 10,7 8,3 10,2 13,4 12,7 10,8 10,11 8,11 7,13 4,12;P2:5,11 8,12 9,9 11,7 10,4 10,3 12,4 12,6 10,8 10,10 8,12;L3:8,10 10,8 11,6 10,3;L4:11,4 12,4;L4:8,10 10,8 11,6;D4:11,4', 'P0:2,27 7,20 13,22 14,15 19,13 15,7 20,3 24,2 30,7 28,13 24,16 24,22 18,24 15,29 9,28 6,29;P1:4,27 8,22 14,24 16,16 21,14 17,7 21,5 24,4 28,8 26,12 22,15 22,21 17,22 14,27 9,26 6,27;P2:8,24 14,26 18,20 18,17 23,15 22,11 19,7 24,5 27,8 25,12 21,15 21,20 17,22 14,26;L3:15,24 18,20 19,17 24,14 23,11 20,7;L4:23,7 25,7 26,8;L4:16,22 18,21 20,17 24,14 25,12;D4:24,8 26,8'),
 142:(('#5b412c', '#a36a3e', '#cd9953', '#e5bc69', '#f7d992'), 'P0:1,9 4,7 7,8 10,6 9,3 11,1 14,2 13,5 14,7 11,10 8,10 7,13 5,14 3,12 1,13;P1:2,9 4,8 7,9 11,7 10,3 11,2 13,3 12,5 13,7 11,9 8,9 6,13 5,13 3,11 2,12;P2:3,10 5,9 8,10 11,8 11,6 11,3 12,3 12,5 12,7 10,9 8,9 6,12;L3:5,11 7,11 9,9 12,7;L4:11,4 12,3;L1:3,9 5,8;D4:6,11 11,3', 'P0:2,19 7,14 12,15 16,18 22,13 21,9 19,6 23,2 28,3 30,6 27,11 30,15 26,20 21,22 16,22 13,27 10,30 6,28 5,24 2,25;P1:4,19 8,16 12,17 16,20 24,14 23,8 21,6 24,4 28,5 28,7 25,11 28,15 25,18 20,20 15,20 12,26 9,28 7,27 6,22 4,23;P2:6,19 9,17 13,19 16,22 23,18 25,15 25,11 24,8 23,6 25,5 27,6 25,10 26,14 24,17 20,19 15,22 12,25 9,27;L3:8,20 12,20 16,22 20,20 25,16;L4:24,7 25,6 26,6;L1:4,20 8,18 12,19 15,21;L4:8,23 9,24 11,23;L3:21,17 24,15 25,11;D4:25,7'),
 321:(('#3a4659', '#5d7792', '#88a7bc', '#b2c8d1', '#e1e8e2'), 'P0:1,11 3,8 6,7 7,4 10,2 13,3 14,6 12,9 10,12 7,14 5,13 3,14;P1:2,11 4,9 7,8 8,5 10,3 13,4 13,6 11,9 9,11 7,13 5,12 3,13;P2:4,11 7,9 9,6 11,4 13,4 12,6 10,9 8,11 6,11;L3:5,11 8,9 10,6 12,5;L4:8,9 10,7;L1:6,10 7,11;L3:8,9 10,8;D4:11,5', 'P0:2,23 6,17 11,15 15,9 19,5 24,3 29,5 30,9 28,14 25,18 22,23 16,28 13,29 9,26 5,29 3,27;P1:4,23 8,18 13,16 17,10 20,7 24,5 28,6 28,9 26,14 23,18 20,22 16,26 13,27 9,24 5,27;P2:7,23 12,19 16,14 20,9 24,7 27,7 27,10 24,14 21,18 16,22 12,24 10,22;L3:8,23 14,20 19,16 23,12 26,8;L4:15,20 18,17 21,15;L1:10,22 12,23 12,25;L3:14,20 16,20 19,18;L1:16,17 16,19;D4:22,10 24,8'),
 322:(('#343d57', '#535f80', '#7e90ab', '#a7aebe', '#e4d9b4'), 'P0:1,13 4,9 6,6 8,6 11,2 14,2 14,5 12,8 10,11 6,13 3,14;P1:3,12 5,9 7,7 9,7 11,3 13,3 13,5 11,8 9,10 6,12;P2:5,11 8,8 10,7 12,4 13,3 12,6 10,9 7,11;L3:5,12 8,10 11,7 12,5;L4:10,8 11,6;L1:7,8 8,9;L3:9,8 11,8', 'P0:2,27 7,21 11,15 15,14 18,11 21,5 25,3 30,3 30,7 28,13 24,18 19,23 12,27 6,30;P1:4,27 9,21 12,17 16,16 20,12 23,6 26,5 28,5 28,8 26,13 23,17 18,21 11,25 6,28;P2:8,25 13,20 17,17 21,14 24,8 27,6 27,8 25,13 21,17 16,21 11,24;L3:9,25 14,22 19,18 23,13 26,9;L4:20,17 23,13 25,9;L1:12,18 14,20;L1:17,15 18,17;L3:20,16 22,16 24,13;D4:25,8'),
 323:(('#343d4d', '#5e7080', '#96a4ad', '#b0bcc0', '#ebdec5'), 'P0:2,12 4,8 6,8 7,4 9,2 10,5 13,2 14,5 13,8 10,10 8,13 5,14;P1:3,12 5,9 7,9 8,5 9,4 10,6 13,4 13,6 12,8 9,10 7,13 5,13;P2:5,11 8,9 9,6 10,7 12,5 12,7 10,9 8,11 7,12;L3:5,12 8,10 11,8 13,5;L4:9,9 11,7;P0:3,9 2,5 4,5 5,8;P0:8,6 8,3 9,1 10,4;L4:5,12 8,10 10,7;D4:9,4', 'P0:3,25 7,20 12,17 13,11 16,7 18,4 21,8 23,6 27,2 29,5 30,10 28,15 25,18 20,21 16,25 9,29 5,29;P1:5,25 8,21 13,19 15,12 17,9 18,7 20,11 23,8 27,5 28,7 28,10 26,15 23,17 18,20 15,24 9,27 6,27;P2:7,25 11,22 15,19 17,13 19,11 21,13 25,9 27,7 27,10 24,15 20,17 16,21 12,24;L3:8,25 13,23 17,19 22,16 26,11;L4:15,21 18,18 21,16;P0:7,21 4,12 4,9 8,10 11,17;P0:14,16 14,8 17,3 19,2 20,8 18,12;P2:6,12 7,12 9,17 8,19;P2:16,10 17,6 18,5 18,9;L4:8,25 12,22 16,18 21,15 25,10;D4:17,9 8,16'),
 351:(('#443946', '#716178', '#99899e', '#c1afb7', '#edd0cd'), 'P0:2,4 6,2 10,3 13,5 14,9 11,13 8,14 9,10 8,8 5,8 3,7;P1:3,4 6,3 10,4 12,5 13,9 11,12 9,13 10,10 9,7 5,7 4,6;P2:5,4 8,4 11,5 12,7 12,9 10,12 11,9 10,7 8,6 5,6;L3:5,5 8,5 11,6 12,8;L4:8,5 10,6;L1:5,5 6,7;D3:7,5 11,7', 'P0:4,7 9,4 16,4 23,6 28,10 30,17 28,22 24,26 18,29 16,28 18,24 20,20 20,16 16,14 10,15 6,13 4,10;P1:6,7 10,6 16,6 22,8 26,11 28,17 26,21 23,24 19,27 20,24 22,20 22,16 19,13 15,12 10,13 8,12 6,10;P2:8,8 12,7 16,7 21,9 25,12 26,16 25,20 22,23 23,20 24,16 21,13 17,11 12,11 9,11;L3:10,9 15,9 19,10 24,13 25,16;L4:16,9 20,10 22,11;L1:10,8 11,11 12,13;L3:12,9 16,9 20,10;D4:19,11 22,12'),
 352:(('#463345', '#76596c', '#a37989', '#cca0aa', '#edc9c4'), 'P0:2,12 4,8 7,7 8,4 11,2 13,3 14,6 12,8 11,11 8,10 6,12 5,14;P1:3,12 5,9 8,8 9,5 11,3 13,4 13,6 11,8 10,10 8,9 6,11 5,13;P2:5,11 8,9 10,6 12,4 13,4 12,6 10,8 8,9;L3:5,11 8,9 10,7 12,5;L4:9,8 10,7;L1:8,8 10,8 11,7;L3:9,7 11,6', 'P0:3,25 7,19 12,15 15,14 17,9 21,5 26,3 29,5 30,10 27,15 23,17 22,22 17,21 13,22 10,26 7,29 4,28;P1:5,25 9,20 13,17 17,16 19,10 22,7 26,5 28,7 28,10 25,14 21,16 21,20 17,19 12,21 9,25 7,27 5,27;P2:7,25 10,21 15,18 18,17 21,10 24,8 27,7 27,10 24,13 21,15 19,18 16,18 11,22;L3:8,24 12,21 17,18 21,15 24,11 26,8;L4:19,17 22,14 24,12;L1:13,16 16,17 19,17;L3:16,16 20,14 24,13;L4:20,12 22,10 25,8'),
 601:(('#56392f', '#986042', '#c08652', '#e5aa64', '#fad095'), 'P0:1,10 4,7 6,7 7,4 10,3 13,4 14,7 12,11 9,13 6,14 4,12 2,13;P1:2,10 5,8 7,8 8,5 10,4 13,5 13,7 11,11 9,12 6,13 4,11 2,12;P2:4,10 7,9 9,6 11,5 13,5 12,8 10,10 8,11 6,12;L3:4,11 7,10 10,8 12,6;L4:8,10 10,8;L1:6,10 5,11;D3:8,11 9,10', 'P0:2,22 7,16 12,15 15,9 19,6 23,6 28,8 30,13 29,18 25,23 20,26 14,29 9,27 7,25 4,28 2,26;P1:4,22 8,18 13,17 17,10 20,8 23,8 27,10 28,13 27,17 23,22 19,24 14,27 10,25 7,23 4,26;P2:7,22 11,19 16,17 18,12 21,10 25,10 27,11 27,13 24,17 20,20 16,23 11,25 10,23;L3:8,23 13,21 17,19 21,15 25,12;L4:14,21 17,19 21,16;L1:11,20 13,21 13,23;L1:17,16 19,18 20,19;L3:18,21 21,19 24,16;D4:23,12 25,11'),
 602:(('#523632', '#8d4f43', '#bd7955', '#dda060', '#f2c482'), 'P0:2,13 4,8 6,6 6,4 10,3 12,1 14,4 13,7 12,9 9,10 7,13 4,14;P1:3,13 5,9 7,7 7,5 10,4 12,3 13,4 12,7 11,8 8,10 6,13;P2:5,11 7,8 8,6 10,6 12,4 12,6 10,8 8,9 7,11;L3:5,12 8,9 10,7 12,5;L4:9,8 11,6;L1:7,7 8,8;L3:9,8 11,7', 'P0:3,27 7,20 11,16 11,11 16,9 20,8 25,3 28,2 30,7 29,12 26,17 24,20 18,22 14,26 8,29 5,30;P1:5,27 9,21 13,17 13,12 17,11 21,10 26,5 28,5 28,8 27,12 24,17 22,18 17,20 13,24 8,27 6,28;P2:8,26 12,22 15,18 15,14 18,13 22,13 25,9 27,6 27,8 25,13 22,17 18,18 15,22 11,24;L3:8,27 13,24 17,20 21,18 25,13 27,9;L4:17,20 21,17 24,14;L1:14,16 16,17 17,18;L1:18,14 20,16;L3:20,17 23,16 25,13;D4:25,10'),
 603:(('#51352a', '#904a35', '#c77846', '#e7a454', '#f9d278'), 'P0:1,12 4,8 7,6 9,3 12,1 14,2 14,5 12,9 10,11 5,14 2,14;P1:2,12 5,9 8,7 10,4 12,2 13,3 13,5 11,8 9,10 5,13 3,13;P2:4,11 7,8 10,6 12,3 13,3 12,6 10,8 7,10 6,12;L3:4,12 7,10 10,8 12,5;L4:9,8 11,6;L3:7,9 8,7;L1:9,9 11,8;D4:11,6', 'P0:2,25 6,20 11,16 15,12 19,7 24,4 28,2 30,4 30,9 28,14 25,19 20,24 15,26 8,29 4,29;P1:4,25 8,21 13,17 17,13 21,8 25,6 28,5 28,9 26,14 23,18 19,22 14,24 8,27 5,27;P2:7,25 12,21 17,17 20,13 24,8 27,6 27,9 25,13 22,17 18,20 14,22 9,25;L3:8,25 13,23 18,20 22,16 25,12 27,8;L4:17,20 21,17 24,13;L3:13,21 15,18 15,16;L3:18,17 21,15 22,13;L1:14,23 18,22 21,20;L4:21,14 24,11 26,8'),
 611:(('#3f3e4e', '#626779', '#8d95a3', '#b6b8bb', '#dbd5bf'), 'P0:2,13 5,9 6,6 9,3 10,1 11,3 14,2 13,6 11,8 9,9 8,12 5,14;P1:3,13 6,9 7,6 9,4 10,3 11,5 13,4 12,6 10,8 8,9 7,12 5,13;P2:5,12 7,9 8,6 10,5 11,6 12,5 11,7 9,8 7,11;L3:5,12 8,9 10,7 12,5;L4:8,9 10,8;L1:9,6 9,8;D4:11,6', 'P0:3,27 7,21 11,18 12,12 17,8 21,2 23,4 24,7 29,4 30,7 28,13 25,17 20,19 17,24 12,27 6,30;P1:5,27 9,22 13,19 14,13 18,10 21,5 22,6 23,9 28,6 28,8 26,13 23,16 18,18 16,23 11,25 6,28;P2:8,26 12,22 15,18 16,14 19,11 21,8 22,11 26,9 27,8 25,12 22,15 17,17 15,21 11,24;L3:9,26 13,23 17,19 22,15 26,10;L4:16,20 20,16 23,14;L1:17,12 17,14 19,15;L3:18,17 22,15 24,13;D4:23,12'),
 612:(('#373d52', '#565d7c', '#8088a2', '#a9aabb', '#d9cdb1'), 'P0:1,12 4,9 7,7 9,4 12,2 14,3 14,6 12,9 9,11 6,12 4,14 2,14;P1:2,12 5,10 8,8 10,5 12,3 13,4 13,6 11,9 8,10 5,12 4,13 3,13;P2:4,12 7,9 9,8 11,5 13,4 13,5 11,8 8,10 6,11;L3:5,12 8,10 10,8 12,5;L4:9,9 11,7;L1:6,10 7,11;L3:8,10 10,9', 'P0:2,25 7,20 13,18 17,13 21,8 25,5 29,5 30,8 29,12 26,17 21,21 15,24 10,26 6,29 3,30;P1:4,25 8,22 14,20 19,14 23,9 26,7 28,7 28,9 27,12 24,17 20,19 14,22 9,25 5,28 4,28;P2:7,25 11,22 16,20 20,16 24,11 27,8 27,10 25,14 22,17 18,20 13,22 9,25;L3:8,25 12,23 17,21 21,18 25,14 27,10;L4:17,21 20,19 23,16;L1:12,20 13,22 15,22;L1:16,17 18,18 20,18;L3:19,20 22,18 26,14;D4:25,11'),
}

def draw(slot,n):
    pal,*grid=DATA[slot]
    dimg=Image.new("RGBA",(n,n));d=ImageDraw.Draw(dimg)
    for op in grid[{16:0,32:1}[n]].split(";"):
        mode,points=op.split(":")
        {"P":d.polygon,"L":d.line,"D":d.point}[mode[0]](
            [tuple(map(int,c.split(","))) for c in points.split()],fill=pal[int(mode[1])])
    audit(dimg);return dimg

def historic(pack,catalog):
    with pack.open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=ARCHIVE:raise ValueError("wrong retained ORIGINS-Models archive")
    data=catalog.read_bytes()
    if sha256(data).hexdigest()!="9f4efb71eee187c6d3c4e51e256f48434ee4fd1cdc73fac57f07f704cea19d4e":raise ValueError("wrong retained legacy catalogue")
    rows=json.loads(data)["items"]
    visuals={}
    with ZipFile(pack) as z:
        dispatch=json.loads(z.read("assets/minecraft/models/item/echo_shard.json"))["overrides"]
        for slot,(name,species,kind,shape,ref) in IDENTITIES.items():
            row=rows[str(slot)]
            claim=tuple(row.get(k) for k in ("name","species","kind","shape","ref","vanilla","cmd"))
            if claim!=(name,species,kind,shape,ref,"echo_shard",430000+slot):raise ValueError("wrong historical identity")
            model=f"origins_rpg:item/sprite/{slot}"
            exact=[r for r in dispatch if r["predicate"].get("custom_model_data")==430000+slot]
            if exact!=[{"model":model,"predicate":{"custom_model_data":430000+slot}}]:raise ValueError("wrong historical carrier route")
            if json.loads(z.read(f"assets/origins_rpg/models/item/sprite/{slot}.json"))["textures"]["layer0"]!=model:
                raise ValueError("wrong legacy sprite reference")
            member=f"assets/origins_rpg/textures/item/sprite/{slot}.png"
            raw=z.read(member)
            with Image.open(BytesIO(raw)) as im:visuals[slot]=(im.convert("RGBA"),member,sha256(raw).hexdigest())
    return visuals

def sheet(prior,after,group):
    im=Image.new("RGB",(925,58+230*((len(after)+4)//5)+8),"#17212e");d=ImageDraw.Draw(im)
    f=ImageFont.load_default(size=12);h=ImageFont.load_default(size=16)
    d.text((15,12),f"ORIGINS | {group}: matched archived before/after",font=h,fill="#edf3fb")
    d.text((15,36),"Exact original pixels, nearest sampled at 16/32 | Separate native redraws at 1x",font=f,fill="#b7c9d9")
    for idx,(slot,pair) in enumerate(after.items()):
        x=12+181*(idx%5);y0=58+230*(idx//5)
        d.rounded_rectangle((x,y0,x+172,y0+214),radius=6,fill="#293749",outline="#4a5d73")
        d.text((x+8,y0+9),ENGLISH[slot],font=f,fill="#edf3fb")
        d.text((x+8,y0+26),str(430000+slot),font=f,fill="#b7c9d9")
        for j,(bg,color) in enumerate((("#162236","#e2edf5"),("#e2ddd0","#294151"))):
            y=y0+44+80*j
            d.rectangle((x+7,y,x+165,y+74),fill=bg)
            d.text((x+14,y+5),"Before",font=f,fill=color);d.text((x+94,y+5),"After",font=f,fill=color)
            for n,px,old in ((16,14,True),(32,42,True),(16,94,False),(32,120,False)):
                pic=prior[slot][0].resize((n,n),Image.Resampling.NEAREST) if old else pair[(n-16)//16]
                im.paste(pic,(x+px,y+37-n//2),pic)
                d.text((x+px+2,y+57),str(n),font=f,fill=color)
    return im

def export(archive,catalog,out):
    before=historic(archive,catalog)
    art={key:tuple(draw(key,n) for n in (16,32)) for key in IDENTITIES}
    out.mkdir(parents=True,exist_ok=False)
    files={}; manifest={}
    for code,(a,b) in art.items():
        model=f"assets/{NS}/models/item/{code}.json"
        lo=f"assets/{NS}/textures/item/{code}.png";hi=f"editable/{code}_32.png"
        files[model]=json.dumps({"parent":"minecraft:item/generated","textures":{"layer0":f"{NS}:item/{code}"}},separators=(",",":")).encode()
        files[lo],files[hi]=png(a),png(b)
        name,species,kind,shape,ref=IDENTITIES[code]
        manifest[code]={"name":name,"english_review_label":ENGLISH[code],"species":species,"kind":kind,"shape":shape,"carrier":"echo_shard",
                        "cmd":430000+code,"historical_reference_label":ref,"prior_texture":before[code][1],
                        "prior_png_sha256":before[code][2],"review_model":model,"native16":lo,"editable32":hi}
    files["Identity.json"]=json.dumps({"scope":"historical-only","archive_sha256":ARCHIVE,"items":manifest,
        "changes_active_pack":False,"mounted":False,"current_issuance_attested":False,
        "external_stock_import_in_new_drawings":False},indent=2,sort_keys=True).encode()+b"\n"
    with ZipFile(out/"ORIGINS-Archived-Final-Ranked-Drops-Editable.zip","x") as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    for group, slots in GROUPS.items():
        (out/f"Archived-{group}-Before-After.png").write_bytes(
            png(sheet(before,{slot:art[slot] for slot in slots},group)))
    (out/"Identity.json").write_bytes(files["Identity.json"])

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for k in ("archive","catalog","out"):p.add_argument(k,type=Path)
    a=p.parse_args();export(a.archive,a.catalog,a.out)
