"""Native terrain review showing the unbuilt reserve as a distinct approximate layer."""
from argparse import ArgumentParser
from base64 import b64encode
from io import BytesIO
from pathlib import Path
from PIL import Image
from hashlib import sha256
import json
from combined_native_atlas import ROOT,BASE,surface,palette,png
from compare_scoria_landscape_routes import SCORIA_REVIEW,SCORIA_MATERIAL_REVIEW
from realm_footprint import owners,bounded_read

ROUTE='a83922d8f4a75b57524e4bb3789efbb651b85e67e04038511c2c15e2d5aa4f33'
FOOT='205eb15b4d9fda554bd44f33a11379870c5c797e76bbf794a3422d52325c6b62'
ROUTE_MATERIAL_V2='385b41292adcb2b67ef59820ed43ebdab722e02416ce11af2d8989ace12376e9'
FOOT_MATERIAL_V2='0188b4e92ac1aa9ba91fc7403a711df39285977963b3ccd103ca529ecd066463'
RESOURCES='9ee0361e9726dd44d49d78b26a29d81c7ad5b92c89c42999a0726de63047f863'
COLORS={'articuno':(100,174,231),'zapdos':(210,170,61),'moltres':(230,113,82)}

def checked(path,digest):
    b=path.read_bytes()
    if sha256(b).hexdigest()!=digest:raise ValueError('unreviewed atlas evidence '+path.name)
    return json.loads(b)

def reserve_layer(mask):
    cells,totals=owners(bounded_read(mask))
    dominant={p:max(rr,key=lambda k:sum(x.bit_count() for x in rr[k])) for p,rr in cells.items()}
    x0,z0=min(a for a,b in dominant),min(b for a,b in dominant)
    x1,z1=max(a for a,b in dominant),max(b for a,b in dominant)
    img=Image.new('RGBA',(x1-x0+1,z1-z0+1))
    for (x,z),r in dominant.items():
        outline=any(dominant.get((x+dx,z+dz))!=r for dx,dz in ((0,1),(0,-1),(1,0),(-1,0)))
        img.putpixel((x-x0,z-z0),(*COLORS[r],115 if outline else 37))
    f=BytesIO();img.save(f,'PNG',optimize=True)
    return (x0*16,z0*16,(x1+1)*16-1,(z1+1)*16-1),b64encode(f.getvalue()).decode('ascii'),totals

def build(base,combined,client,routes,footprint,mask,out,material_v2=False,resources=None):
    route_pin,foot_pin,geometry=(ROUTE_MATERIAL_V2,FOOT_MATERIAL_V2,SCORIA_MATERIAL_REVIEW) if material_v2 else (ROUTE,FOOT,SCORIA_REVIEW)
    r=checked(routes,route_pin);coverage=checked(footprint,foot_pin)
    old=surface(base,BASE);new=surface(combined,geometry,True)
    if len(old)!=642139 or len(new)!=913121:raise ValueError('unexpected native footprint')
    if sum(v['authored_columns'] for v in coverage['realm_fields'].values())+coverage['neutral_or_unreserved_columns']!=len(new):
        raise ValueError('native coverage disagrees with raster')
    planned,plan,totals=reserve_layer(mask)
    if any(totals[x]!=coverage['realm_fields'][x]['reserved_cells'] for x in totals):raise ValueError('unexpected reserved mask census')
    coords=old.keys()|new.keys()
    raster=(min(x for x,z in coords)-24,min(z for x,z in coords)-24,max(x for x,z in coords)+24,max(z for x,z in coords)+24)
    bounds=(min(raster[0],planned[0])-24,min(raster[1],planned[1])-24,max(raster[2],planned[2])+24,max(raster[3],planned[3])+24)
    col=palette(client,{m for _,m in old.values()}|{m for _,m in new.values()})
    payload=dict(bounds=bounds,rasterBounds=raster,planBounds=planned,plan=plan,base=png(old,col,raster),combined=png(new,col,raster),
                 waypoints=r['candidateWaypoints'],coverage=coverage['realm_fields'],review={'name':'Scoria Runoff Basin','feet':[-1271,86,817]},
                 counts={'base':len(old),'combined':len(new)},materialVariant='Scoria V2' if material_v2 else 'Scoria V1')
    if resources:
        if not material_v2:raise ValueError('resource witnesses are pinned to material V2')
        witness=checked(resources,RESOURCES)
        if witness['geometrySha256']!=geometry or not witness['allNodesStartOff'] or len(witness['nodes'])!=9:raise ValueError('incorrect resource scope')
        payload['resources']=witness['nodes']
    template=Path(__file__).with_name('extended_native_atlas.html').read_text()
    if template.count('__ORIGINS_DATA__')!=1:raise ValueError('template changed')
    with out.open('x',encoding='utf-8') as f:f.write(template.replace('__ORIGINS_DATA__',json.dumps(payload,separators=(',',':')).replace('</','<\\/')))
    return {'baseColumns':len(old),'extendedColumns':len(new),'signedWaypoints':len(r['candidateWaypoints']),
            'actualFootprint':coverage['realm_fields'],'reserveOverlayResolution':16,'nativeClientVisualApproval':False,'runtimeVerified':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','combined','client','routes','footprint','mask','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--material-v2',action='store_true')
    p.add_argument('--resources',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
