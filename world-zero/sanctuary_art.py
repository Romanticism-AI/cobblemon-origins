"""Stillwing Sanctuary: Articuno's first safe arrival court.
Hand-authored sections around spawn, services and both daylight exits.
architecture(put,top) writes integer, vanilla Minecraft blocks only.
"""
from collections import deque
ANCHOR=(158,112,116)
WEST=(143,112,113)
SOUTH=(159,112,130)
SERVICES={"Hearth & Bell":(154,112,120),"Keeper's Store":(151,112,106),"Trail Desk":(164,112,126)}
FLOOR=111
FOUND="cobbled_deepslate"
STONE="andesite"
ASHLAR="polished_andesite"
PALE="calcite"
RUBBLE="tuff"
STAIR="stone_bricks"
SLATE="deepslate_tiles"
FRAME="stripped_spruce_log"
WALK="spruce_planks"
WARM="lantern"
COPPER="oxidized_copper"
BLUE="blue_ice"
FROST="packed_ice"
TINT="light_blue_stained_glass"

# Each transverse edge is deliberately drawn, not a rectangular podium.
DECK=((96,163,174),(97,158,175),(98,157,175),(99,154,175),
 (100,153,175),(101,153,175),(102,151,175),(103,150,175),
 (104,147,175),(105,146,175),(106,146,175),(107,145,175),
 (108,144,175),(109,144,175),(110,143,175),(111,143,175),
 (112,143,175),(113,143,175),(114,143,175),(115,143,175),
 (116,143,175),(117,144,175),(118,145,175),(119,145,174),
 (120,146,173),(121,146,172),(122,147,171),(123,148,171),
 (124,149,170),(125,151,170),(126,152,169),(127,153,167),
 (128,154,165),(129,155,164),(130,156,163))
# (z, first x, last x, crest); north wing broad and raised, south wing shorter.
CROWN=((99,172,173,120),(100,172,174,125),(101,172,174,129),(102,171,174,132),
 (103,170,174,133),(104,170,174,133),(105,169,173,130),(106,169,173,129),
 (107,169,173,127),(108,168,173,126),(109,168,173,125),(110,168,173,126),
 (111,169,173,126),(112,169,173,128),(113,169,173,129),(114,169,173,129),
 (115,168,173,127),(116,168,173,126),(117,167,172,126),(118,167,172,127),
 (119,167,172,128),(120,168,172,129),(121,168,172,129),(122,169,171,127),
 (123,169,171,123),(124,170,170,121))
PLUMAGE=((169,123,105),(169,124,105),(169,125,104),(170,126,104),(170,127,103),(170,128,103),
 (169,121,107),(169,122,107),(169,123,106),(169,124,106),(170,125,105),
 (168,119,109),(168,120,109),(168,121,108),(169,122,108),(169,123,107),
 (167,121,117),(167,122,117),(167,122,118),(167,123,118),(167,124,119),
 (168,125,120),(168,126,120),(168,126,121),(168,123,121),(169,123,122))

