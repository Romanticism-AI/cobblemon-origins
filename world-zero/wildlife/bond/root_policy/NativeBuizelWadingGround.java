package origins.partybond.root;

import java.util.*;
import net.minecraft.*;
/** F009 native read-only swept terrain candidate. Not a movement writer or
 * scope admission. One block of actual still-source water over a safe full
 * support; headroom remains dry. No load requests, swimming, flowing water,
 * ice, deep water, slopes, collision, occupied bodies or missing chunks. */
final class NativeBuizelWadingGround {
    enum Surface{DRY,WADING_WATER}
    private static final Set<String> STABLE=Set.of("minecraft:stone","minecraft:andesite","minecraft:polished_andesite","minecraft:cobblestone","minecraft:stone_bricks","minecraft:calcite","minecraft:tuff","minecraft:packed_mud","minecraft:basalt","minecraft:polished_basalt","minecraft:deepslate","minecraft:grass_block","minecraft:dirt","minecraft:coarse_dirt","minecraft:rooted_dirt","minecraft:podzol","minecraft:mycelium","minecraft:moss_block","minecraft:blackstone","minecraft:polished_blackstone","minecraft:terracotta","minecraft:bricks","minecraft:clay");
    private static final double EPS=1e-8;
    record Cell(int x,int y,int z,class_2680 state,Object loadedChunk){}
    record Observation(class_3218 world,class_1657 actor,int tick,class_238 exactRoom,double fromX,double fromZ,double toX,double toZ,Surface surface,List<Cell> cells){
        Observation{cells=List.copyOf(cells);}
        boolean same(Observation o){
            if(o==null||world!=o.world||actor!=o.actor||tick!=o.tick||exactRoom!=o.exactRoom||fromX!=o.fromX||fromZ!=o.fromZ||toX!=o.toX||toZ!=o.toZ||surface!=o.surface||cells.size()!=o.cells.size())return false;
            for(int i=0;i<cells.size();i++){var a=cells.get(i);var b=o.cells.get(i);if(a.x!=b.x||a.y!=b.y||a.z!=b.z||a.state!=b.state||a.loadedChunk!=b.loadedChunk)return false;}return true;
        }
    }
    private static boolean inside(class_238 a,class_238 room){
        return a.field_1323>=room.field_1323&&a.field_1322>=room.field_1322&&a.field_1321>=room.field_1321&&a.field_1320<=room.field_1320&&a.field_1325<=room.field_1325&&a.field_1324<=room.field_1324;
    }
    private static boolean finite(class_238 b){
        return b!=null&&Double.isFinite(b.field_1323)&&Double.isFinite(b.field_1322)&&Double.isFinite(b.field_1321)&&Double.isFinite(b.field_1320)&&Double.isFinite(b.field_1325)&&Double.isFinite(b.field_1324);
    }
    private static class_238 sweep(class_238 a,double dx,double dz,double ex,double ez){
        return new class_238(a.field_1323+Math.min(dx,ex),a.field_1322,a.field_1321+Math.min(dz,ez),a.field_1320+Math.max(dx,ex),a.field_1325,a.field_1324+Math.max(dz,ez));
    }
    private static boolean support(class_3218 world,class_2338 pos,class_2680 state){
        return state.method_26227().method_15769()&&state.method_26206(world,pos,class_2350.field_11036)&&STABLE.contains(class_7923.field_41175.method_10221(state.method_26204()).toString());
    }
    private static boolean dry(class_2680 state){return state.method_26215()&&state.method_26227().method_15769();}
    private static boolean water(class_2680 state){return "minecraft:water".equals(class_7923.field_41175.method_10221(state.method_26204()).toString())&&state.method_26227().method_15771();}
    static Observation inspect(class_3218 world,class_1657 actor,class_238 exactRoom,double fromX,double fromZ,double toX,double toZ,int tick){
        if(world==null||actor==null||actor.method_37908()!=world||!actor.method_5805()||actor.method_31481()||!world.method_8503().method_18854()||world.method_8503().method_3780()!=tick||!finite(exactRoom)||!Double.isFinite(fromX)||!Double.isFinite(fromZ)||!Double.isFinite(toX)||!Double.isFinite(toZ))return null;
        var pos=actor.method_19538();var body=actor.method_5829();if(!finite(body)||!actor.method_24828()||actor.method_5681()||actor.method_5765()||actor.method_5854()!=null||Math.abs(body.field_1322-Math.rint(body.field_1322))>EPS||Math.abs(pos.field_1351-body.field_1322)>EPS||body.field_1320-body.field_1323>.75||body.field_1324-body.field_1321>.75||body.field_1325-body.field_1322<1.7||body.field_1325-body.field_1322>2.1)return null;
        double ax=fromX-pos.field_1352,az=fromZ-pos.field_1350,bx=toX-pos.field_1352,bz=toZ-pos.field_1350;
        if(Math.hypot(ax,az)>8||Math.hypot(bx,bz)>8||Math.hypot(bx-ax,bz-az)>.25+EPS)return null;
        var swept=sweep(body,ax,az,bx,bz);if(!inside(body,exactRoom)||!inside(swept,exactRoom))return null;
        int x0=(int)Math.floor(swept.field_1323),x1=(int)Math.floor(Math.nextDown(swept.field_1320)),z0=(int)Math.floor(swept.field_1321),z1=(int)Math.floor(Math.nextDown(swept.field_1324)),feet=(int)Math.rint(swept.field_1322),top=(int)Math.floor(Math.nextDown(swept.field_1325));
        if(x1-x0>2||z1-z0>2||top-feet>2||feet<=world.method_31607()||top>=world.method_31600())return null;
        var border=world.method_8621();if(!border.method_35317(swept.field_1323,swept.field_1321)||!border.method_35317(swept.field_1320,swept.field_1321)||!border.method_35317(swept.field_1323,swept.field_1324)||!border.method_35317(swept.field_1320,swept.field_1324))return null;
        // Every touched chunk plus one-cell collision-neighbour margin must
        // already be FULL; an absent chunk is never queried with load=true.
        for(int x=x0-1;x<=x1+1;x++)for(int z=z0-1;z<=z1+1;z++)if(world.method_14178().method_21730(x>>4,z>>4)==null)return null;
        boolean wet=false;var cells=new ArrayList<Cell>();
        for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){
            var chunk=world.method_14178().method_21730(x>>4,z>>4);if(chunk==null)return null;
            for(int y=feet-1;y<=top;y++){
                var p=new class_2338(x,y,z);var state=chunk.method_8320(p);
                cells.add(new Cell(x,y,z,state,chunk));
                if(y==feet-1){if(!support(world,p,state))return null;}
                else if(y==feet&&water(state))wet=true;
                else if(!dry(state))return null;
            }
        }
        if(!world.method_8587(actor,swept)||!world.method_8333(actor,swept,e->e instanceof class_1309&&e.method_5805()||e instanceof class_1690||e instanceof class_1688).isEmpty())return null;
        return new Observation(world,actor,tick,exactRoom,fromX,fromZ,toX,toZ,wet?Surface.WADING_WATER:Surface.DRY,cells);
    }
    private NativeBuizelWadingGround(){}
}
