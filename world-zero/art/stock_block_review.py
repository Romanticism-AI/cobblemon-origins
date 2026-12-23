"""Use a hand-curated set of exact stock 1.21.1 block PNGs in a local Blender review."""
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

CLIENT_SHA1 = "30c73b1c5da787909b2f73340419fdf13b9def88"
DIRECT = frozenset(("stone","andesite","clay","tuff","polished_tuff","moss_block","spruce_leaves",
                    "polished_andesite","copper_block","spruce_planks","smooth_basalt"))
TOP = {
    "basalt": ("basalt_side","basalt_top","basalt_top"),
    "blackstone": ("blackstone","blackstone_top","blackstone_top"),
    "spruce_log": ("spruce_log","spruce_log_top","spruce_log_top"),
    "stripped_spruce_log": ("stripped_spruce_log","stripped_spruce_log_top","stripped_spruce_log_top"),
}


def texture_for(kind, dy):
    if type(dy) is not int or dy not in (-1,0,1):
        raise ValueError("Not a unit face direction")
    if kind in DIRECT:
        return kind
    if kind in TOP:
        return TOP[kind][{0:0,1:1,-1:2}[dy]]
    raise ValueError(f"Unreviewed texture for {kind}")


def verified_pngs(jar, material_names,allow_sea_lantern_frame=False):
    # No opaque general unzip, filesystem routing, launch or client session.
    with jar.open("rb") as stream:
        if file_digest(stream,"sha1").hexdigest()!=CLIENT_SHA1:
            raise ValueError("Not exact official 1.21.1 client bytes")
    with ZipFile(jar) as source:
        for name in sorted(material_names):
            if name not in DIRECT and not any(name in t for t in TOP.values()):
                raise ValueError("Only allowlisted stock block texture names")
            entry=source.getinfo("assets/minecraft/textures/block/"+name+".png")
            if not 32 <= entry.file_size <= 65536:
                raise ValueError("Unexpected stock texture size")
            raw=source.read(entry)
            static=raw[:8]==b"\x89PNG\r\n\x1a\n" and raw[16:24]==b"\x00\x00\x00\x10"*2
            # Explicit opt-in for the known exact 1.21.1 five-frame
            # sea-lantern strip. Stock review samples frame zero only.
            animated=allow_sea_lantern_frame and name=="sea_lantern" and raw[16:24]==b"\x00\x00\x00\x10\x00\x00\x00\x50" and sha256(raw).hexdigest()=="e6c54c1ecf81210c94e95d629e4d61b8424075425bb574c635504d2e0b96f59c"
            if animated:
                if sha256(source.read(entry.filename+".mcmeta")).hexdigest()!="57c55f7b85346438e703539bab897c535ea52a1b9a5cdf11c4b7921ae81bff2c":
                    raise ValueError("Wrong exact sea-lantern animation metadata")
            if not static and not animated:
                raise ValueError("Expected a static 16-pixel stock block PNG")
            yield name, raw


def linear(c):
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4


class StockBlockReview:
    def __init__(self,jar,allow_sea_lantern_frame=False):
        self.jar=jar
        self.texture_hashes={}
        self.allow_sea_lantern_frame=allow_sea_lantern_frame
        self.preview_animated_frames={}

    def assign(self, mesh, material_faces):
        import bpy
        names=[texture_for(k,n) for k,n in material_faces]
        palette={}
        with TemporaryDirectory(prefix="origins-stock-look-") as tmp:
            for name,raw in verified_pngs(self.jar,set(names),self.allow_sea_lantern_frame):
                target=Path(tmp)/f"{name}.png"
                target.write_bytes(raw)
                image=bpy.data.images.load(str(target));image.pack()
                self.texture_hashes[name]=sha256(raw).hexdigest()
                material=bpy.data.materials.new("Stock block "+name)
                material.use_nodes=True
                nodes=material.node_tree.nodes
                links=material.node_tree.links
                shader=nodes.get("Principled BSDF")
                shader.inputs["Roughness"].default_value=.95
                tex=nodes.new("ShaderNodeTexImage")
                tex.image=image;tex.interpolation="Closest"
                if raw[16:24]==b"\x00\x00\x00\x10\x00\x00\x00\x50":
                    uv=nodes.new("ShaderNodeTexCoord")
                    scale=nodes.new("ShaderNodeVectorMath");scale.operation="MULTIPLY";scale.inputs[1].default_value=(1,.2,1)
                    shift=nodes.new("ShaderNodeVectorMath");shift.operation="ADD";shift.inputs[1].default_value=(0,.8,0)
                    links.new(uv.outputs["UV"],scale.inputs[0]);links.new(scale.outputs[0],shift.inputs[0]);links.new(shift.outputs[0],tex.inputs["Vector"])
                    self.preview_animated_frames[name]=0
                if name=="spruce_leaves":
                    # Explicit evergreen preview tint, stock leaf cutout.
                    mix=nodes.new("ShaderNodeMixRGB")
                    mix.blend_type="MULTIPLY"
                    mix.inputs[0].default_value=1
                    mix.inputs[2].default_value=tuple(linear(v/255) for v in (97,153,97))+(1,)
                    links.new(tex.outputs["Color"],mix.inputs[1])
                    links.new(mix.outputs[0],shader.inputs["Base Color"])
                    links.new(tex.outputs["Alpha"],shader.inputs["Alpha"])
                else:
                    links.new(tex.outputs["Color"],shader.inputs["Base Color"])
                palette[name]=len(mesh.materials)
                mesh.materials.append(material)
        uv=mesh.uv_layers.new(name="Each native cube face")
        for face,name in zip(mesh.polygons,names,strict=True):
            face.material_index=palette[name]
            for index,value in zip(face.loop_indices,((0,0),(1,0),(1,1),(0,1)),strict=True):
                uv.data[index].uv=value
