package origins.qa.lifecycle;

import static origins.qa.lifecycle.ArrivalClassSnapshot.*;
import static origins.qa.lifecycle.PlainTriggerIntent.*;

final class PlainTriggerIntentTest {
    static final Object EXEC=new Object(), SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),
        HANDLER=new Object(), PACKET=new Object();
    static final Session SEAT=new Session("a".repeat(32),"b".repeat(32));
    static final Scope ARCHIVE=new Scope(Window.ARCHIVE_UNBOUND,Realm.ARCHIVE),
        COURT=new Scope(Window.HOME_CLASS_COURT,Realm.ARTICUNO);
    static final int TICK=42;
    static final long TIME=777;
    static void need(boolean valid,String why) { if(!valid) throw new AssertionError(why); }
    static Dispatch frame(Object packet,Scope scope,int elapsedTick) {
        return new Dispatch(EXEC,SERVER,WORLD,ACTOR,HANDLER,packet,elapsedTick,TIME,SEAT,scope,true);
    }
    public static void main(String[] args) {
        for(var a:Action.values()) need(classify(a.command)==a,"omitted exact command "+a.name());
        for(var reject:new String[] {null,"", "say not a command","trigger", "/trigger owca_input set 10",
            "trigger owpa_pick set 6 extra","TRIGGER owpa_pick set 1","trigger owpa_pick set -1",
            "trigger owpa_pick set 7","trigger owca_input set 40","trigger owca_input set 01",
            "trigger owpa_pick set 01","trigger owpa_pick set +1","trigger owpa_pick add 1",
            "trigger owpa_pick set 1 ","trigger\towpa_pick set 1","trigger owpa_pick set\u00a01",
            "trigger owpa_pick set 1\nsay no","minecraft:trigger owpa_pick set 1",
            "trigger arbitrary_objective set 1","trigger owpa_pick set 2147483648"})
            need(classify(reject)==null,"unknown/ambiguous command accepted");
        var p=new PlainTriggerIntent();
        var a=frame(PACKET,ARCHIVE,TICK);
        var residence=frame(PACKET,COURT,TICK);
        need(p.accept(Action.ARRIVAL_MENU,TICK,a,a).orElseThrow().canonicalCommand().equals("trigger owca_input set 1"),
            "canonical representation incorrect");
        need(p.accept(Action.ARRIVAL_MENU,TICK,a,a).isEmpty(),"same exact packet observed twice");
        need(p.accept(Action.CLASS_MAGE,TICK,a,a).isEmpty(),"class action in Archive");
        need(p.accept(Action.ARRIVAL_ARTICUNO,TICK,residence,residence).isEmpty(),"arrival action at home");
        for(var changed:new Dispatch[]{
            new Dispatch(new Object(),SERVER,WORLD,ACTOR,HANDLER,PACKET,TICK,TIME,SEAT,ARCHIVE,true),
            new Dispatch(EXEC,new Object(),WORLD,ACTOR,HANDLER,PACKET,TICK,TIME,SEAT,ARCHIVE,true),
            new Dispatch(EXEC,SERVER,new Object(),ACTOR,HANDLER,PACKET,TICK,TIME,SEAT,ARCHIVE,true),
            new Dispatch(EXEC,SERVER,WORLD,new Object(),HANDLER,PACKET,TICK,TIME,SEAT,ARCHIVE,true),
            new Dispatch(EXEC,SERVER,WORLD,ACTOR,new Object(),PACKET,TICK,TIME,SEAT,ARCHIVE,true),
            frame(new Object(),ARCHIVE,TICK),frame(PACKET,ARCHIVE,TICK+1),residence,
            new Dispatch(EXEC,SERVER,WORLD,ACTOR,HANDLER,PACKET,TICK,TIME+1,SEAT,ARCHIVE,true),
            new Dispatch(EXEC,SERVER,WORLD,ACTOR,HANDLER,PACKET,TICK,TIME,null,ARCHIVE,true),
            new Dispatch(EXEC,SERVER,WORLD,ACTOR,HANDLER,PACKET,TICK,TIME,new Session("a".repeat(32),"c".repeat(32)),ARCHIVE,true)
        }) need(new PlainTriggerIntent().accept(Action.ARRIVAL_MENU,TICK,a,changed).isEmpty(),"changed packet binding accepted");
        var console=new Dispatch(null,SERVER,WORLD,ACTOR,HANDLER,PACKET,TICK,TIME,SEAT,ARCHIVE,false);
        need(new PlainTriggerIntent().accept(Action.ARRIVAL_MENU,TICK,console,console).isEmpty(),"no executor/console accepted");
        need(new PlainTriggerIntent().accept(Action.ARRIVAL_MENU,TICK+1,a,a).isEmpty(),"bad captured call tick");
        var c=frame(new Object(),COURT,TICK);
        need(p.accept(Action.RESERVED_GUARDIAN_ATTEMPT,TICK,c,c).orElseThrow().action()==Action.RESERVED_GUARDIAN_ATTEMPT,
            "reserved denial input not distinguished");
        for(int i=0;i<14;i++) {
            c=frame(new Object(),COURT,TICK);
            need(p.accept(Action.CLASS_MAGE,TICK,c,c).isPresent(),"premature bound capacity");
        }
        c=frame(new Object(),COURT,TICK);
        need(p.accept(Action.CLASS_MAGE,TICK,c,c).isEmpty(),"unbounded witness count");
        c=frame(new Object(),COURT,TICK+1);
        need(p.accept(Action.CLASS_MAGE,TICK+1,c,c).isPresent(),"fresh tick not allowed");
        need(p.accept(Action.ARRIVAL_MENU,TICK,a,a).isEmpty(),"older tick replay allowed");
        need(FabricPlainTriggerIntent.candidateOnly(false,null,null,null).inspect(null,null,TICK,ARCHIVE).isEmpty(),
            "default OFF read any prerequisites");
        var bounded=p.accept(Action.CLASS_MAGE,TICK+2,frame(new Object(),COURT,TICK+2),frame(new Object(),COURT,TICK+2));
        need(bounded.isEmpty(),"different callback packets accepted");
        var fresh=frame(new Object(),COURT,TICK+2);
        var intent=p.accept(Action.CLASS_MAGE,TICK+2,fresh,fresh).orElseThrow();
        need(intent.lineage().context(SERVER,WORLD,ACTOR,HANDLER)&&intent.lineage().frame(EXEC,fresh.packet(),TIME),"fresh lineage unavailable");
        intent.lineage().retire();
        need(!intent.lineage().claimOnce()&&!intent.lineage().context(SERVER,WORLD,ACTOR,HANDLER)&&!intent.lineage().frame(EXEC,fresh.packet(),TIME),"original callback lineage escaped");
        System.out.println("PASS: exact 11 commands, crafted/extraneous text refused, private native frame and 11 binding mutations, scope, duplicate, capacity and stale tick controls; no command or result");
    }
}
