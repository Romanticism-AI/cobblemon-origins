package origins.nativeproof;
import java.lang.reflect.Field;
import java.util.*;
import net.minecraft.*;

/** Corrected selected terminal -> original capstone dual contact (when required)
 * -> continuous independent return for each seat. Distinct corrected scope.
 * Host explicitly wires genuine use and world tick, publishes immutable receipts off-thread. */
final class GuardianSelectedCompletion {
    static final String EGG="ORIGINS-STAGE33-SELECTED-GUARDIAN-EGG-V1",RETURN="ORIGINS-STAGE33-SELECTED-GUARDIAN-RETURN-V1";
    interface Host{
        default boolean exactDurableTerminal(GuardianSelectedBattleSession.Terminal t,long now){return false;}
        default boolean originalCurrent(GuardianSelectedBattleSession.Terminal t,int role,class_3222 actor,long now){return false;}
        default boolean durableEgg(GuardianSelectedBattleSession.Terminal t,String eggSha,long tick){return false;}
        default boolean publish(byte[] raw,String mac){return false;}
    }
    private final class_3218 world;private final GuardianSelectedBattleSession.Terminal terminal;private final Host host;private final byte[] key;private final Field connection;private final Thread nativeThread;
    private final GuardianSelectedNativeScope.Permit permit;private final List<Stage33ReturnPathWitness.Session> seats;private final Stage33ReturnPathWitness.Route route;
    private final Stage33EggContactWitness.Site eggSite;private final Stage33EggContactWitness egg;
    private final Stage33ReturnPathWitness[] returns;private final byte[][] frozenReturns;private final boolean[] publishedReturns;
    private byte[] frozenEgg;private long eggTick=-1;private boolean eggPublished,closed;
    private GuardianSelectedCompletion(class_3218 w,GuardianSelectedBattleSession.Terminal t,Host h,byte[] k,Field f){
        world=w;terminal=t;host=h;key=k.clone();connection=f;nativeThread=Thread.currentThread();permit=t.bound().prepared().permit();seats=t.bound().sessions();route=Stage33ReturnPathWitness.ROUTES.get(permit.site());eggSite=Stage33EggContactWitness.SITES.get(permit.site());
        egg=eggSite==null?null:new Stage33EggContactWitness(eggSite,seats,t.tick(),Math.addExact(t.tick(),1200));
        returns=new Stage33ReturnPathWitness[seats.size()];frozenReturns=new byte[seats.size()][];publishedReturns=new boolean[seats.size()];
        if(egg==null)startReturns(t.tick());
    }
    static GuardianSelectedCompletion candidate(boolean explicit,class_3218 w,GuardianSelectedBattleSession.Terminal t,Host h,byte[] key,String independentPin,byte[] returnGeometry,byte[] eggGeometry){
        if(!explicit||w==null||t==null||h==null||key==null||key.length!=32||Arrays.equals(key,new byte[32])||!Stage33SoloGuardianEventExporter.sha(key).equals(independentPin)||!Stage33ReturnEventExporter.context(w)||!Stage33ReturnEventExporter.geometryMatches(returnGeometry,Stage33ReturnPathWitness.GEOMETRY_PROOF))return null;
        try{
            var p=t.bound().prepared().permit();long now=w.method_8510();if(!GuardianSelectedNativeScope.exactScope(p.scope())||now<t.tick()||now-t.tick()>1200||!h.exactDurableTerminal(t,now)||Stage33EggContactWitness.SITES.containsKey(p.site())&&!Stage33EggEventExporter.geometryMatches(eggGeometry))return null;
            var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return null;
            var c=new GuardianSelectedCompletion(w,t,h,key,f);for(int i=0;i<c.seats.size();i++)if(!c.current(i,now))return null;return c;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return null;}
    }
    private void startReturns(long qualified){for(int i=0;i<returns.length;i++)returns[i]=new Stage33ReturnPathWitness(route,seats.get(i),qualified,Math.addExact(qualified,12000));}
    private class_3222 actor(int i){return (class_3222)seats.get(i).player();}
    private boolean current(int i,long now)throws IllegalAccessException{
        var a=actor(i);var s=permit.seats().get(i);
        return world.method_8510()==now&&s.actor().equals(a.method_5667())&&a.method_45163()!=null&&s.session().equals(a.method_45163().comp_1085())&&seats.get(i).same(Stage33ReturnEventExporter.session(world,a,connection))&&FiftyRegionalAdmission.actorIdentity(world.method_8503(),world,a,a.method_45163(),(class_2535)connection.get(a.field_13987))&&host.originalCurrent(terminal,i+1,a,now)&&host.exactDurableTerminal(terminal,now);
    }
    private String at(int x,int y,int z){var chunk=world.method_14178().method_21730(x>>4,z>>4);if(chunk==null)return null;var s=chunk.method_8320(new class_2338(x,y,z));if(!s.method_26227().method_15771())return null;return class_7923.field_41175.method_10221(s.method_26204()).toString();}
    private boolean pad(int x,int y,int z,String material){return ("minecraft:"+material).equals(at(x,y-1,z))&&"minecraft:air".equals(at(x,y,z))&&"minecraft:air".equals(at(x,y+1,z));}
    private boolean dry(Stage33ReturnPathWitness.Position p,boolean grounded){
        if(!p.finite()||p.x()<Integer.MIN_VALUE||p.x()>Integer.MAX_VALUE||p.z()<Integer.MIN_VALUE||p.z()>Integer.MAX_VALUE||p.y()<-64||p.y()>320)return false;
        int x=(int)Math.floor(p.x()),y=(int)(grounded&&Math.abs(p.y()-Math.rint(p.y()))<=.075?Math.rint(p.y()):Math.floor(p.y())),z=(int)Math.floor(p.z());String floor=grounded?at(x,y-1,z):"jump";
        return "minecraft:air".equals(at(x,y,z))&&"minecraft:air".equals(at(x,y+1,z))&&floor!=null&&!floor.equals("minecraft:air");
    }
    private boolean eggCurrent(long now)throws IllegalAccessException{
        if(egg==null||now<terminal.tick()||now-terminal.tick()>=1200||!current(0,now)||!current(1,now))return false;
        var target=eggSite.target();if(!("minecraft:"+target.material()).equals(at(target.x(),target.y(),target.z())))return false;
        for(var q:eggSite.adjacent())if(!("minecraft:"+q.material()).equals(at(q.x(),q.y(),q.z())))return false;
        for(int i=0;i<2;i++){var q=eggSite.pads().get(i);var a=actor(i);if(!pad(q.x(),q.y(),q.z(),q.material())||!a.method_24828()||!a.method_5998(class_1268.field_5808).method_7960()||Math.abs(a.method_23317()-q.x()-.5)>.30||Math.abs(a.method_23318()-q.y())>.075||Math.abs(a.method_23321()-q.z()-.5)>.30)return false;
            for(int cx=(q.x()-5)>>4;cx<=(q.x()+5)>>4;cx++)for(int cz=(q.z()-5)>>4;cz<=(q.z()+5)>>4;cz++)if(world.method_14178().method_21730(cx,cz)==null)return false;}
        return true;
    }
    private boolean target(class_3965 h){if(h==null||eggSite==null||!"BLOCK".equals(h.method_17783().name()))return false;var p=h.method_17777();var t=eggSite.target();return p.method_10263()==t.x()&&p.method_10264()==t.y()&&p.method_10260()==t.z();}
    private TreeMap<String,Object> common(){var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(permit.scope()));v.put("run",permit.run());v.put("site",permit.site());v.put("terminalSha",terminal.digest());v.put("terminalTick",terminal.tick());v.put("seats",permit.seats().stream().map(s->List.of(Stage33SoloGuardianEventExporter.hex(s.actor()),Stage33SoloGuardianEventExporter.hex(s.session()),Stage33SoloGuardianEventExporter.hex(s.lead()))).toList());return v;}
    synchronized void use(class_1657 actor,class_1937 level,class_1268 hand,class_3965 hit){
        if(closed||egg==null||frozenEgg!=null||Thread.currentThread()!=nativeThread||level!=world||hand!=class_1268.field_5808||!(actor instanceof class_3222 a)||!target(hit))return;
        int role=a==actor(0)?1:a==actor(1)?2:0;if(role==0)return;
        try{
            long now=world.method_8510();if(!eggCurrent(now)){egg.absent();return;}
            if(!(a.method_5745(4.25,1f,false) instanceof class_3965 ray)||!target(ray)||ray.method_17780()!=hit.method_17780()||!eggCurrent(now))return;
            var observation=egg.observe(new Stage33EggContactWitness.Tick(role,now,seats.get(role-1),eggSite.pads().get(role-1),eggSite.target(),ray.method_17780().name(),true,true,true,true)).orElse(null);
            if(observation!=null){
                var v=common();v.put("catalog",Stage33EggContactWitness.CATALOG);v.put("geometry",Stage33EggContactWitness.GEOMETRY);v.put("contacts",observation.contacts().stream().map(c->List.of(c.role(),c.tick(),eggSite.pads().get(c.role()-1).wire(),eggSite.target().wire(),c.face())).toList());v.put("observed",now);frozenEgg=Stage33PairGuardianEventExporter.canonical(List.of(EGG,v));eggTick=now;
            }
        }catch(IllegalAccessException|RuntimeException|LinkageError denied){egg.absent();}
    }
    synchronized void tick(class_3218 w){
        if(closed||w!=world||Thread.currentThread()!=nativeThread||!Stage33ReturnEventExporter.context(w))return;
        long now=w.method_8510();
        if(egg!=null&&!eggPublished){if(frozenEgg==null)try{egg.nativeTick(now,eggCurrent(now));}catch(IllegalAccessException|RuntimeException|LinkageError denied){egg.absent();}return;}
        if(egg!=null&&returns[0]==null){if(!host.durableEgg(terminal,Stage33SoloGuardianEventExporter.sha(frozenEgg),eggTick))return;startReturns(eggTick);}
        long qualified=egg==null?terminal.tick():eggTick;String qualification=egg==null?terminal.digest():Stage33SoloGuardianEventExporter.sha(frozenEgg);
        for(int i=0;i<returns.length;i++)if(frozenReturns[i]==null){
            try{
                if(now<qualified||now-qualified>=12000||!current(i,now)){returns[i].absent();continue;}
                var a=actor(i);var pos=new Stage33ReturnPathWitness.Position(a.method_23317(),a.method_23318(),a.method_23321());boolean grounded=a.method_24828(),dry=dry(pos,grounded);Stage33ReturnPathWitness.Pad exact=null;
                if(grounded&&dry)for(var p:route.pads())if(pos.on(p)&&pad(p.x(),p.y(),p.z(),p.support())){exact=p;break;}
                if(!current(i,now)||!pos.equals(new Stage33ReturnPathWitness.Position(a.method_23317(),a.method_23318(),a.method_23321()))||grounded!=a.method_24828()){returns[i].absent();continue;}
                var r=returns[i].observe(new Stage33ReturnPathWitness.Tick(now,seats.get(i),pos,true,dry,grounded,exact)).orElse(null);
                if(r!=null){var v=common();v.put("role",i+1);v.put("qualificationSha",qualification);v.put("qualified",qualified);v.put("catalog",Stage33ReturnPathWitness.CATALOG);v.put("geometry",Stage33ReturnPathWitness.GEOMETRY_PROOF);v.put("marks",r.marks());v.put("samples",r.samples());v.put("traceSha",r.traceSha());v.put("observed",now);frozenReturns[i]=Stage33PairGuardianEventExporter.canonical(List.of(RETURN,v));}
            }catch(IllegalAccessException|RuntimeException|LinkageError denied){returns[i].absent();}
        }
    }
    synchronized boolean publishPending(){
        if(closed||Thread.currentThread()==nativeThread)return false;boolean changed=false;
        if(egg!=null&&frozenEgg!=null&&!eggPublished){try{if(host.publish(frozenEgg.clone(),GuardianMultiReviewReceipt.mac(key,frozenEgg))){eggPublished=true;changed=true;}}catch(RuntimeException|LinkageError ignored){}}
        for(int i=0;i<frozenReturns.length;i++)if(frozenReturns[i]!=null&&!publishedReturns[i])try{if(host.publish(frozenReturns[i].clone(),GuardianMultiReviewReceipt.mac(key,frozenReturns[i]))){publishedReturns[i]=true;changed=true;}}catch(RuntimeException|LinkageError ignored){}
        return changed;
    }
    boolean belongs(GuardianSelectedBattleSession.Terminal t){return terminal==t;}
    synchronized boolean hasPending(){if(closed)return false;if(frozenEgg!=null&&!eggPublished)return true;for(int i=0;i<frozenReturns.length;i++)if(frozenReturns[i]!=null&&!publishedReturns[i])return true;return false;}
    synchronized boolean completePublished(){for(boolean p:publishedReturns)if(!p)return false;return egg==null||eggPublished;}
    synchronized void close(){closed=true;Arrays.fill(key,(byte)0);}
 synchronized boolean expired(long now){long qualified=egg==null?terminal.tick():eggTick;if(egg!=null&&!eggPublished)return now-terminal.tick()>=1200;return qualified>=0&&now-qualified>=12000&&!completePublished();}
}