def architecture(put,top):
    extent={(x,z) for z,a,b in DECK for x in range(a,b+1)}
    layer={}
    def s(x,y,z,b):
        in_court=143<=x<=175 and 96<=z<=130
        in_relief=(154<=x<=156 and 136<=z<=140) or (167<=x<=170 and 137<=z<=141)
        in_moraine=169<=x<=184 and 158<=z<=183
        assert ((in_court or in_relief) and 100<=y<=134) or (in_moraine and 72<=y<=122), (x,y,z,b)
        layer[x,y,z]=b
    def col(x,z,y0,y1,b):
        for y in range(y0,y1+1):s(x,y,z,b)
    def floor(x,z,b):
        s(x,FLOOR,z,b)

    # A tapered shelf protected by its necessary perimeter footings.
    for x,z in sorted(extent):
        edge=any(v not in extent for v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)))
        under=max(102,min(FLOOR,top(x,z)))
        for y in range(under,FLOOR):
            if edge or y>=FLOOR-2:s(x,y,z,FOUND if edge and y<FLOOR-1 else STONE)
        aisle=(143<=x<=164 and 111<=z<=115) or (157<=x<=161 and 115<=z<=130)
        pale=153<=x<=162 and 109<=z<=119
        floor(x,z,STAIR if aisle else ASHLAR if pale else STONE if edge else RUBBLE)
        for y in range(112,min(115,top(x,z)+1)+1):s(x,y,z,"air")
    for x,z in ((147,110),(147,116),(155,109),(155,119),(161,109),(161,119),
                (156,122),(162,122),(156,128),(162,128)):
        floor(x,z,PALE)
    for x,z in ((146,113),(151,113),(157,113),(162,113),(159,122),(159,127)):
        floor(x,z,COPPER)
    for x in range(156,161):
        for z in range(114,119):
            floor(x,z,ASHLAR if x%4 else STAIR)
            col(x,z,112,115,"air")

    # Dark west wind hood, cut stairs in the roof profile, stone arch beneath.
    # Main opening z111–115 remains visually deep, not a false hole.
    for x,z,h in ((144,109,115),(145,109,116),(146,109,118),
                  (146,110,119),(147,110,120),(148,110,118),
                  (145,117,115),(146,117,117),(146,116,119),
                  (147,116,120),(148,116,118),(148,117,117)):
        col(x,z,112,h,STAIR if z in (110,116) else STONE)
        s(x,112,z,FOUND)
    for x,z,y in ((145,110,118),(145,116,118),(146,111,118),(146,115,118),
                  (146,112,119),(146,113,119),(146,114,119),(147,111,119),
                  (147,115,119),(147,112,120),(147,113,120),(147,114,120)):
        s(x,y,z,ASHLAR)
    brow={146:(108,118),147:(107,119),148:(106,120),149:(106,120),
          150:(106,120),151:(105,121),152:(106,121),153:(107,120)}
    for x,(a,b) in brow.items():
        for z in range(a,b+1):
            y=119+int(109<=z<=117)+int(112<=z<=115)
            s(x,y,z,SLATE)
            if x in (148,152) and z in (108,117,118):s(x,y-1,z,FRAME)
    for x,z,h in ((150,106,119),(152,107,119),(151,119,118),(153,120,118)):
        col(x,z,112,114,FOUND)
        col(x,z,115,h,FRAME)

    # Dry north service recess: racks and loading table, not player loot.
    for x in range(148,157):
        for z in range(102,108):
            if (z>=104 and x>=150) or 150<=x<=154:floor(x,z,WALK)
            if z==102 and x>=150:col(x,z,112,117,STONE)
            if z==103 and x in (149,153,156):col(x,z,112,118,FRAME)
            if 149<=x<=156:s(x,117+(z>=105),z,SLATE)
    for x,z,b in ((150,104,"barrel"),(151,104,"bookshelf"),(153,104,"barrel"),
                  (155,104,"loom"),(151,105,"crafting_table"),(152,105,FRAME),
                  (156,105,"spruce_slab"),(150,105,"spruce_trapdoor")):
        s(x,112,z,b)
    for x,z in ((150,103),(155,103)):
        s(x,113,z,STAIR);s(x,114,z,WARM)

    # The sheltered resting lane shares the bell and bench, not a fire hazard.
    for x in range(148,156):
        for z in range(119,125):
            if (x>=150 and z>=120) or x>=153:
                floor(x,z,WALK)
                if z==124:col(x,z,112,116,STONE)
                s(x,117+(z<=121),z,SLATE)
    for x,z,h in ((150,122,117),(155,121,118),(155,124,117)):
        col(x,z,112,113,STAIR);col(x,z,114,h,FRAME)
    for x in (151,152,153):s(x,112,123,"spruce_slab")
    s(154,112,123,STAIR);s(154,113,123,"bell")
    s(151,112,121,STAIR);s(151,113,121,WARM)
    s(154,112,124,FRAME);s(154,113,124,FRAME);s(153,113,124,WARM)

    # Massive east crown, site landmark rather than a giant bird figurine.
    for z,x1,x2,h in CROWN:
        for x in range(x1,x2+1):
            for y in range(112,h+1):
                b=FOUND if y<115 else RUBBLE if y in (115,116) else (
                    ASHLAR if x==x1 and y in (120,125) else STONE)
                s(x,y,z,b)
    for x,z,h in ((167,103,126),(168,102,127),(169,103,130),
                  (168,105,126),(166,108,122),(166,109,124),(165,111,121),
                  (165,116,120),(166,118,123),(167,120,125),(168,121,126)):
        col(x,z,112,113,FOUND);col(x,z,114,h,STONE);s(x,h,z,PALE)
    for v in PLUMAGE:s(*v,PALE)
    for x,z,y0,y1 in ((169,106,118,120),(169,108,119,122),
                      (170,107,120,123),(171,108,120,122),
                      (168,118,118,120),(169,119,119,122),
                      (169,120,120,123),(170,121,120,121)):
        col(x,z,y0,y1,FROST)

    # Two high tapered cut-through slots keep separate feathers on the skyline.
    # They start well above walk space and leave both springings load-bearing.
    for z,lo,hi in ((105,127,128),(106,124,127),(107,125,126),
                    (119,124,126),(120,125,127)):
        for x in range(167,175):col(x,z,lo,hi,"air")
    # Lower aperture shows blue ice at horizontal spawn pitch, not only tilted camera.
    for y,lo,hi in ((115,111,114),(116,110,115),(117,109,116),(118,109,116),
                     (119,110,115),(120,111,114),(121,112,113)):
        for z in range(lo,hi+1):
            s(169,y,z,"air")
            s(170,y,z,BLUE if y in (116,117,118,119) and z in (111,112,113,114) else TINT)
            col(171,z,y,y,"air");col(172,z,y,y,"air");col(173,z,y,y,"air")
        s(169,y,lo-1,PALE);s(169,y,hi+1,PALE)
    for z in (106,119,122):
        for y in (116,117,118):
            for x in (171,172):s(x,y,z,"air")
    for x,z,h in ((166,110,113),(165,112,112),(165,113,112),(165,114,112),
                  (166,111,113),(166,112,113),(166,113,113),(166,114,113),
                  (167,111,113),(167,112,114),(167,113,114),(167,114,113),
                  (168,111,113),(168,114,113),(169,110,113),(169,115,113)):
        col(x,z,112,h,STAIR)
    for x,z in ((164,110),(164,116)):
        s(x,112,z,ASHLAR);s(x,113,z,WARM)
    # Low tail ledge with reflected ice, no hidden exit through the pedestal.
    for z,a,b in ((109,173,175),(110,174,175),(111,174,175),(112,174,175),
                  (113,174,175),(114,174,175),(115,173,175),(116,173,175)):
        for x in range(a,b+1):s(x,112,z,RUBBLE)
        s(b,113,z,STONE)
    for x,z in ((146,107),(150,103),(156,100),(165,99),(174,102),(175,106),
                (175,119),(166,125),(165,126),(154,127),(155,128)):
        if (x,z) in extent and (x,112,z) not in layer:s(x,112,z,"snow_block")

    # South release is a still-open shoulder, not another copy of the entry.
    for x,z,h in ((153,124,113),(154,125,115),(155,126,116),(155,127,116),
                  (155,128,114),(156,129,113),(163,129,113),(163,128,114),
                  (164,127,114),(165,126,114),(166,126,113),(167,125,114)):
        col(x,z,112,h,STAIR if h>114 else STONE)
    s(165,112,125,"cartography_table");s(165,113,125,WARM)
    s(166,112,124,"bookshelf");s(166,112,125,"spruce_slab")
    s(162,112,128,ASHLAR);s(162,113,128,WARM)
    for z in range(122,131):
        for x in (158,159,160):col(x,z,112,114,"air")
    # Mirrored pale braces and an offset copper arrow inlay without text signs.
    for x,z in ((158,125),(160,125),(158,127),(160,127),(158,129),(160,129)):
        floor(x,z,PALE)
    for x,z in ((159,124),(159,125),(159,126),(159,127),(158,127),(160,127),(159,128)):
        floor(x,z,COPPER)

    # Continuous course changes came from the site plan, not from speckles.
    # The dark aisle and glacial knot are the room's horizontal counterweight
    # to the crown; lofted spruce margins tie the two human-scale service bays.
    for x in range(146,164):
        floor(x,112,FOUND);floor(x,114,FOUND)
    for x,z in ((146,111),(147,111),(148,111),(149,110),(150,110),(151,110),
                (152,109),(153,109),(154,109),(155,109),(156,109),(157,109),
                (159,109),(160,109),(161,109),(162,110),(163,110),
                (146,115),(147,115),(148,115),(149,116),(150,116),(151,117),
                (152,118),(153,118),(154,119),(155,119),(156,119),(157,119),
                (161,119),(162,119),(163,118),(164,118)):
        floor(x,z,PALE)
    # Four broken arcs; the middle follows the walking line left by west
    # pilgrims. Color is solid cut copper, never slippery ice in the pad.
    shell={
        111:(155,156,158,159,160,161,162),
        112:(154,155,161,162,163),
        113:(154,163,164),
        114:(154,164),
        115:(154,163,164),
        116:(154,155,161,162,163),
        117:(155,156,160,161,162),
        118:(156,157,158,159,160,161),
    }
    for z,seq in shell.items():
        for x in seq:floor(x,z,"waxed_oxidized_cut_copper" if z in (111,114,118) else ASHLAR)
    for x,z in ((153,111),(153,115),(154,116),(156,117),(157,118),
                (155,119),(155,120),(156,120),(157,120),(160,120),(161,120),(162,120)):
        floor(x,z,FOUND)
    for x in range(149,154):
        floor(x,108,WALK);floor(x,118,WALK)
    # Low hand-hewn benches. No upper geometry can enter the 5×5 respawn
    # clearance; these are sheltered places to stop, not traffic obstacles.
    for x in (153,154,155,156,157):
        s(x,112,105,FOUND);s(x,113,105,"spruce_slab")
    s(153,113,104,FRAME);s(157,113,104,FRAME)
    for x in (146,147,148):
        s(x,112,120,FOUND);s(x,113,120,"spruce_slab")
    s(146,112,121,ASHLAR);s(146,113,121,WARM)
    # Stone memory ledge and a frost runnel. Ice is behind stone curbs off
    # routes, concentrating cool color below the raised ice aperture.
    for x,y,z in ((164,112,105),(164,113,105),(164,114,105),(165,112,105),
                  (165,113,105),(166,112,105),(166,113,105),(166,114,105),
                  (166,115,105),(167,112,105),(167,113,105),(168,112,105)):
        s(x,y,z,ASHLAR if y>112 else STONE)
    for x,z in ((165,106),(166,106),(167,106),(166,107)):
        s(x,112,z,FROST)
    s(164,113,105,PALE);s(166,115,105,PALE)
    s(164,112,107,STAIR);s(164,113,107,WARM)
    # Snow settles in the leeward toe of the north wing only, visibly lapping
    # into the dark lower courses. These shapes cannot be mistaken for floor ice.
    for x,z,h in ((156,102,1),(157,102,2),(158,102,2),(159,102,1),
                  (159,101,2),(160,101,2),(161,101,1),(163,101,2),
                  (164,102,1),(164,103,1),(165,103,2),(166,102,1)):
        for y in range(112,112+h):s(x,y,z,"snow_block")
    # Continuous shoulder variation: the tall side groups reveal two reused
    # stratum courses on the mass while the white raked sides remain unique.
    for z,x1,x2,h in CROWN:
        if z in range(101,108) or z in range(116,123):
            for y in (114,115,116):
                s(x1,y,z,FOUND if y<=115 else RUBBLE)
    # Off-axis relief flanks the outbound sightline and stops short of its
    # width and floor. Both are authored individually against actual terrain.
    # A lower downwind wall and a taller exposed moraine are not a paired gate.
    for x,z,height in (
        (154,136,1),(155,136,2),(156,136,1),
        (154,137,2),(155,137,3),(156,137,2),
        (154,138,2),(155,138,4),(156,138,2),
        (154,139,1),(155,139,3),(156,139,1),
        (154,140,1),(155,140,2),
        (167,137,2),(168,137,4),(169,137,5),(170,137,3),
        (167,138,3),(168,138,6),(169,138,7),(170,138,4),
        (167,139,2),(168,139,4),(169,139,6),(170,139,5),
        (168,140,3),(169,140,4),(170,140,3),(169,141,2),(170,141,1),
    ):
        base=top(x,z)
        for rise in range(0,height+1):
            stone=FOUND if rise==0 else RUBBLE if rise in (1,2) else STONE
            if x<160 and rise==height:stone=STAIR
            if x>=167 and rise>=4 and (x,z) in ((168,138),(169,138),(169,139),(170,139)):stone=ASHLAR
            if x>=167 and rise==height and (x,z) in ((168,138),(169,138),(169,139)):stone="snow_block"
            s(x,base+rise,z,stone)
    for x,z,rise in ((167,138,2),(168,137,3),(168,138,4),(169,137,4),(170,138,3)):
        s(x,top(x,z)+rise,z,FROST)
    s(155,top(155,138)+5,138,WARM)


    # The first-spawn focus gains real depth: remove flat front jambs and
    # reveal a stepped ice rib behind three different courses of stone.
    # Shallow passage between the cheeks is still a recess/altar, not an exit.
    for x,z,lo,hi in ((168,110,116,119),(168,111,117,120),(168,114,116,120),(168,115,115,119),
                      (168,116,115,118),(169,110,116,120),(169,115,115,119),(169,116,116,119),
                      (170,110,117,120),(170,115,116,119)):
        col(x,z,lo,hi,"air")
    # Offset white ribs project toward the eye, leaving a black return on each.
    for x,z,ylo,yhi in ((166,110,115,117),(167,110,117,119),(168,110,119,121),
                        (168,111,120,122),(169,111,121,122),
                        (166,116,115,116),(167,116,116,118),(168,116,118,120),
                        (168,115,119,121)):
        col(x,z,ylo,yhi,PALE)
        if ylo>=116:s(x+1,ylo-1,z,FOUND)
    # Paler convex facet, cooler and higher behind, held between those returns.
    for y,z_start,z_end,x,b in ((115,112,113,169,FROST),(116,111,114,169,BLUE),
                                 (117,111,114,168,BLUE),(118,112,113,168,FROST),
                                 (119,112,113,169,BLUE),(120,112,113,169,FROST),
                                 (116,110,110,170,TINT),(118,115,115,170,TINT)):
        for z in range(z_start,z_end+1):s(x,y,z,b)
    # Borrowed dark seam of the framing follows actual shadow lines.
    for x,z,y in ((166,111,114),(167,111,114),(168,111,115),
                  (167,115,114),(168,115,114),(169,115,115),
                  (169,112,114),(169,113,114),(169,114,114)):
        s(x,y,z,FOUND)

    # A single continuous mid-distance moraine scarp replaces the empty
    # south skyline; section endpoints feather into the existing basin.
    # The levee beside it is terrain-owned. No earth or stone from this
    # feature is put within three blocks of any existing departure edge.
    # z, west toe, crest x, east toe, crest Y, maximum rise on this section.
    moraine=(
        (146,177,181,185,108,6),(147,176,181,186,110,7),(148,175,180,187,112,9),
        (149,174,179,187,114,11),(150,174,178,187,116,13),(151,173,177,187,117,14),
        (152,172,176,187,118,15),(153,172,176,187,119,16),(154,172,176,187,119,17),
        (155,172,176,187,119,17),(156,172,177,187,118,17),(157,173,177,187,117,17),
        (158,173,178,187,116,17),(159,174,178,187,115,17),(160,174,179,187,114,17),
        (161,175,180,187,113,16),(162,176,181,187,112,16),(163,176,181,187,111,16),
        (164,177,181,187,109,15),(165,178,182,187,107,14),(166,179,182,187,105,13),
        (167,179,183,187,103,12),(168,180,183,187,101,11),(169,181,183,187,99,10),
        (170,182,184,187,97,8),(171,183,184,187,95,7),
    )
    for index,west,crown,east,crest,rise_limit in moraine:
        # Take the tongue down-valley off the levee instead of crowding the
        # immediate door frame; the near anchors and far range read separately.
        z=index+12
        west,crown,east=west-3,crown-3,east-3
        rise_limit+=5 if 149<=index<=163 else 2
        for x in range(west,east+1):
            bed=top(x,z)
            span=(x-west)/(crown-west) if x<=crown else (east-x)/(east-crown)
            # Broad upper lip and a soft convex load-bearing toe. Heights
            # come from these authored sections, not scatter/density noise.
            shelf=span*(1.25-.25*span)
            high=bed+round(shelf*max(0,min(crest-bed,rise_limit)))
            if high<=bed:continue
            for y in range(bed,high+1):
                mineral=FOUND if y<=bed+1 else RUBBLE if y in (106,107,108,112) else STONE
                if y==high and high>=114 and x>=crown: mineral="snow_block"
                elif y==high and x in (crown-1,crown) and 163<=z<=169 and y in (110,111,113,114):
                    mineral=FROST
                s(x,y,z,mineral)

    for x in range(156,161):
        for z in range(114,119):floor(x,z,ASHLAR if x%4 else STAIR)
    for _,(x,y,z) in SERVICES.items():
        floor(x,z,ASHLAR);col(x,z,y,y+2,"air")
    for (x,y,z),b in sorted(layer.items()):put(x,y,z,b)
    return {"name":"Stillwing Sanctuary","anchor":ANCHOR,"yaw":-105,
            "west":WEST,"south":SOUTH,"services":dict(SERVICES),
            "written_voxels":len(layer),"crest_y":max(k[1] for k in layer)}

