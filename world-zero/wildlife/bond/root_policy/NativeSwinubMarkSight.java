package origins.partybond.root;

import net.minecraft.class_1309;
import net.minecraft.class_1657;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F028 actual stock collider visibility for one independently controlled native encounter target. */
final class NativeSwinubMarkSight {
    private NativeSwinubMarkSight(){}
    record Sight(V eye,V contact,Body box){}
    static V aim(Body body){
        if(body==null||body.min()==null||body.max()==null||!body.min().valid()||!body.max().valid())return null;
        var a=body.min();var b=body.max();
        var mid=new V(a.x()+(b.x()-a.x())/2,a.y()+(b.y()-a.y())/2,a.z()+(b.z()-a.z())/2);
        return body.includes(mid)?mid:null;
    }
    static Sight visible(MinecraftServer server,class_3218 w,class_3222 actor,int tick,SwinubScentMark.Frame signed){
        if(server==null||w==null||actor==null||signed==null||signed.root()==null||!server.method_18854()
           ||server.method_3780()!=tick||w.method_8503()!=server||actor.method_37908()!=w
           ||signed.root().server()!=server||signed.root().world()!=w||signed.root().player()!=actor||signed.root().tick()!=tick
           ||signed.encounter()==null||!signed.controlledLivingHostile()||!(signed.target() instanceof class_1309 victim)
           ||victim instanceof class_1657||!victim.method_5667().equals(signed.targetId())||victim==signed.root().pokemon()
           ||!valid(w,victim)||!actor.method_5805()||actor.method_31481()||!actor.method_5667().equals(signed.root().account()))return null;
        var bounds=victim.method_5829();
        var source=actor.method_33571();
        var eye=new V(source.field_1352,source.field_1351,source.field_1350);
        var box=new Body(new V(bounds.field_1323,bounds.field_1322,bounds.field_1321),
                         new V(bounds.field_1320,bounds.field_1325,bounds.field_1324));
        var at=aim(box);
        if(!eye.valid()||at==null||eye.distance2(at)>144)return null;
        var border=w.method_8621();
        if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(at.x(),at.z()))return null;
        int minX=(int)Math.floor(Math.min(eye.x(),at.x()))>>4,maxX=(int)Math.floor(Math.max(eye.x(),at.x()))>>4;
        int minZ=(int)Math.floor(Math.min(eye.z(),at.z()))>>4,maxZ=(int)Math.floor(Math.max(eye.z(),at.z()))>>4;
        for(int x=minX;x<=maxX;x++)for(int z=minZ;z<=maxZ;z++)if(w.method_14178().method_21730(x,z)==null)return null;
        var hit=w.method_17742(new class_3959(source,new class_243(at.x(),at.y(),at.z()),class_3959.class_3960.field_17558,
                                             class_3959.class_242.field_1348,actor));
        if(hit.method_17783()!=class_239.class_240.field_1333||!valid(w,victim)||server.method_3780()!=tick
            ||!source.equals(actor.method_33571())||!bounds.equals(victim.method_5829()))return null;
        return new Sight(eye,at,box);
    }
    private static boolean valid(class_3218 world,class_1309 victim){
        return victim.method_37908()==world&&victim.method_5805()&&!victim.method_31481()
            &&world.method_14190(victim.method_5667())==victim;
    }
}
