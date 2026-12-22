package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;
/** OFF exact native F090 straight surface route; no invisibility, clipping or arbitrary position authority. */
final class NativeDiglettBurrow{
 enum Result{OFF,REFUSED,WINDUP,BLOCKED,MOVED,UNKNOWN}
 record Input(UUID id,Object cue,V destination,boolean exclusive){boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&destination!=null&&destination.valid()&&exclusive;} boolean same(Input other){return other!=null&&valid()&&other.valid()&&id.equals(other.id)&&cue==other.cue&&destination.equals(other.destination);}}
 record PathProof(V arrival,double distance){}
 record Witness(NativeSouthernDirect.Scope scope,Input input,Frame frame,NativeTeleportReceipt.State transport){}
 record Pending(Witness witness,int due){}
 record Exit(NativeSouthernDirect.Scope scope,NativeTeleportReceipt.State issued,V start,V end,int tick){}
 interface Authority{
    NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 actor,int t);
    Input input(NativeSouthernDirect.Scope s,Object cue,int t,boolean finish);
    boolean accepted(NativeSouthernDirect.Scope s,Input input,int t,boolean finish);
    boolean exclusiveMovement(NativeSouthernDirect.Scope s,int t);
    boolean acknowledged(NativeSouthernDirect.Scope s,Object input,NativeTeleportReceipt.State issued,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeTeleportReceipt transport;
 private boolean retired,busy;private Pending pending;private Exit exit;private Object exitCue;private int last=-1;private Exit credited,spent;private boolean charge;private final Set<UUID> ids=new HashSet<>();private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeDiglettBurrow(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeTeleportReceipt r){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;transport=r;}
 static NativeDiglettBurrow candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission e,Authority a,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
    if(!on)return new NativeDiglettBurrow(null,null,null,null,null,null,null);
    if(s==null||w==null||p==null||e==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F090 route custody");
    return new NativeDiglettBurrow(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,e),a,l,NativeTeleportReceipt.exact());}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-160&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private Witness witness(Object cue,int t,boolean finish){
    if(!live(t))return null;var s=authority.current(server,world,actor,t);
    if(s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.DIGLETT||!authority.exclusiveMovement(s,t))return null;
    var in=authority.input(s,cue,t,finish);if(in==null||!in.valid()||in.cue!=cue||!authority.accepted(s,in,t,finish))return null;
    var o=eligibility.observe(world,actor,t,s.root());if(o.role()!=PlayerClass.ROGUE||o.ownership()==null||o.ownership().session()!=s.session()||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F090".equals(o.decision().family()))return null;
    if(!s.same(authority.current(server,world,actor,t))||!in.same(authority.input(s,cue,t,finish))||!authority.exclusiveMovement(s,t))return null;
    var r=transport.read(actor.field_13987);if(!NativeTeleportReceipt.idle(r))return null;
    var b=actor.method_5829();var room=s.room();var lo=room.min();var hi=room.max();
    var f=new Frame(o.ownership(),room.generation(),new Box(lo.x(),lo.y(),lo.z(),hi.x(),hi.y(),hi.z()),v(actor.method_19538()),actor.method_36454(),new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324));
    return f.valid(t)?new Witness(s,in,f,r):null;}
 private static boolean same(Witness a,Witness b){return a!=null&&b!=null&&a.scope.same(b.scope)&&a.input.same(b.input)&&a.frame.sameCast(b.frame)&&NativeTeleportReceipt.sameIdle(a.transport,b.transport);}
 static PathProof sweep(V origin,Box body,Box leash,V destination,Ground g){return boundedSweep(origin,body,leash,destination,g,3.8);}
 static PathProof zoruaSweep(V origin,Box body,Box leash,V destination,Ground g){return boundedSweep(origin,body,leash,destination,g,4);}
 private static PathProof boundedSweep(V origin,Box body,Box leash,V destination,Ground g,double maximum){
    if(origin==null||destination==null||!origin.valid()||!destination.valid()||body==null||!body.valid()||!body.inside(leash)||g==null||Math.abs(origin.y()-destination.y())>1e-8||Math.abs(origin.y()-Math.rint(origin.y()))>1e-8)return null;
    double dx=destination.x()-origin.x(),dz=destination.z()-origin.z(),d=Math.hypot(dx,dz);if(d<=0||d>maximum+1e-8)return null;
    int steps=(int)Math.ceil(d/.1);double last=0;
    for(int i=1;i<=steps;i++){double f=(double)i/steps;var b=body.offset(dx*last,dz*last).union(body.offset(dx*f,dz*f));if(!b.inside(leash)||!legal(b,g))break;last=f;}
    return last==0?null:new PathProof(new V(origin.x()+dx*last,origin.y(),origin.z()+dz*last),d*last);}
 private static boolean legal(Box b,Ground g){
    int x0=(int)Math.floor(b.x0()),x1=(int)Math.floor(Math.nextDown(b.x1())),z0=(int)Math.floor(b.z0()),z1=(int)Math.floor(Math.nextDown(b.z1())),floor=(int)Math.rint(b.y0()),top=(int)Math.floor(Math.nextDown(b.y1()));
    if(x1-x0>2||z1-z0>2||top-floor>2||floor<=-64)return false;
    for(int x=x0-1;x<=x1+1;x++)for(int z=z0-1;z<=z1+1;z++)if(!g.loaded(x,z))return false;
    for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){if(!g.drySupport(x,floor-1,z))return false;for(int y=floor;y<=top;y++)if(!g.dryAir(x,y,z))return false;}return g.collisionFree(b);}
 private PathProof route(Witness w){return sweep(w.frame.position(),w.frame.body(),w.frame.leash(),w.input.destination,NativePiplupTideSlide.nativeGround(world,actor));}
 Result begin(Object cue,int t){if(!live(t)||busy)return Result.OFF;if(pending!=null&&t<=pending.due)return Result.REFUSED;pending=null;busy=true;
    try{var w=witness(cue,t,false);if(w==null||ids.contains(w.input.id)||cues.contains(cue)||!ledger.ready(actor.method_5667(),SouthernDirectCooldownLedger.Lane.BURROW_SLIP,world.method_8510())||route(w)==null)return Result.REFUSED;pending=new Pending(w,t+6);return Result.WINDUP;}catch(IOException|RuntimeException|LinkageError e){retire();return Result.UNKNOWN;}finally{busy=false;}}
 Result finish(Object cue,int t){if(!live(t)||busy)return Result.OFF;var p=pending;if(p==null||p.witness.input.cue!=cue||p.due!=t)return Result.REFUSED;pending=null;busy=true;
    try{var w=witness(cue,t,true);if(!same(p.witness,w)||ids.size()>=65536||cues.size()>=65536||ids.contains(w.input.id)||cues.contains(cue))return Result.REFUSED;
        var route=route(w);if(route==null)return Result.BLOCKED;
        long now=world.method_8510();var own=actor.method_5667();if(!ledger.ready(own,SouthernDirectCooldownLedger.Lane.BURROW_SLIP,now)||!same(w,witness(cue,t,true))||!route.equals(route(w)))return Result.REFUSED;
        ids.add(w.input.id);cues.add(cue);var cd=ledger.reserve(own,w.scope.root(),SouthernDirectCooldownLedger.Lane.BURROW_SLIP,now);
        if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!same(w,witness(cue,t,true))||!route.equals(route(w))){retire();return Result.UNKNOWN;}
        var end=route.arrival;actor.method_5859(end.x(),end.y(),end.z());var sent=transport.read(actor.field_13987);
        if(!NativePiplupTideSlideWriter.arrived(end,v(actor.method_19538()))||!NativeTeleportReceipt.issued(w.transport,sent,end)||!ledger.retains(cd,now)||!w.scope.same(authority.current(server,world,actor,t))){retire();return Result.UNKNOWN;}
        exit=new Exit(w.scope,sent,w.frame.position(),end,t);exitCue=cue;last=t;charge=false;credited=null;spent=null;return Result.MOVED;
    }catch(IOException|RuntimeException|LinkageError ex){retire();return Result.UNKNOWN;}finally{busy=false;}}
 /** Exit is not a client acknowledgment. Passive and Aftercut must obtain an independent acknowledged exact route. */
 Exit acknowledgedExit(NativeSouthernDirect.Scope s,int t){
    if(!live(t)||busy||exit==null||t<last||t>=exit.tick+60||!exit.scope.same(s)||!s.same(authority.current(server,world,actor,t)))return null;
    if(!NativeTeleportReceipt.acknowledged(exit.issued,transport.read(actor.field_13987))||!authority.acknowledged(s,exitCue,exit.issued,t))return null;
    last=t;return exit;}
 boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
 record Sand(Exit exit,boolean active){}
 Sand snapshot(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope scope,int t){
    if(server!=s||world!=w||actor!=p||!live(t)||busy||scope==null||!scope.same(authority.current(server,world,actor,t)))return null;
    try{
        if(exit!=null&&(!exit.scope.same(scope)||t>=exit.tick+80)){exit=null;credited=null;spent=null;charge=false;}
        if(exit!=null&&credited!=exit&&spent!=exit&&Math.hypot(exit.end.x()-exit.start.x(),exit.end.z()-exit.start.z())>=2&&NativeTeleportReceipt.acknowledged(exit.issued,transport.read(actor.field_13987))&&authority.acknowledged(scope,exitCue,exit.issued,t)){
            long now=world.method_8510();var own=actor.method_5667();credited=exit;
            if(ledger.ready(own,SouthernDirectCooldownLedger.Lane.SAND_FORCE,now)){var cd=ledger.reserve(own,scope.root(),SouthernDirectCooldownLedger.Lane.SAND_FORCE,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope.same(authority.current(server,world,actor,t))){retire();return null;}charge=true;}}
        if(exit!=null&&charge&&(!NativeTeleportReceipt.acknowledged(exit.issued,transport.read(actor.field_13987))||!scope.same(authority.current(server,world,actor,t)))){charge=false;spent=exit;}
        return new Sand(exit,charge&&credited==exit&&spent!=exit);
    }catch(IOException|RuntimeException|LinkageError ex){retire();return null;}}
 boolean still(Sand a,NativeSouthernDirect.Scope s,int t){return a!=null&&a.equals(snapshot(server,world,actor,s,t));}
 boolean consume(Sand a,NativeSouthernDirect.Scope s,int t){if(a==null||!a.active||!still(a,s,t))return false;charge=false;spent=exit;return true;}
 private void retire(){retired=true;pending=null;exit=null;exitCue=null;credited=null;spent=null;charge=false;}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retire();}}
}
