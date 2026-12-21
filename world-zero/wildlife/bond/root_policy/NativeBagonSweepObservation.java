package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;
/** OFF exact native forward Ramline observation. No native movement, damage, mitigation or recovery write. */
final class NativeBagonSweepObservation{
    enum Kind{HOSTILE,BLOCKER,UNKNOWN}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Box leash,boolean dragon){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&leash!=null&&leash.valid()&&dragon;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&leash.equals(s.leash);}}
    record Witness(Scope scope,Object connection,Object cue,int tick,BagonForwardSweep.Frame frame,List<BagonForwardSweep.Body> bodies,BagonForwardSweep.Plan plan,NativeTeleportReceipt.State correction){
        boolean same(Witness w){if(w==null||!scope.same(w.scope)||connection!=w.connection||cue!=w.cue||tick!=w.tick||!frame.equals(w.frame)||!plan.equals(w.plan)||!NativeTeleportReceipt.sameIdle(correction,w.correction)||bodies.size()!=w.bodies.size())return false;
            for(int i=0;i<bodies.size();i++)if(!bodies.get(i).equals(w.bodies.get(i))||bodies.get(i).actor()!=w.bodies.get(i).actor())return false;return true;}}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        /** Already admitted exact forward movement intent and no foreign root/velocity/vehicle/correction ownership. */
        boolean accepted(Scope s,Object cue,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 warrior;private final NativeRootBondEligibility ownership;private final Authority authority;private final NativeTeleportReceipt correction;private boolean busy,closed;
    private NativeBagonSweepObservation(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility o,Authority a,NativeTeleportReceipt c){server=s;world=w;warrior=p;ownership=o;authority=a;correction=c;}
    static NativeBagonSweepObservation candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeBagonSweepObservation(null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F064 native sweep exact custody");
        return new NativeBagonSweepObservation(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,NativeTeleportReceipt.exact());}
    private boolean live(int t){return !closed&&server!=null&&server.method_18854()&&server.method_3780()==t&&warrior.method_37908()==world&&warrior.method_5805()&&!warrior.method_31481()&&warrior.method_24828()&&!warrior.method_5765()&&!warrior.method_5799()&&warrior.method_5854()==null
        &&warrior.field_13987!=null&&warrior.field_13987.method_32311()==warrior&&warrior.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(warrior.method_5667())==warrior;}
    private boolean owned(Scope s,int t){var e=ownership.observe(world,warrior,t,s.root);return e.role()==PlayerClass.WARRIOR&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F064".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Box box(class_238 b){return new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);}
    private boolean loaded(Scope s,Box b){if(!s.room.contains(new PidgeyKeenEye.V(b.x0(),b.y0(),b.z0()))||!s.room.contains(new PidgeyKeenEye.V(b.x1(),b.y1(),b.z1())))return false;
        var border=world.method_8621();for(double x:new double[]{b.x0(),b.x1()})for(double z:new double[]{b.z0(),b.z1()})if(!border.method_35317(x,z))return false;
        int x0=(int)Math.floor(b.x0()),x1=(int)Math.floor(Math.nextDown(b.x1())),z0=(int)Math.floor(b.z0()),z1=(int)Math.floor(Math.nextDown(b.z1()));if(x1-x0>5||z1-z0>5)return false;
        for(int x=x0-1;x<=x1+1;x++)for(int z=z0-1;z<=z1+1;z++)if(world.method_14178().method_21730(x>>4,z>>4)==null)return false;return true;}
    private boolean wild(PokemonEntity e){var p=e.getPokemon();return e.method_37908()==world&&e.method_5805()&&!e.method_31481()&&world.method_14190(e.method_5667())==e&&e.getBattleId()==null&&!e.isBattling()&&!e.isBattleClone()&&p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private Witness once(Object cue,int t){if(!live(t)||cue==null)return null;var s=authority.current(server,world,warrior,t);if(s==null||!s.valid()||!owned(s,t)||!authority.accepted(s,cue,t))return null;var conn=warrior.field_13987;var c=correction.read(conn);if(!NativeTeleportReceipt.idle(c))return null;
        float yaw=warrior.method_36454();if(!Float.isFinite(yaw))return null;double a=Math.toRadians(yaw);var frame=new BagonForwardSweep.Frame(v(warrior.method_19538()),box(warrior.method_5829()),s.leash,-Math.sin(a),Math.cos(a));if(!frame.valid())return null;
        var full=frame.body().union(frame.body().offset(frame.fx()*3,frame.fz()*3));if(!loaded(s,full))return null;var list=new ArrayList<BagonForwardSweep.Body>();
        var scan=new class_238(full.x0()-.001,full.y0()-.001,full.z0()-.001,full.x1()+.001,full.y1()+.001,full.z1()+.001);
        for(var e:world.method_8333(warrior,scan,x->x instanceof class_1309&&x.method_5805())){if(e.method_37908()!=world||world.method_14190(e.method_5667())!=e)return null;UUID pokemon=null;boolean hostile=false;
            if(e instanceof PokemonEntity pe){if(pe.getPokemon()==null||pe.getPokemon().getUuid()==null)return null;pokemon=pe.getPokemon().getUuid();if(wild(pe)){var k=authority.classify(s,pe,t);if(k==null||k==Kind.UNKNOWN)return null;hostile=k==Kind.HOSTILE;}}
            if(list.size()>=128)return null;list.add(new BagonForwardSweep.Body(e.method_5667(),pokemon,e,box(e.method_5829()),hostile));}
        list.sort(Comparator.comparing(BagonForwardSweep.Body::entity));var plan=BagonForwardSweep.sweep(frame,list,NativePiplupTideSlide.nativeGround(world,warrior));
        if(plan==null||!live(t)||conn!=warrior.field_13987||!s.same(authority.current(server,world,warrior,t))||!owned(s,t)||!authority.accepted(s,cue,t)||!NativeTeleportReceipt.sameIdle(c,correction.read(conn)))return null;
        return new Witness(s,conn,cue,t,frame,List.copyOf(list),plan,c);}
    Witness read(Object cue,int t){if(!live(t)||busy)return null;busy=true;try{var a=once(cue,t);return a!=null&&a.same(once(cue,t))?a:null;}catch(RuntimeException|LinkageError e){closed=true;return null;}finally{busy=false;}}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !closed&&server!=null&&server==s&&world==w&&warrior==p;}
}
