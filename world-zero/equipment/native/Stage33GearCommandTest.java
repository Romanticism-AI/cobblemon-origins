package origins.equipment;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.*;

final class Stage33GearCommandTest {
    static int cases;
    static void need(boolean b){cases++;if(!b)throw new AssertionError("gear command case "+cases);}
    record Actor(boolean allowed){}
    static final class Access implements Stage33GearCommand.Access<Actor>{
        final List<String> outputs=new ArrayList<>();int calls;Stage33GearSlotProjection.Slot slot;int bag;boolean equip;
        Stage33GearCommand.Result status=Stage33GearCommand.Result.QUEUED;
        List<Stage33GearCommand.Row> rows=List.of(new Stage33GearCommand.Row(Stage33GearSlotProjection.Slot.RING_1,"Rift Ring",2));
        public boolean available(Actor a){return a!=null&&a.allowed;}
        public List<Stage33GearCommand.Row> read(Actor a){return rows;}
        public Stage33GearCommand.Result request(Actor a,Stage33GearSlotProjection.Slot s,int b,boolean e){calls++;slot=s;bag=b;equip=e;return status;}
        public void feedback(Actor a,String s){outputs.add(s);}
    }
    static void refused(CommandDispatcher<Actor> d,String s,Actor p)throws Exception{try{d.execute(s,p);throw new AssertionError("unexpected parse");}catch(CommandSyntaxException ok){cases++;}}
    public static void main(String[] args)throws Exception{
        var dispatcher=new CommandDispatcher<Actor>();var a=new Access();var owner=new Actor(true);var denied=new Actor(false);Stage33GearCommand.installTree(dispatcher,a);
        need(dispatcher.execute("originsgear",owner)==1&&a.outputs.size()==13&&a.outputs.contains("Ring I: Rift Ring [Quality 2]"));
        for(var s:Stage33GearSlotProjection.Slot.values())for(var equip:List.of(true,false)){
            a.outputs.clear();String cmd="originsgear "+(equip?"equip":"unequip")+" "+s.name().toLowerCase(Locale.ROOT)+" 36";
            need(dispatcher.execute(cmd,owner)==1&&a.slot==s&&a.bag==35&&a.equip==equip&&a.outputs.get(0).contains("requested"));
        }
        int calls=a.calls;refused(dispatcher,"originsgear equip ring_1 0",owner);refused(dispatcher,"originsgear equip ring_1 37",owner);
        refused(dispatcher,"originsgear equip ring_3 1",owner);refused(dispatcher,"originsgear equip ring_1 1 anotherOwner",owner);refused(dispatcher,"originsgear equip ring_1 1",denied);
        need(a.calls==calls);
        a.status=Stage33GearCommand.Result.BUSY;a.outputs.clear();need(dispatcher.execute("originsgear equip ring_1 1",owner)==0&&a.outputs.get(0).contains("being verified"));
        a.status=Stage33GearCommand.Result.DENIED;a.outputs.clear();need(dispatcher.execute("originsgear equip ring_1 1",owner)==0&&a.outputs.get(0).contains("refused"));
        a.rows=List.of(a.rows.get(0),a.rows.get(0));a.outputs.clear();need(dispatcher.execute("originsgear show",owner)==0&&a.outputs.size()==1);
        Stage33GearCommand.nativeInstall(false,null,null,null);
        try{Stage33GearCommand.nativeInstall(true,"1".repeat(64),null,null);throw new AssertionError("unreviewed native activation");}catch(IllegalStateException ok){cases++;}
        System.out.println("PASS "+cases+" vanilla Brigadier gear command routes; exact owner-only, no mounted command");
    }
}
