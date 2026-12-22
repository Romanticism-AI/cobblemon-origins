package origins.equipment;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import java.util.*;
import net.minecraft.class_2168;
import net.minecraft.class_2561;
import net.minecraft.class_3222;

/** Server-side, vanilla-compatible gear entrypoint for an independently mounted stage host.
 * The caller cannot select another owner, title, revision, session, or native inventory contents. */
final class Stage33GearCommand {
    enum Result{QUEUED,BUSY,DENIED}
    record Row(Stage33GearSlotProjection.Slot slot,String item,int grade) {
        boolean valid(){return slot!=null&&item!=null&&item.length()<=96&&!item.isBlank()&&item.codePoints().allMatch(c->!Character.isISOControl(c))&&grade>=1&&grade<=3;}
    }
    interface Access<S>{
        boolean available(S source);
        List<Row> read(S source); // independently authenticated, freshly re-read owner gear
        Result request(S source,Stage33GearSlotProjection.Slot slot,int bag,boolean equip); // durable request, not save acknowledgment
        void feedback(S source,String message);
    }
    interface NativeHost{
        boolean directAuthenticatedCommand(class_2168 source,class_3222 owner);
        List<Row> currentNativeEquipment(class_3222 owner);
        Result enqueueOwnerMove(class_3222 owner,Stage33GearSlotProjection.Slot slot,int bag,boolean equip);
    }
    private static final String ACTIVE_RUNTIME=null;
    static <S> void installTree(CommandDispatcher<S> d,Access<S> a){
        if(d==null||a==null||d.getRoot().getChild("originsgear")!=null)throw new IllegalArgumentException("exclusive originsgear tree required");
        var root=LiteralArgumentBuilder.<S>literal("originsgear").requires(a::available).executes(c->show(a,c.getSource()));
        root.then(LiteralArgumentBuilder.<S>literal("show").executes(c->show(a,c.getSource())));
        for(boolean equip:List.of(true,false)){
            var action=LiteralArgumentBuilder.<S>literal(equip?"equip":"unequip");
            for(var slot:Stage33GearSlotProjection.Slot.values()){
                var arg=RequiredArgumentBuilder.<S,Integer>argument("bag_slot",IntegerArgumentType.integer(1,36))
                    .executes(c->move(a,c.getSource(),slot,IntegerArgumentType.getInteger(c,"bag_slot")-1,equip));
                action.then(LiteralArgumentBuilder.<S>literal(slot.name().toLowerCase(Locale.ROOT)).then(arg));
            }
            root.then(action);
        }
        d.register(root);
    }
    static String label(Stage33GearSlotProjection.Slot slot){
        return switch(slot){case HEAD->"Head";case CHEST->"Chest";case LEGS->"Legs";case FEET->"Feet";case NECKLACE->"Necklace";
            case RING_1->"Ring I";case RING_2->"Ring II";case RELIC->"Relic";case WEAPON->"Weapon";case SHIELD->"Shield";};
    }
    private static <S> int show(Access<S> a,S source){
        if(!a.available(source))return 0;
        var rows=a.read(source);var slots=new EnumMap<Stage33GearSlotProjection.Slot,Row>(Stage33GearSlotProjection.Slot.class);
        if(rows==null||rows.size()>10){a.feedback(source,"Equipment is unavailable while your inventory is being verified.");return 0;}
        for(var row:rows)if(row==null||!row.valid()||slots.putIfAbsent(row.slot,row)!=null){
            a.feedback(source,"Equipment is unavailable while your inventory is being verified.");return 0;
        }
        a.feedback(source,"Equipment");
        for(var slot:Stage33GearSlotProjection.Slot.values()){
            var row=slots.get(slot);a.feedback(source,label(slot)+": "+(row==null?"Empty":row.item+" [Quality "+row.grade+"]"));
        }
        a.feedback(source,"/originsgear equip <slot> <bag_slot> | /originsgear unequip <slot> <empty_bag_slot>");
        a.feedback(source,"Bag slots 1–9: hotbar; 10–36: main inventory.");
        return 1;
    }
    private static <S> int move(Access<S> a,S source,Stage33GearSlotProjection.Slot slot,int bag,boolean equip){
        if(!a.available(source)||bag<0||bag>=36)return 0;
        var status=a.request(source,slot,bag,equip);
        if(status==Result.QUEUED){a.feedback(source,"Equipment change requested. Wait for inventory confirmation.");return 1;}
        if(status==Result.BUSY)a.feedback(source,"An inventory change is already being verified. Try again after confirmation.");
        else a.feedback(source,"Equipment change refused. Check the item, affinity and destination slot.");
        return 0;
    }
    static void nativeInstall(boolean requested,String runtime,CommandDispatcher<class_2168> dispatcher,NativeHost host){
        if(!requested)return;
        if(ACTIVE_RUNTIME==null||!ACTIVE_RUNTIME.equals(runtime)||host==null)throw new IllegalStateException("no reviewed Stage33 equipment command host");
        installTree(dispatcher,new Access<class_2168>(){
            private class_3222 exact(class_2168 s){
                if(s==null)return null;var p=s.method_44023();if(p==null)return null;
                var server=s.method_9211();
                return server!=null&&server.method_18854()&&p.method_5805()&&p.method_37908()==s.method_9225()&&
                    server.method_3760().method_14602(p.method_5667())==p&&host.directAuthenticatedCommand(s,p)?p:null;
            }
            public boolean available(class_2168 source){return exact(source)!=null;}
            public List<Row> read(class_2168 source){var p=exact(source);return p==null?null:host.currentNativeEquipment(p);}
            public Result request(class_2168 source,Stage33GearSlotProjection.Slot slot,int bag,boolean equip){var p=exact(source);return p==null?Result.DENIED:host.enqueueOwnerMove(p,slot,bag,equip);}
            public void feedback(class_2168 source,String m){if(exact(source)!=null)source.method_9226(()->class_2561.method_43470(m),false);}
        });
    }
    private Stage33GearCommand(){}
}