def selftest():
    extent={(x,z) for z,a,b in DECK for x in range(a,b+1)}
    for rough in (False,True):
        source=lambda x,z:111 if not rough else 110+(x+2*z)%3
        b={}
        out=architecture(lambda x,y,z,v:b.__setitem__((x,y,z),v),source)
        assert out["crest_y"]==133 and out["written_voxels"]>4000
        get=lambda x,y,z:b.get((x,y,z),"air" if y>source(x,z) else STONE)
        def walk(x,z):
            return (x,z) in extent and get(x,111,z) not in ("air",BLUE,FROST,"water") and all(
                get(x,y,z)=="air" for y in (112,113))
        reached={(ANCHOR[0],ANCHOR[2])}
        q=deque(reached)
        while q:
            x,z=q.popleft()
            for a,c in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                if (a,c) not in reached and walk(a,c):
                    reached.add((a,c));q.append((a,c))
        for _,(x,y,z) in (("west",WEST),("south",SOUTH),*SERVICES.items()):
            assert (x,z) in reached,(x,z)
        for x in range(156,161):
            for z in range(114,119):
                assert walk(x,z) and get(x,114,z)==get(x,115,z)=="air"
        assert len(reached)>450
        assert b[(155,111,111)]=='waxed_oxidized_cut_copper'
        assert b[(156,111,118)]=='stone_bricks'
        assert b[(168,117,112)]==BLUE
        assert b[(173,119,165)]=='snow_block'
        assert not any(x<169 and z in range(158,184) for x,y,z in b)
        assert b[(169,source(169,138)+7,138)]=='snow_block'
        assert not any((x,y,z) in b for x in range(158,166) for z in range(131,142) for y in range(100,135))
    print("PASS: Stillwing authored roof/crown, dry 5x5 respawn, two exits and three service positions.")

if __name__=="__main__":
    selftest()
