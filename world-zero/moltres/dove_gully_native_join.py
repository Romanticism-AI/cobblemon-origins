"""Compose the reviewed Dove Gully bank onto the exact private Anvil host, offline only."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import zlib

WORLD = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WORLD / name) for name in ('','platform','continental','qa')]
from dove_gully_west_bank import CENTER, ROUTE_SHA, STOPS, RAY_LABELS, eye_review, tops
from galespine_lee_spall import chunk_key, payload, records
from offline_anvil import SECTOR, chunk_nbt, parse_chunk, zip_item
from sparse_world import DRY
from verify_anvil_with_minecraft import audit

HOST = 'd1b8125b8a57f1b2d05df991dc1f4d18bfbb264d9e72558db7e6febbd747451b'
ALTERNATE_HOST = '7995eb602a155b7ecf3bdf5ece4511f9e153eae31f8728e1dd72bafd1c2b471f'
JOB = 'b7d04dcdb9a8c08dbaeabe679c89d93ce83545fa63cfecef5a98918840b72b2a'
ROOT_NAME = 'ORIGINS-Private-Rehearsal/'
REGION = 'region/r.-4.1.mca'
ADJACENT = 'region/r.-3.1.mca'
PATCH_OWNER = (-4, 1)
WINDOW = (-1750, -1390, 680, 1010)
DIRECTIONS = ((-1, 0),(1, 0),(0,-1),(0,1))


def need(condition, error):
    if not condition:
        raise ValueError(error)


def digest(raw):
    return sha256(raw).hexdigest()


def pin(path, expected):
    data = path.read_bytes()
    need(digest(data) == expected, f'unreviewed Dove Gully input: {path.name}')
    return data


def native_packet(raw):
    compressed = zlib.compress(raw, 9)
    packet = (len(compressed)+1).to_bytes(4,'big') + b'\x02' + compressed
    return packet + bytes((-len(packet)) % SECTOR)


def compose_packets(old_region, packets):
    header = bytearray(SECTOR)
    sector = 2
    stream = []
    for index, packet in sorted(packets.items()):
        need(0 <= index < 1024 and len(packet) % SECTOR == 0, 'invalid region packet')
        count = len(packet) // SECTOR
        need(1 <= count <= 64 and sector <= 0xffffff, 'invalid chunk sector allocation')
        header[index*4:index*4+4] = sector.to_bytes(3,'big') + bytes([count])
        stream.append(packet)
        sector += count
    return bytes(header) + old_region[SECTOR:SECTOR*2] + b''.join(stream)


def window_block_model(parts):
    scene = {}
    minx,maxx,minz,maxz = WINDOW
    for (rx,rz), packets in parts.items():
        for index,packet in packets.items():
            cx,cz = rx*32 + index%32, rz*32 + index//32
            if not minx//16 <= cx <= maxx//16 or not minz//16 <= cz <= maxz//16:
                continue
            for (x,y,z),v in parse_chunk(payload(packet),cx,cz).items():
                scene[16*cx+x,y,16*cz+z] = v.removeprefix('minecraft:')
    return scene


def stance_graph(blocks):
    """Stand heights derived from decoded blocks with legal dry headroom."""
    stance = defaultdict(set)
    for (x,y,z), material in blocks.items():
        if material in DRY and all((x,y+h,z) not in blocks for h in (1,2)):
            stance[x,z].add(y+1)
    return stance


def walk(blocks, stance, start, exclude=frozenset()):
    need(start[1] in stance.get(start[::2],()), 'non-standable native route witness')
    prev = {start:None}
    d = {start:0}
    todo = deque([start])
    while todo:
        x,y,z = p = todo.popleft()
        for dx,dz in DIRECTIONS:
            a,b = x+dx,z+dz
            for h in (y,y-1,y+1):
                q = (a,h,b)
                if (q in prev or q in exclude or h not in stance.get((a,b),())
                        or (h>y and (x,y+2,z) in blocks)
                        or (h<y and (a,h+2,b) in blocks)):
                    continue
                prev[q] = p
                d[q] = d[p]+1
                todo.append(q)
    return prev,d


def reconstruct(prev, stop):
    route=[]
    while stop is not None:
        route.append(stop)
        stop = prev[stop]
    return route[::-1]


def two_retreats(blocks, stance, south, north, patch_columns):
    # Candidate landing in the broad talus, not the skyline or artificial edge.
    _, days = walk(blocks, stance, south)
    _, nights = walk(blocks, stance, north)
    options=[]
    for (x,z), ys in stance.items():
        if not (-1630 <= x <= -1590 and 802 <= z <= 883):
            continue
        footprint = [(x+dx,z+dz) for dx in (-1,0,1) for dz in (-1,0,1)]
        if not all(p in patch_columns for p in footprint):
            continue
        for y in sorted(ys):
            site = x,y,z
            if not 96 <= y <= 114 or site not in days or site not in nights:
                continue
            if not all(y in stance.get(p,()) and (p[0],y+2,p[1]) not in blocks for p in footprint):
                continue
            options.append((max(days[site],nights[site]),abs(y-106),site))
    for _,_,site in sorted(options):
        # Each direction independently retreats while every non-landing step
        # in the other direction is blocked. Both paths must also be reciprocal.
        start, _ = walk(blocks,stance,site)
        first = reconstruct(start,north)
        exc=set(first[1:])
        alt, alt_d = walk(blocks,stance,site,exc)
        if south not in alt_d:
            continue
        second = reconstruct(alt,south)
        for a,b in ((first, second),(second,first)):
            _, reverse = walk(blocks,stance,a[-1],set(b[1:]))
            need(reverse.get(site) == len(a)-1, 'independent way back to bank landing is not reciprocal')
        return site, first, second
    raise ValueError('no stable authored bank landing with two independent retreat routes')


def plan(host, bank, route, *, expected_host=HOST):
    need(expected_host in (HOST, ALTERNATE_HOST), "unknown exact host scope")
    pin(host, expected_host)
    job = json.loads(pin(bank, JOB))
    skeleton = list(map(tuple,json.loads(pin(route, ROUTE_SHA))['main_route']))
    idx = skeleton.index(CENTER)
    target_cells = {}
    for ch in job['chunks']:
        cx,cz=ch['cx'],ch['cz']
        need(ch['realm']=='moltres' and (cx//32,cz//32)==PATCH_OWNER, 'bank escaped Moltres region')
        cells={}
        for x,z,low,high,material in ch['columns']:
            need(material in DRY, 'bank contains non-dry block')
            for y in range(low,high+1):
                cells[x,y,z] = 'minecraft:'+material
        index = chunk_key(cx,cz)
        need(index not in target_cells and bool(cells), 'bank chunk is duplicated or empty')
        target_cells[index] = cells
    with ZipFile(host) as package:
        baseline = package.read(ROOT_NAME+REGION)
        neighbor = package.read(ROOT_NAME+ADJACENT)
        pins = {entry:digest(package.read(ROOT_NAME+entry)) for entry in
                sorted(name.removeprefix(ROOT_NAME) for name in package.namelist()
                       if name.startswith(ROOT_NAME+'region/') and name.endswith('.mca'))}
    old = records(baseline)
    near = records(neighbor)
    revised = dict(old)
    region_counts = {}
    for index,extra in sorted(target_cells.items()):
        cx,cz = PATCH_OWNER[0]*32+index%32, PATCH_OWNER[1]*32+index//32
        old_raw = payload(old[index]) if index in old else None
        prior = parse_chunk(old_raw,cx,cz) if old_raw is not None else {}
        need(old_raw is None or chunk_nbt(cx,cz,prior) == old_raw, 'would erase noncanonical original metadata')
        need(not ({p[::2] for p in prior} & {p[::2] for p in extra}), 'exact host already owns a bank column')
        revised[index] = native_packet(chunk_nbt(cx,cz,prior|extra))
    output = compose_packets(baseline,revised)
    re_read = records(output)
    need(re_read == revised, 'serialized packets differ from intended changes')
    for index, p in re_read.items():
        cx,cz = PATCH_OWNER[0]*32+index%32, PATCH_OWNER[1]*32+index//32
        cells = parse_chunk(payload(p),cx,cz)
        region_counts[index] = len(cells)
        if index not in target_cells:
            need(old[index] == p, 'untouched packet changed')
        else:
            prior = parse_chunk(payload(old[index]),cx,cz) if index in old else {}
            need(cells == prior | target_cells[index], 'changed packet differs from exact addition')
    need(output[SECTOR:2*SECTOR] == baseline[SECTOR:2*SECTOR], 'native timestamps changed')
    old_scene = window_block_model({PATCH_OWNER:old,(-3,1):near})
    new_scene = window_block_model({PATCH_OWNER:re_read,(-3,1):near})
    need(new_scene.keys() >= old_scene.keys() and all(new_scene[k]==v for k,v in old_scene.items()),
         'same-window decode removed or changed an original voxel')
    added_points = new_scene.keys()-old_scene.keys()
    bank_cols = {p[::2] for p in added_points}
    need(len(added_points)==134676 and len(bank_cols)==14964, 'bank footprint differently represented or out of window')
    after_g, before_g = stance_graph(new_scene),stance_graph(old_scene)
    watch = [skeleton[idx+delta] for delta in (-78,-48,-22,0,22,64,96)]
    for p in watch:
        _, start = walk(old_scene,before_g,p)
        _, end = walk(new_scene,after_g,p)
        need(all(q in start and start[q]==end.get(q) for q in watch), 'bank affected road distance')
    landing, retreat_north, retreat_south = two_retreats(new_scene,after_g,watch[-2],watch[1],bank_cols)
    points = [skeleton[idx+o] for o in STOPS]
    before_eye = eye_review(old_scene,tops(old_scene),points)
    after_eye = eye_review(new_scene,tops(new_scene),points)
    stats = Counter()
    open_bearings = []
    for offset in STOPS:
        need(before_eye[offset]['inward']==after_eye[offset]['inward'], 'native inward view changed')
        for (yaw,pitch),(q,dist,gap),(old_q,_,old_gap) in zip(
            RAY_LABELS, after_eye[offset]['reverse'],before_eye[offset]['reverse']):
            stats['originalMissWithUnbuilt'] += old_q is None and bool(old_gap)
            stats['newHitWithoutUnbuilt'] += q is not None and not gap
            stats['hitNewBank'] += q in added_points
            if q is None and gap:
                open_bearings.append([offset,yaw,pitch])
        q,dist,gap = after_eye[offset]['reverse'][4]
        need(q is not None and not gap, 'native center west view still crosses an empty column')
    geometry={'schema':'origins.world-zero.offline-anvil-receipt.v1',
              'regions':{REGION:{'sha256':digest(output),'chunks':len(re_read),
                                 'dry_blocks':sum(region_counts.values())}},
              'terrain_chunks':len(re_read),'dry_blocks':sum(region_counts.values())}
    report={'schema':'origins/dove-gully-native-host-join/1',
            'hostSHA256':expected_host,'jobSHA256':JOB,'region':REGION,
            'hostRegionCount':len(pins),'otherRegionFilesNotRewritten':len(pins)-1,
            'sourceRegionSHA256':pins[REGION],'candidateRegionSHA256':digest(output),
            'originalChunks':len(old),'addedChunks':len(re_read)-len(old),
            'originalChunksAugmented':len(old.keys() & target_cells.keys()),
            'oldChunkPacketsByteIdentical':len(old.keys()-target_cells.keys()),
            'addedColumns':len(bank_cols),'addedBlocks':len(added_points),'unchangedRoadComparisons':49,
            'inwardSightlinesUnchanged':45,'westEyeRaySummary':dict(stats),'westBearingsStillOpen':open_bearings,
            'landing':landing,'northIndependentRetreat':retreat_north,'southIndependentRetreat':retreat_south,
            'notInstalled':True,'newEncounterActivated':False,'hasNativeClientEvidence':False}
    return output,geometry,report


def export(host,bank,route,destination,jar,java):
    need(not destination.exists() and not destination.is_symlink(), 'choose an empty new output folder')
    native,geom,report = plan(host,bank,route)
    enc = lambda x: (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
    with TemporaryDirectory(dir=destination.parent) as temp:
        candidate = Path(temp)/'Dove-Gully-Exact-Private-Host-Region.zip'
        with ZipFile(candidate,'x') as out:
            zip_item(out,REGION,native)
            zip_item(out,'geometry-receipt.json',enc(geom))
            zip_item(out,'README.txt',b'Offline additive region candidate bound to one exact host; never install onto an existing save.\n')
        audit(candidate,java,jar)
        report['officialMojangAnvilReadPassed'] = True
        report['archiveSHA256'] = digest(candidate.read_bytes())
        destination.mkdir()
        (destination / candidate.name).write_bytes(candidate.read_bytes())
        (destination / 'Dove-Gully-Exact-Private-Host-Proof.json').write_bytes(enc(report))
    return report


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    for p in ('host','bank','route','destination','server-jar'):
        cli.add_argument('--'+p,type=Path,required=True)
    cli.add_argument('--java',default='java')
    a=cli.parse_args()
    print(json.dumps(export(a.host,a.bank,a.route,a.destination,a.server_jar,a.java)))
