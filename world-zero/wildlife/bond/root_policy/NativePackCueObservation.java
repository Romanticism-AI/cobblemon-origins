package origins.partybond.root;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** Unregistered F075 native pre/post damage witness. Only direct admitted player attack; no projectile, status or proc. */
final class NativePackCueObservation{
    interface Authority {
        Object admission(MinecraftServer s,class_3218 w,class_3222 a,int tick);
        Object exactManualAction(class_3222 a,PokemonEntity target,class_1282 source,int tick);
        boolean sameAction(Object action,class_3222 a,PokemonEntity target,class_1282 source,int tick);
    }
    private record Pending(Object event,Object action,Object session,Object connection,class_3222 actor,PokemonEntity target,class_1282 source,float amount,int tick,NativeWildDamageEvidence.Snapshot before){}
    static final class Receipt{
        private final Pending p;private final NativeWildDamageEvidence.Evidence field;
        private Receipt(Pending p,NativeWildDamageEvidence.Evidence f){this.p=p;field=f;}
        Object event(){return p.event;}Object action(){return p.action;}Object session(){return p.session;}
        class_3222 actor(){return p.actor;}PokemonEntity target(){return p.target;}class_1282 source(){return p.source;}int tick(){return p.tick;}
        NativeWildDamageEvidence.Evidence field(){return field;}
        boolean current(MinecraftServer s,class_3218 w,int t){return s!=null&&w!=null&&s.method_18854()&&s.method_3780()==t&&p.tick==t&&p.actor.method_37908()==w&&p.actor.method_5805()&&!p.actor.method_31481()
            &&p.actor.field_13987==p.connection&&p.actor.field_13987!=null&&p.actor.field_13987.method_32311()==p.actor&&p.actor.field_13974.method_14257()==class_1934.field_9216
            &&s.method_3760().method_14602(p.actor.method_5667())==p.actor&&p.target.method_37908()==w&&p.target.method_6032()==field.worldHealthAfter()&&p.target.method_6067()==field.worldAbsorptionAfter();}

    }
    private final MinecraftServer server;private final class_3218 world;private final Authority authority;
    private final IdentityHashMap<PokemonEntity,Pending> pending=new IdentityHashMap<>();
    private final IdentityHashMap<PokemonEntity,Integer> blocked=new IdentityHashMap<>();
    private final Set<Object> actions=Collections.newSetFromMap(new IdentityHashMap<>()),events=Collections.newSetFromMap(new IdentityHashMap<>());
    private boolean stopped;
    NativePackCueObservation(MinecraftServer server,class_3218 world,Authority authority){this.server=server;this.world=world;this.authority=authority;}
    private boolean present(class_3222 a,int t){
        return server!=null&&world!=null&&authority!=null&&!stopped&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server&&a!=null&&a.method_37908()==world&&a.method_5805()&&!a.method_31481()&&a.field_13987!=null&&a.field_13987.method_32311()==a
            &&a.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(a.method_5667())==a;}
    static boolean directSource(class_1282 source,class_3222 a){
        return source!=null&&a!=null&&source.method_5526()==a&&source.method_5529()==a&&source.method_49708(class_8111.field_42320)
          &&!source.method_48789(class_8103.field_42969)&&!source.method_48789(class_8103.field_42241)&&!source.method_48789(class_8103.field_42242)&&!source.method_48789(class_8103.field_42243)&&!source.method_48789(class_8103.field_42244)&&!source.method_48789(class_8103.field_42245)&&!source.method_48789(class_8103.field_43116);}
    /** Private actual damage-head ingress; returns no native authority and never changes HP. */
    boolean begin(Object event,class_3222 a,PokemonEntity target,class_1282 source,float amount,int t){
        if(server==null||!server.method_18854()||target==null)return false;
        if(pending.containsKey(target)){pending.remove(target);blocked.put(target,t);return false;} // all nested damage callbacks void original attribution
        if(!present(a,t)||event==null||!directSource(source,a)||!Float.isFinite(amount)||amount<=0)return false;
        try{
            if(blocked.containsKey(target)&&blocked.get(target)==t)return false;
            if(events.size()>=65536||actions.size()>=65536){stopped=true;pending.clear();return false;}
            var session=authority.admission(server,world,a,t);var action=authority.exactManualAction(a,target,source,t);
            if(session==null||action==null||action==event||action==source||actions.contains(action)||events.contains(event)||!authority.sameAction(action,a,target,source,t))return false;
            var before=NativeWildDamageEvidence.observe(world,target,t,true);if(before==null||authority.admission(server,world,a,t)!=session)return false;
            actions.add(action);events.add(event);pending.put(target,new Pending(event,action,session,a.field_13987,a,target,source,amount,t,before));return true;
        }catch(RuntimeException|LinkageError ex){stopped=true;pending.clear();return false;}}
    /** Private matching native damage-return ingress, actual original source and positive HP/abs readback only. */
    Receipt finish(Object event,class_3222 a,PokemonEntity target,class_1282 source,float amount,int t,boolean accepted){
        if(server==null||!server.method_18854()||target==null)return null;
        var p=pending.remove(target);if(p==null||!present(a,t)||!accepted||p.event!=event||p.actor!=a||p.target!=target||p.source!=source||p.amount!=amount||p.tick!=t||p.connection!=a.field_13987)return null;
        try{
            if(authority.admission(server,world,a,t)!=p.session||!authority.sameAction(p.action,a,target,source,t)||!directSource(source,a))return null;
            var after=NativeWildDamageEvidence.observe(world,target,t,false);var field=NativeWildDamageEvidence.settle(p.before,after);
            if(field==null||!field.confirmedTarget(world,target,t)||!NativeRattataSuckerPunch.confirmed(accepted,p.before.worldHealth(),p.before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount))return null;
            return new Receipt(p,field);
        }catch(RuntimeException|LinkageError ex){stopped=true;pending.clear();return null;}}
    void expire(int t){if(server!=null&&server.method_18854()){pending.values().removeIf(p->p.tick!=t);blocked.values().removeIf(v->v!=t);}}
}
