package origins.partybond.root;

import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** OFF real incoming ordinary melee HEAD/return readback, no damage change. */
final class NativeGibleIncoming{
    interface Authority{
        Object current(MinecraftServer s,class_3218 w,class_3222 victim,int tick);
        Object operation(PokemonEntity attacker,class_3222 victim,class_1282 source,int tick);
        boolean exact(Object operation,PokemonEntity attacker,class_3222 victim,class_1282 source,int tick);
    }
    private record Pending(UUID id,Object event,Object session,Object op,Object connection,PokemonEntity attacker,class_3222 victim,class_1282 source,int tick,float hp,float abs){}
    static final class Receipt{
        private final Pending p;private final float hp,abs;
        private Receipt(Pending p,float hp,float abs){this.p=p;this.hp=hp;this.abs=abs;}
        UUID id(){return p.id;}Object event(){return p.event;}Object operation(){return p.op;}Object session(){return p.session;}
        PokemonEntity attacker(){return p.attacker;}class_3222 victim(){return p.victim;}class_1282 source(){return p.source;}int tick(){return p.tick;}
        boolean current(class_3218 world,int tick){return p.tick==tick&&p.victim.field_13987==p.connection&&p.victim.method_37908()==world&&p.attacker.method_37908()==world&&p.victim.method_6032()==hp&&p.victim.method_6067()==abs;}
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 victim;private final Authority authority;
    private Pending pending;private int blocked=-1;private boolean stopped;
    private final Set<UUID> ids=new HashSet<>();private final Set<Object> events=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());
    NativeGibleIncoming(MinecraftServer s,class_3218 w,class_3222 victim,Authority authority){server=s;world=w;this.victim=victim;this.authority=authority;}
    private boolean live(int t){return !stopped&&server!=null&&world!=null&&victim!=null&&authority!=null&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server&&victim.method_37908()==world&&victim.method_5805()&&!victim.method_31481()
        &&victim.field_13987!=null&&victim.field_13987.method_32311()==victim&&victim.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(victim.method_5667())==victim;}
    static boolean ordinary(class_1282 src,PokemonEntity a,class_3218 w){
        if(src==null||a==null||w==null||a.method_37908()!=w||!a.method_5805()||a.method_31481()||w.method_14190(a.method_5667())!=a||a.isBattling()||a.getBattleId()!=null||a.isBattleClone())return false;
        var p=a.getPokemon();return p!=null&&p.getEntity()==a&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0
            &&src.method_5526()==a&&src.method_5529()==a&&src.method_49708(class_8111.field_42360)&&!src.method_48789(class_8103.field_42969)&&!src.method_48789(class_8103.field_42241)&&!src.method_48789(class_8103.field_43116)&&!src.method_48789(class_8103.field_42242)&&!src.method_48789(class_8103.field_42243)&&!src.method_48789(class_8103.field_42244)&&!src.method_48789(class_8103.field_42245);}
    boolean begin(UUID id,Object event,PokemonEntity a,class_1282 src,int t){
        if(server==null||!server.method_18854())return false;
        if(pending!=null){pending=null;blocked=t;return false;} // any nested damage callback, even a foreign source, voids attribution
        if(!live(t)||id==null||id.equals(new UUID(0,0))||event==null||blocked==t||!ordinary(src,a,world))return false;
        try{
            if(ids.size()>=65536||events.size()>=65536||ops.size()>=65536){stopped=true;return false;}
            var session=authority.current(server,world,victim,t);var op=authority.operation(a,victim,src,t);
            if(session==null||op==null||op==event||op==src||ids.contains(id)||events.contains(event)||ops.contains(op)||!authority.exact(op,a,victim,src,t))return false;
            float hp=victim.method_6032(),abs=victim.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return false;
            ids.add(id);events.add(event);ops.add(op);pending=new Pending(id,event,session,op,victim.field_13987,a,victim,src,t,hp,abs);return true;
        }catch(RuntimeException|LinkageError ex){stopped=true;return false;}}
    static boolean positive(float before,float abs,float after,float post){return Float.isFinite(before)&&Float.isFinite(abs)&&Float.isFinite(after)&&Float.isFinite(post)&&before>0&&after>0&&before>=after&&abs>=0&&post>=0&&abs>=post&&(double)before-after+(double)abs-post>0;}
    Receipt finish(UUID id,Object event,PokemonEntity a,class_1282 src,int t,boolean accepted){
        if(server==null||!server.method_18854())return null;var p=pending;pending=null;
        if(p==null||!live(t)||!accepted||!p.id.equals(id)||p.event!=event||p.attacker!=a||p.source!=src||p.tick!=t||p.connection!=victim.field_13987||!ordinary(src,a,world))return null;
        try{float hp=victim.method_6032(),abs=victim.method_6067();if(!positive(p.hp,p.abs,hp,abs)||authority.current(server,world,victim,t)!=p.session||!authority.exact(p.op,a,victim,src,t))return null;
            return new Receipt(p,hp,abs);
        }catch(RuntimeException|LinkageError ex){stopped=true;return null;}}
    void expire(int t){if(server!=null&&server.method_18854()&&pending!=null&&pending.tick!=t)pending=null;}
}
