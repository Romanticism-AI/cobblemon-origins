package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.class_1309;
import net.minecraft.class_1657;
import net.minecraft.class_1934;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PidgeyKeenEye.*;
import static origins.partybond.root.RootBondPolicy.PlayerClass;
import static origins.partybond.root.RootBondPolicy.Reason;

/** Unregistered read-only world adapter. No native input, targeting, damage or marks on entities. */
final class NativePidgeyKeenEye {
    record ConfirmedHit(Object exactHit,Object encounter,Object activeBond,Affinity affinity,Source source,V impact) {}
    interface Host {
        /** Same exact server attack evaluation, actual legal controlled hostile, verified hunter Bond
         * and unique Normal/Flying affinity; cannot derive from player tags or packets. Battle or damage
         * receipts do not attest admission, a creature's ownership, or an effective current native hit. */
        ConfirmedHit read(MinecraftServer server,class_3218 world,class_3222 hunter,class_1309 hostile,
                          int tick,UUID pidgey,Object exactNativeAttack);
    }

    private final MinecraftServer server;
    private final UUID account;
    private final Rules rules;
    private final NativeRootBondEligibility roots;
    private final PidgeyKeenEye policy;
    private final Host host;
    private NativePidgeyKeenEye(MinecraftServer server,UUID account,Rules rules,NativeRootBondEligibility roots,
                               PidgeyKeenEye policy,Host host){
        this.server=server;this.account=account;this.rules=rules;this.roots=roots;this.policy=policy;this.host=host;
    }
    static NativePidgeyKeenEye candidateOnly(boolean enabled,MinecraftServer server,UUID account,Rules rules,Path manifest,
            Path catalog,NativeRootBondEligibility.PrivateAdmission admission,Host host)throws IOException {
        if(!enabled)return new NativePidgeyKeenEye(null,null,null,null,null,null);
        if(server==null||!server.method_18854()||account==null||rules==null||manifest==null||catalog==null||admission==null||host==null)
            throw new IllegalArgumentException("exact private Keen Eye adapter scope required");
        var policy=PidgeyKeenEye.candidateOnly(true,RootBondPolicy.readExact(manifest),server,account,rules,catalog);
        return new NativePidgeyKeenEye(server,account,rules,
            NativeRootBondEligibility.candidateOnly(true,server,manifest,admission),policy,host);
    }
    private static V v(class_243 a){return new V(a.method_10216(),a.method_10214(),a.method_10215());}
    private static Integer score(class_3218 world,class_3222 owner,String key) {
        var sb=world.method_8428();var o=sb.method_1170(key);var row=o==null?null:sb.method_55430(owner,o);
        return row==null?null:row.method_55397();
    }
    private static boolean loaded(class_3218 world,V a,V b){
        if(!a.valid()||!b.valid()||a.distance2(b)>24*24)return false;
        int x0=((int)Math.floor(Math.min(a.x(),b.x()))-1)>>4, x1=((int)Math.floor(Math.max(a.x(),b.x()))+1)>>4;
        int z0=((int)Math.floor(Math.min(a.z(),b.z()))-1)>>4, z1=((int)Math.floor(Math.max(a.z(),b.z()))+1)>>4;
        for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++)
            if(world.method_14178().method_21730(x,z)==null)return false;
        return true;
    }

    private Witness witness(class_3218 world,class_3222 hunter,class_1309 hostile,int tick,UUID pidgey,Object exactNativeAttack){
        if(world==null||hunter==null||hostile==null||hostile instanceof class_1657||exactNativeAttack==null||pidgey==null
            ||!account.equals(hunter.method_5667())||hunter.method_37908()!=world||hostile.method_37908()!=world
            ||!hunter.method_5805()||!hostile.method_5805()||hunter.field_13974.method_14257()!=class_1934.field_9216
            ||world.method_14190(hostile.method_5667())!=hostile)return null;
        var root=roots.observe(world,hunter,tick,pidgey);
        if(root.decision().reason()!=Reason.BASE_ELIGIBLE||!"F004".equals(root.decision().family())
            ||root.ownership()==null||root.role()!=PlayerClass.HUNTER)return null;
        Integer level=score(world,hunter,"owzp_lv"),realm=score(world,hunter,"owz_realm");
        if(level==null||level<2||level>10||realm==null||realm<1||realm>3
            ||!Objects.equals(0,score(world,hunter,"owz_entry_safe")))return null;
        var hit=host.read(server,world,hunter,hostile,tick,pidgey,exactNativeAttack);
        if(hit==null||hit.exactHit()!=exactNativeAttack||hit.encounter()==null||hit.activeBond()==null||hit.impact()==null
            ||(hit.source()!=Source.HUNTER_DIRECT&&hit.source()!=Source.QUICK_ATTACK))return null;
        var pos=hunter.method_33571();var eye=v(pos);
        var box=hostile.method_5829();
        var body=new Body(new V(box.field_1323,box.field_1322,box.field_1321),
                          new V(box.field_1320,box.field_1325,box.field_1324));
        var at=hit.impact();
        double range=hit.source()==Source.HUNTER_DIRECT?rules.directRange():rules.quickRange();
        if(!body.includes(at)||!eye.valid()||eye.distance2(at)>range*range||!loaded(world,eye,at))return null;
        var ray=world.method_17742(new class_3959(pos,new class_243(at.x(),at.y(),at.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,hunter));
        if(ray.method_17783()!=class_239.class_240.field_1333)return null;
        return new Witness(root.ownership(),root.role(),hit.affinity(),pidgey,hit.activeBond(),hit.encounter(),hostile,
                           hostile.method_5667(),body,eye,at,hit.source(),true,true,true,true);
    }

    Outcome observe(long id,class_3218 world,class_3222 hunter,class_1309 hostile,int tick,UUID pidgey,Object nativeAttack){
        if(host==null||!server.method_18854()||server.method_3780()!=tick)return Outcome.OFF;
        try{
            return policy.observeConfirmedHit(id,tick,witness(world,hunter,hostile,tick,pidgey,nativeAttack),
                witness(world,hunter,hostile,tick,pidgey,nativeAttack));
        }catch(RuntimeException|LinkageError unavailable){
            policy.revoke();return Outcome.OFF;
        }
    }
    void clearMark(){if(portOpen())policy.clearMark();}
    void revoke(){if(portOpen())policy.revoke();}
    private boolean portOpen(){return policy!=null&&server.method_18854();}
}
